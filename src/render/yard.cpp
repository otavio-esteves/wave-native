#include "render/yard.hpp"
#include "render/inspection_reflections.hpp"
#include "render/read_asset.hpp"
#include "render/rear_mirror.hpp"
#include "render/vehicle_lights.hpp"
#include "core/drive_types.hpp"

#include <filament/Camera.h>
#include <filament/ColorGrading.h>
#include <filament/Engine.h>
#include <filament/IndirectLight.h>
#include <filament/LightManager.h>
#include <filament/MaterialInstance.h>
#include <filament/RenderableManager.h>
#include <filament/Renderer.h>
#include <filament/Scene.h>
#include <filament/Skybox.h>
#include <filament/TransformManager.h>
#include <filament/View.h>
#include <filament/Viewport.h>
#include <gltfio/AssetLoader.h>
#include <gltfio/FilamentAsset.h>
#include <gltfio/FilamentInstance.h>
#include <gltfio/MaterialProvider.h>
#include <gltfio/ResourceLoader.h>
#include <gltfio/TextureProvider.h>
#include <gltfio/materials/uberarchive.h>
#include <ktxreader/Ktx1Reader.h>
#include <math/mat4.h>
#include <math/quat.h>
#include <utils/EntityManager.h>

#include <algorithm>
#include <cmath>
#include <numbers>
#include <filesystem>
#include <memory>
#include <stdexcept>
#include <string_view>
#include <vector>

namespace wave {
using namespace filament;
namespace fs = std::filesystem;

namespace {
// Keep contact shadows local to the vents, steering column and seat seams.
constexpr AmbientOcclusionOptions cabinOcclusion{
    .radius = .235f, .power = 1.54f, .intensity = 1.52f, .bilateralThreshold = .025f,
    .quality = QualityLevel::MEDIUM, .enabled = true
};
constexpr AmbientOcclusionOptions exteriorOcclusion{
    .radius = .39f, .power = 1.60f, .intensity = 1.55f, .bilateralThreshold = .08f,
    .quality = QualityLevel::MEDIUM, .enabled = true
};

}  // namespace

struct Yard::Scene {
    Engine* engine{};
    SwapChain* surface{};
    filament::Scene* world{};
    Renderer* renderer{};
    ColorGrading* cabinGrade{};
    ColorGrading* exteriorGrade{};
    View* view{};
    utils::Entity cameraEntity{}, sun{};
    Camera* camera{};
    gltfio::MaterialProvider* materials{};
    gltfio::AssetLoader* loader{};
    std::unique_ptr<gltfio::TextureProvider> textureDecoder;
    gltfio::FilamentAsset* car{};
    gltfio::FilamentAsset* yard{};
    std::unique_ptr<RearMirrors> mirrors;
    std::unique_ptr<VehicleLights> lights;
    // Borrowed from yard. These are the three horizontal surfaces the car can cross.
    std::vector<MaterialInstance*> pavement;
    struct Wheel {
        TransformManager::Instance pivot;
        math::float3 center;
    };
    std::array<Wheel, 4> wheels{};
    TransformManager::Instance driverEye{};
    TransformManager::Instance steeringWheel{};
    math::mat4f steeringRest{};
    TransformManager::Instance speedNeedle{};
    math::mat4f needleRest{};
    Texture* skyTexture{};
    Texture* reflections{};
    Skybox* sky{};
    IndirectLight* light{};
    IndirectLight* bayLight{};
    std::unique_ptr<InspectionReflections> bayReflections;
    bool highQualityRequested{};

