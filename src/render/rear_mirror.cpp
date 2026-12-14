#include "render/rear_mirror.hpp"
#include "render/read_asset.hpp"

#include <filament/Box.h>
#include <filament/Camera.h>
#include <filament/Engine.h>
#include <filament/Frustum.h>
#include <filament/IndexBuffer.h>
#include <filament/Material.h>
#include <filament/MaterialInstance.h>
#include <filament/RenderableManager.h>
#include <filament/RenderTarget.h>
#include <filament/Renderer.h>
#include <filament/Scene.h>
#include <filament/Texture.h>
#include <filament/TextureSampler.h>
#include <filament/TransformManager.h>
#include <filament/VertexBuffer.h>
#include <filament/View.h>
#include <filament/Viewport.h>
#include <gltfio/FilamentAsset.h>
#include <utils/EntityManager.h>

#include <array>
#include <cmath>
#include <filesystem>
#include <stdexcept>
#include <string>

namespace wave {
using namespace filament;

namespace {
struct Vertex { float x, y, z, u, v; };
constexpr Vertex glassVertices[] = {
    {-.5f, -.5f, 0, 0, 0}, {.5f, -.5f, 0, 1, 0},
    {-.5f,  .5f, 0, 0, 1}, {.5f,  .5f, 0, 1, 1},
};
constexpr uint16_t indices[] = {0, 1, 2, 2, 1, 3};

struct Mirror {
    utils::Entity glass{}, cameraEntity{};
    Texture *color{}, *depth{};
    RenderTarget* target{};
    View* view{};
    Camera* camera{};
    MaterialInstance* instance{};
};
}

struct RearMirrors::State {
    Engine& engine;
    Scene& scene;
    Material* material{};
    VertexBuffer* vertices{};
    IndexBuffer* triangles{};
    std::array<Mirror, 3> mirrors{};

    State(Engine& engine, Scene& scene) : engine(engine), scene(scene) {}

    void build(gltfio::FilamentAsset& car, const std::filesystem::path& directory) {
        const auto package = readAsset(directory / "rear_mirror.filamat", 8 * 1024 * 1024);
        material = Material::Builder().package(package.data(), package.size()).build(engine);
        if (!material) throw std::runtime_error("Material de retrovisor incompatível");
        if (!Texture::isTextureFormatSupported(engine, Texture::InternalFormat::RGBA16F) ||
            !Texture::isTextureFormatSupported(engine, Texture::InternalFormat::DEPTH16))
            throw std::runtime_error("Formato de textura incompatível com os retrovisores do Gol");

        vertices = VertexBuffer::Builder().vertexCount(4).bufferCount(1)
            .attribute(VertexAttribute::POSITION, 0, VertexBuffer::AttributeType::FLOAT3, 0, sizeof(Vertex))
            .attribute(VertexAttribute::UV0, 0, VertexBuffer::AttributeType::FLOAT2, 3 * sizeof(float), sizeof(Vertex))
            .build(engine);
        vertices->setBufferAt(engine, 0, {glassVertices, sizeof(glassVertices)});
        triangles = IndexBuffer::Builder().indexCount(6).bufferType(IndexBuffer::IndexType::USHORT).build(engine);
        triangles->setBuffer(engine, {indices, sizeof(indices)});

        const auto mount = [&car](const char* name) {
            auto entity = car.getFirstEntityByName(name);
            if (!entity) throw std::runtime_error(std::string("Retrovisor ausente no Gol: ") + name);
            return entity;
        };
        addMirror(mirrors[0], mount("MirrorCenter"), {}, {.220f, .053f}, .006f, 448, 108);
        auto& renderables = engine.getRenderableManager();
        const char* sides[] = {"LeftMirror", "RightMirror"};
        for (size_t i = 0; i < 2; ++i) {
            const auto glass = mount(sides[i]);
            const auto renderable = renderables.getInstance(glass);
            if (!renderable) throw std::runtime_error(std::string("Espelho lateral sem malha: ") + sides[i]);
            const Box bounds = renderables.getAxisAlignedBoundingBox(renderable);
            // The silver glTF face serves the chase camera. From the seat the same opening
            // shows the reflected scene, with the eye moving relative to the housing.
            renderables.setLayerMask(renderable, 0xff, 0x04);
            addMirror(mirrors[i + 1], glass, bounds.center, bounds.halfExtent.xy * 2.f, .005f, 256, 128);
        }
    }