    void configureSampling() {
        const auto viewport = view->getViewport();
        const auto longSide = std::max(viewport.width, viewport.height);
        const auto shortSide = std::min(viewport.width, viewport.height);
        const float maxScale = std::min({highQualityRequested ? 2.f : 1.f,
                3840.f / std::max(1u, longSide), 2160.f / std::max(1u, shortSide)});
        // Drive at up to native resolution. Reserve supersampling for inspection.
        const float minScale = highQualityRequested ? maxScale : std::min(.5f, maxScale);
        view->setDynamicResolutionOptions({
            .minScale = math::float2(minScale), .maxScale = math::float2(maxScale),
            .sharpness = 0.f, .enabled = true,
            .homogeneousScaling = true
        });
        if (!view->getDynamicResolutionOptions().enabled) {
            // Filament also supports fixed scaling on backends without GPU timers.
            const math::float2 fallback(std::min(.75f, maxScale));
            view->setDynamicResolutionOptions({.minScale = fallback, .maxScale = fallback, .enabled = true});
        }
        const bool supersampled = highQualityRequested && maxScale > 1.f;
        view->setAntiAliasing(supersampled ? AntiAliasing::NONE : AntiAliasing::FXAA);
    }

    void loadModel(gltfio::FilamentAsset*& result, const fs::path& path) {
        auto bytes = readAsset(path);
        result = loader->createAsset(bytes.data(), static_cast<uint32_t>(bytes.size()));
        if (!result || result->getResourceUriCount() != 0) {
            throw std::runtime_error("Esperado GLB autocontido: " + path.string());
        }
        gltfio::ResourceLoader resources({engine, nullptr, true});
        resources.addTextureProvider("image/png", textureDecoder.get());
        resources.addTextureProvider("image/jpeg", textureDecoder.get());
        if (!resources.loadResources(result)) {
            throw std::runtime_error("Falha ao carregar geometria ou texturas: " + path.string());
        }
        result->releaseSourceData();
        world->addEntities(result->getEntities(), result->getEntityCount());
    }

    Texture* cubemap(const fs::path& path, math::float3* harmonics = nullptr) {
        auto data = readAsset(path);
        auto bundle = std::make_unique<image::Ktx1Bundle>(data.data(), data.size());
        if (harmonics && !bundle->getSphericalHarmonics(harmonics)) {
            throw std::runtime_error("Irradiância ausente: " + path.string());
        }
        // The reader takes ownership until the backend has consumed the data.
        return ktxreader::Ktx1Reader::createTexture(engine, bundle.release(), false);
    }

    void initialize(void* nativeWindow, const fs::path& dir) {
        engine = Engine::create(Engine::Backend::VULKAN);
        if (!engine) throw std::runtime_error("Falha ao iniciar Filament Vulkan");
        surface = engine->createSwapChain(nativeWindow);
        if (!surface) throw std::runtime_error("Janela incompatível com Filament Vulkan");
        world = engine->createScene();
        view = engine->createView();
        renderer = engine->createRenderer();
        cameraEntity = utils::EntityManager::get().create();
        camera = engine->createCamera(cameraEntity);
        // Keep the lacquer's pigment visible as its white specular highlights
        // approach display white. This LUT is generated once at startup.
        const PBRNeutralToneMapper daylightMapper;
        exteriorGrade = ColorGrading::Builder().toneMapper(&daylightMapper)
            .whiteBalance(.125f, .015f).saturation(.93f)
            .curves(math::float3{.844f}, math::float3{.18f}, math::float3{1.f}).build(*engine);
        // Balance the cool skylight in the cabin and retain detail through the windshield.
        cabinGrade = ColorGrading::Builder()
            .whiteBalance(.202f, .015f).saturation(.95f)
            .curves(math::float3{.859f}, math::float3{.18f}, math::float3{1.f}).build(*engine);
        view->setScene(world);
        view->setCamera(camera);
        configureSampling();
        materials = gltfio::createUbershaderProvider(engine, UBERARCHIVE_DEFAULT_DATA, UBERARCHIVE_DEFAULT_SIZE);
        loader = gltfio::AssetLoader::create({engine, materials});
        textureDecoder.reset(gltfio::createStbProvider(engine));
        loadModel(yard, dir / "yard.glb");
        loadModel(car, dir / "gol.glb");
        lights = std::make_unique<VehicleLights>(*engine, *car);
        auto* yardInstance = yard->getInstance();
        for (size_t i = 0; i < yardInstance->getMaterialInstanceCount(); ++i) {
            auto* material = yardInstance->getMaterialInstances()[i];
            const std::string_view name = material->getName();
            if (name == "asphalt" || name == "paint" || name == "amber")
                pavement.push_back(material);
        }
        if (pavement.size() != 3) throw std::runtime_error("Materiais de piso ausentes em yard.glb");

        auto& transforms = engine->getTransformManager();
        const auto requireNode = [this](const char* name) {
            auto entity = car->getFirstEntityByName(name);
            if (!entity) throw std::runtime_error(std::string("Nó ausente em gol.glb: ") + name);
            return entity;
        };
        constexpr const char* wheelNames[] = {"FrontLeft", "FrontRight", "RearLeft", "RearRight"};
        for (size_t i = 0; i < wheels.size(); ++i) {
            const auto pivot = transforms.getInstance(requireNode(wheelNames[i]));
            wheels[i] = {pivot, transforms.getTransform(pivot)[3].xyz};
        }
        // Shadow maps treat transparent glass as an opaque caster. The body
        // retains its shadows while daylight passes through both glazing skins.
        auto& renderables = engine->getRenderableManager();
        for (const char* glass : {"GlassOuter", "GlassInner"}) {
            const auto instance = renderables.getInstance(requireNode(glass));
            if (!instance) throw std::runtime_error(std::string("Vidro sem malha em gol.glb: ") + glass);
            renderables.setCastShadows(instance, false);
        }
        // The outer locking bead sits on the exterior glazing surface. The
        // interior moulding and A-pillars already frame the driver's view.
        const auto outerSeal = renderables.getInstance(requireNode("WindowLockStrips"));
        if (!outerSeal) throw std::runtime_error("Guarnição sem malha em gol.glb: WindowLockStrips");
        renderables.setLayerMask(outerSeal, 0xff, 0x04);
        driverEye = transforms.getInstance(requireNode("DriverEye"));
        steeringWheel = transforms.getInstance(requireNode("SteeringWheel"));
        steeringRest = transforms.getTransform(steeringWheel);
        speedNeedle = transforms.getInstance(requireNode("SpeedNeedle"));
        needleRest = transforms.getTransform(speedNeedle);
        mirrors = std::make_unique<RearMirrors>(*engine, *world, *car, dir.string().c_str());

        math::float3 sh[9];
        reflections = cubemap(dir / "daylight/daylight_ibl.ktx", sh);
        skyTexture = cubemap(dir / "daylight/daylight_skybox.ktx");
        // Orient both the photograph and its measured solar disc in the yard.
        const auto parkRotation = math::quatf::fromAxisAngle(math::float3{0,1,0}, 2.08f);
        const auto sunDirection = parkRotation * math::float3{.422f,-.706f,-.574f};
        light = IndirectLight::Builder().rotation(math::mat3f(parkRotation))
                    .reflections(reflections).irradiance(3, sh)
                    .intensity(57700.f).build(*engine);
        bayReflections = std::make_unique<InspectionReflections>(*engine, dir / "inspection_probes");
        bayLight = IndirectLight::Builder().rotation(math::mat3f(parkRotation))
                    .reflections(bayReflections->texture()).irradiance(3, sh)
                    .intensity(57700.f).build(*engine);
        sky = Skybox::Builder().environment(skyTexture).showSun(false).build(*engine);
        world->setIndirectLight(light);
        world->setSkybox(sky);
        sun = utils::EntityManager::get().create();
        LightManager::ShadowOptions shadows;
        shadows.mapSize = 2048;
        shadows.shadowFar = 72.f;
        shadows.shadowCascades = 2;
        shadows.cascadeSplitPositions[0] = .16f;
        shadows.stable = true;
        LightManager::Builder(LightManager::Type::SUN)
            .direction(sunDirection).color({1.f,.900f,.774f}).intensity(98000.f)
            .castShadows(true).shadowOptions(shadows).build(*engine, sun);
        world->addEntity(sun);
    }