    void addMirror(Mirror& m, utils::Entity mount, math::float3 center, math::float2 size,
                   float radius, unsigned width, unsigned height) {
        auto& transforms = engine.getTransformManager();
        m.color = Texture::Builder().width(width).height(height).levels(1)
            .usage(Texture::Usage::COLOR_ATTACHMENT | Texture::Usage::SAMPLEABLE)
            .format(Texture::InternalFormat::RGBA16F).build(engine);
        m.depth = Texture::Builder().width(width).height(height).levels(1)
            .usage(Texture::Usage::DEPTH_ATTACHMENT).format(Texture::InternalFormat::DEPTH16).build(engine);
        m.target = RenderTarget::Builder().texture(RenderTarget::AttachmentPoint::COLOR, m.color)
            .texture(RenderTarget::AttachmentPoint::DEPTH, m.depth).build(engine);
        m.view = engine.createView();
        m.cameraEntity = utils::EntityManager::get().create();
        m.camera = engine.createCamera(m.cameraEntity);
        m.view->setCamera(m.camera);
        m.view->setScene(&scene);
        m.view->setRenderTarget(m.target);
        m.view->setViewport({0, 0, width, height});
        // The driver's view tone-maps the reflected linear light. The reflection
        // pass excludes the three live surfaces and samples no screen-space glass.
        m.view->setPostProcessingEnabled(false);
        m.view->setScreenSpaceRefractionEnabled(false);
        m.view->setShadowingEnabled(false);
        m.view->setVisibleLayers(0xff, 0x01);
        m.instance = material->createInstance();
        m.instance->setParameter("glassShape", math::float3{size, radius});
        m.instance->setParameter("reflection", m.color,
            TextureSampler(TextureSampler::MinFilter::LINEAR, TextureSampler::MagFilter::LINEAR));
        m.glass = utils::EntityManager::get().create();
        transforms.create(m.glass, transforms.getInstance(mount),
            math::mat4f::translation(center) * math::mat4f::scaling(math::float3{size, 1.f}));
        const auto result = RenderableManager::Builder(1)
            .boundingBox({{0,0,0}, {.5f, .5f, .001f}})
            .layerMask(0xff, 0x02).castShadows(false).receiveShadows(false)
            .material(0, m.instance)
            .geometry(0, RenderableManager::PrimitiveType::TRIANGLES, vertices, triangles)
            .build(engine, m.glass);
        if (result != RenderableManager::Builder::Success)
            throw std::runtime_error("Falha ao criar a superfície do retrovisor");
        scene.addEntity(m.glass);
    }

    ~State() {
        for (auto& m : mirrors) {
            engine.destroy(m.view);
            if (m.glass) {
                scene.remove(m.glass);
                engine.destroy(m.glass);
                utils::EntityManager::get().destroy(m.glass);
            }
            if (m.cameraEntity) {
                engine.destroyCameraComponent(m.cameraEntity);
                utils::EntityManager::get().destroy(m.cameraEntity);
            }
            engine.destroy(m.instance);
            engine.destroy(m.target);
            engine.destroy(m.depth);
            engine.destroy(m.color);
        }
        engine.destroy(triangles);
        engine.destroy(vertices);
        engine.destroy(material);
    }
};

RearMirrors::RearMirrors(Engine& engine, Scene& scene, gltfio::FilamentAsset& car, const char* assetDirectory)
    : state_(std::make_unique<State>(engine, scene)) {
    state_->build(car, assetDirectory);
}

RearMirrors::~RearMirrors() = default;

void RearMirrors::update(const Camera& driver, Renderer& renderer) {
    const auto& transforms = state_->engine.getTransformManager();
    const auto frustum = driver.getFrustum();
    const auto eye = driver.getPosition();
    for (auto& mirror : state_->mirrors) {
        const auto plane = transforms.getWorldTransform(transforms.getInstance(mirror.glass));
        const math::double3 center = plane[3].xyz;
        const double halfWidth = .5 * length(plane[0].xyz), halfHeight = .5 * length(plane[1].xyz);
        const double radius = std::hypot(halfWidth, halfHeight);
        if (!frustum.intersects(math::float4{plane[3].xyz, float(radius)})) continue;
        const math::double3 normal = normalize(plane[2].xyz);
        const double distance = dot(eye - center, normal);
        if (distance <= .01) continue;
        const math::double3 right = normalize(plane[0].xyz), up = normalize(plane[1].xyz);
        const auto virtualEye = eye - normal * (2.0 * distance);
        const double clip = distance + .006;
        const auto offset = center - virtualEye;
        const double x = dot(offset, -right), y = dot(offset, up);
        const double scale = clip / distance;
        mirror.camera->setProjection(Camera::Projection::PERSPECTIVE,
            (x - halfWidth) * scale, (x + halfWidth) * scale,
            (y - halfHeight) * scale, (y + halfHeight) * scale, clip, 330.);
        mirror.camera->setExposure(driver.getAperture(), driver.getShutterSpeed(), driver.getSensitivity());
        mirror.camera->lookAt(virtualEye, virtualEye + normal, up);
        renderer.render(mirror.view);
    }
}
}