    ~Scene() {
        if (!engine) return;
        engine->flushAndWait();
        engine->destroy(view);
        engine->destroy(cabinGrade);
        engine->destroy(exteriorGrade);
        mirrors.reset();
        lights.reset();
        engine->destroy(world);
        if (loader) {
            if (car) loader->destroyAsset(car);
            if (yard) loader->destroyAsset(yard);
            gltfio::AssetLoader::destroy(&loader);
        }
        if (materials) {
            materials->destroyMaterials();
            delete materials;
        }
        textureDecoder.reset();
        engine->destroy(bayLight);
        bayReflections.reset();
        engine->destroy(light);
        engine->destroy(sky);
        engine->destroy(reflections);
        engine->destroy(skyTexture);
        if (sun) {
            engine->destroy(sun);
            utils::EntityManager::get().destroy(sun);
        }
        if (cameraEntity) {
            engine->destroyCameraComponent(cameraEntity);
            utils::EntityManager::get().destroy(cameraEntity);
        }
        engine->destroy(renderer);
        engine->destroy(surface);
        Engine::destroy(&engine);
    }
};

Yard::Yard(void* nativeWindow, const char* assetDirectory) {
    auto scene = std::make_unique<Scene>();
    scene->initialize(nativeWindow, assetDirectory);
    scene_ = scene.release();
}

Yard::~Yard() { delete scene_; }

void Yard::setHeadlights(bool enabled) {
    scene_->lights->setHeadlights(enabled);
}

void Yard::setHighQuality(bool enabled) {
    scene_->highQualityRequested = enabled;
    scene_->configureSampling();
}

bool Yard::highQuality() const {
    return scene_->highQualityRequested;
}

void Yard::draw(const Pose& pose, int pixelWidth, int pixelHeight, const CameraView& camera) {
    if (pixelWidth < 1 || pixelHeight < 1) return;
    auto& s = *scene_;
    auto* light = s.bayReflections->update(pose.x, pose.z) ? s.bayLight : s.light;
    if (light != s.world->getIndirectLight()) s.world->setIndirectLight(light);
    s.lights->update(pose.brakeLights, pose.reverseLights);
    const math::quatf orientation{pose.qw, pose.qx, pose.qy, pose.qz};
    const math::float3 position{pose.x, pose.y, pose.z};
    auto& transforms = s.engine->getTransformManager();
    transforms.setTransform(transforms.getInstance(s.car->getRoot()),
        math::mat4f::translation(position) * math::mat4f(orientation));

    // Project the precomputed hemispherical visibility into the vehicle's XZ
    // frame. Filament's glTF material multiplies the UV row by this matrix.
    const float heading = chassis_heading(pose);
    const float c = std::cos(heading), h = std::sin(heading);
    const float u = .5f - (c * pose.x - h * pose.z) / 6.f;
    const float v = .5f - (h * pose.x + c * pose.z) / 8.f;
    const math::mat3f projection(c/6.f, -h/6.f, u, h/8.f, c/8.f, v, 0.f, 0.f, 1.f);
    const auto up = orientation * math::float3{0,1,0};
    const float proximity = std::clamp(1.f - std::max(0.f, pose.y - .04f) / .38f, 0.f, 1.f)
                          * std::clamp((up.y - .7f) / .28f, 0.f, 1.f);
    for (auto* material : s.pavement) {
        material->setParameter("occlusionUvMatrix", projection);
        material->setParameter("aoStrength", proximity);
    }

    for (size_t i = 0; i < s.wheels.size(); ++i) {
        const auto& wheel = s.wheels[i];
        const auto& state = pose.wheels[i];
        const math::float3 center{wheel.center.x, state.y, wheel.center.z};
        const auto steering = math::quatf::fromAxisAngle(math::float3{0,1,0}, state.steering);
        const auto spin = math::quatf::fromAxisAngle(math::float3{1,0,0}, state.rotation);
        transforms.setTransform(wheel.pivot, math::mat4f::translation(center) * math::mat4f(steering * spin));
    }

    // Positive wheel steering about +Y is left. Viewed from the seat, a
    // positive handwheel angle about the inclined column is counterclockwise.
    const float steeringAngle = .5f * (pose.wheels[0].steering + pose.wheels[1].steering);
    const float handwheelAngle = std::clamp(steeringAngle * (270.f / 32.f), -4.7124f, 4.7124f);
    const math::float3 columnAxis{0, std::sin(.29f), std::cos(.29f)};
    transforms.setTransform(s.steeringWheel, s.steeringRest *
        math::mat4f(math::quatf::fromAxisAngle(columnAxis, handwheelAngle)));
    const float kmh = std::min(200.f, std::abs(pose.speed) * 3.6f);
    const float angle = (-kmh * 270.f / 200.f) * std::numbers::pi_v<float> / 180.f;
    transforms.setTransform(s.speedNeedle, s.needleRest *
        math::mat4f(math::quatf::fromAxisAngle(math::float3{0,0,1}, angle)));

    const double aspect = double(pixelWidth) / pixelHeight;
    const float zoom = std::clamp(camera.zoom, .72f, 1.8f);
    // The driver's eye adapts to the darker cabin. Keep both views metered to
    // daylight so the road remains readable through the windshield.
    s.camera->setExposure(camera.cockpit ? 8.26f : 11.25f, 1.f / 125.f, 100.f);
    if (camera.cockpit) {
        // A shoulder check moves the eye towards the aisle to clear the headrest.
        const float shoulder = std::clamp((std::abs(camera.yaw) - 1.35f) / 1.2f, 0.f, 1.f);
        const auto& eyeFrame = transforms.getWorldTransform(s.driverEye);
        const auto eyeOffset = mix(math::float3{.052f, -.012f, -.041f},
                                   math::float3{.21f, 0, 0}, shoulder);
        const math::float3 eye = (eyeFrame * math::float4{eyeOffset, 1.f}).xyz;
        const auto yaw = math::quatf::fromAxisAngle(math::float3{0,1,0},
            std::clamp(camera.yaw, -2.83f, 2.83f));
        // The neutral sightline includes the instruments. Manual look still reaches
        // both original pitch limits, and returns to level for a shoulder check.
        const float restPitch = -.224f * (1.f - shoulder);
        const float glance = std::clamp(camera.pitch, -1.13f, .87f);
        const float tilt = glance < 0.f ? std::lerp(restPitch, -1.13f, -glance / 1.13f)
                                        : std::lerp(restPitch, .87f, glance / .87f);
        const auto pitch = math::quatf::fromAxisAngle(math::float3{1,0,0}, tilt);
        const math::float3 ahead = eyeFrame.upperLeft() * (yaw * pitch * math::float3{0,0,-1});
        s.camera->lookAt(math::double3(eye), math::double3(eye + ahead),
                         math::double3(eyeFrame[1].xyz));
        constexpr double radians = std::numbers::pi / 180.;
        const double fov = 2. * std::atan(std::tan(61. * radians / 2.) / zoom) / radians;
        s.camera->setProjection(fov, aspect, .035, 330.);
    } else {
        const auto chase = chase_placement(pose, camera);
        s.camera->lookAt({chase.eye.x, chase.eye.y, chase.eye.z},
                         {chase.target.x, chase.target.y, chase.target.z});
        s.camera->setProjection(chase.fov, aspect, .09, 330.);
    }
    // Fade the halogen halo out towards the side of the car. Skip the
    // full-screen bloom pass in chase and cockpit, where the lamps are hidden.
    const float facing = !camera.cockpit && s.lights->headlightsOn()
        ? std::clamp(-2.f * std::cos(camera.yaw + camera.chaseLag), 0.f, 1.f) : 0.f;
    s.view->setBloomOptions({.strength = .20f * facing, .levels = 5, .enabled = facing > 0.f});
    s.view->setAmbientOcclusionOptions(camera.cockpit ? cabinOcclusion : exteriorOcclusion);
    s.view->setColorGrading(camera.cockpit ? s.cabinGrade : s.exteriorGrade);
    s.view->setVisibleLayers(0x06, camera.cockpit ? 0x02 : 0x04);
    const Viewport viewport{0, 0, static_cast<uint32_t>(pixelWidth), static_cast<uint32_t>(pixelHeight)};
    if (s.view->getViewport() != viewport) {
        s.view->setViewport(viewport);
        s.configureSampling();
    }
    if (s.renderer->beginFrame(s.surface)) {
        if (camera.cockpit) s.mirrors->update(*s.camera, *s.renderer);
        s.renderer->render(s.view);
        s.renderer->endFrame();
    }
}

}  // namespace wave
