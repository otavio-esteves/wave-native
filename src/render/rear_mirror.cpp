#include "render/rear_mirror.hpp"

#include <filament/Camera.h>
#include <filament/Engine.h>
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
#include <utils/EntityManager.h>

#include <filesystem>
#include <fstream>
#include <stdexcept>
#include <vector>

namespace wave {
using namespace filament;

namespace {
constexpr double halfWidth = .110, halfHeight = .0265;
constexpr unsigned width = 448, height = 108;
struct Vertex { float x, y, z, u, v; };
constexpr Vertex glassVertices[] = {
    {-float(halfWidth), -float(halfHeight), 0, 0, 0},
    { float(halfWidth), -float(halfHeight), 0, 1, 0},
    {-float(halfWidth),  float(halfHeight), 0, 0, 1},
    { float(halfWidth),  float(halfHeight), 0, 1, 1},
};
constexpr uint16_t indices[] = {0, 1, 2, 2, 1, 3};
}

struct RearMirror::State {
    Engine& engine;
    Scene& scene;
    utils::Entity mount;
    utils::Entity glass{}, cameraEntity{};
    Texture *color{}, *depth{};
    RenderTarget* target{};
    View* view{};
    Camera* camera{};
    Material* material{};
    MaterialInstance* instance{};
    VertexBuffer* vertices{};
    IndexBuffer* triangles{};

    State(Engine& engine, Scene& scene, utils::Entity mount)
        : engine(engine), scene(scene), mount(mount) {}

    void build(const std::filesystem::path& directory) {
        auto& transforms = engine.getTransformManager();
        if (!mount || !transforms.hasComponent(mount))
            throw std::runtime_error("Pivô ausente no Gol: MirrorCenter");
        const auto path = directory / "rear_mirror.filamat";
        std::ifstream file(path, std::ios::binary | std::ios::ate);
        const auto size = file.tellg();
        if (size <= 0 || size > 8 * 1024 * 1024)
            throw std::runtime_error("Material de retrovisor ausente ou inválido: " + path.string());
        std::vector<char> package(static_cast<size_t>(size));
        file.seekg(0);
        if (!file.read(package.data(), size))
            throw std::runtime_error("Falha na leitura: " + path.string());
        material = Material::Builder().package(package.data(), package.size()).build(engine);
        if (!material) throw std::runtime_error("Material de retrovisor incompatível");
        if (!Texture::isTextureFormatSupported(engine, Texture::InternalFormat::RGBA16F) ||
            !Texture::isTextureFormatSupported(engine, Texture::InternalFormat::DEPTH16))
            throw std::runtime_error("Formato de textura incompatível com o retrovisor do Gol");
        color = Texture::Builder().width(width).height(height).levels(1)
            .usage(Texture::Usage::COLOR_ATTACHMENT | Texture::Usage::SAMPLEABLE)
            .format(Texture::InternalFormat::RGBA16F).build(engine);
        depth = Texture::Builder().width(width).height(height).levels(1)
            .usage(Texture::Usage::DEPTH_ATTACHMENT).format(Texture::InternalFormat::DEPTH16).build(engine);
        target = RenderTarget::Builder().texture(RenderTarget::AttachmentPoint::COLOR, color)
            .texture(RenderTarget::AttachmentPoint::DEPTH, depth).build(engine);
        view = engine.createView();
        cameraEntity = utils::EntityManager::get().create();
        camera = engine.createCamera(cameraEntity);
        view->setCamera(camera);
        view->setScene(&scene);
        view->setRenderTarget(target);
        view->setViewport({0, 0, width, height});
        // Mirror receives pre-exposed linear light. Only the driver's view tone-maps the image.
        view->setPostProcessingEnabled(false);
        // The rear window uses alpha blending. A screen-space refraction pass
        // would need to sample the same intermediate buffer used by this view.
        view->setScreenSpaceRefractionEnabled(false);
        view->setShadowingEnabled(false);
        view->setVisibleLayers(0xff, 0x01);

        instance = material->createInstance();
        instance->setParameter("reflection", color,
            TextureSampler(TextureSampler::MinFilter::LINEAR, TextureSampler::MagFilter::LINEAR));
        vertices = VertexBuffer::Builder().vertexCount(4).bufferCount(1)
            .attribute(VertexAttribute::POSITION, 0, VertexBuffer::AttributeType::FLOAT3, 0, sizeof(Vertex))
            .attribute(VertexAttribute::UV0, 0, VertexBuffer::AttributeType::FLOAT2, 3 * sizeof(float), sizeof(Vertex))
            .build(engine);
        vertices->setBufferAt(engine, 0, {glassVertices, sizeof(glassVertices)});
        triangles = IndexBuffer::Builder().indexCount(6).bufferType(IndexBuffer::IndexType::USHORT).build(engine);
        triangles->setBuffer(engine, {indices, sizeof(indices)});
        glass = utils::EntityManager::get().create();
        transforms.create(glass, transforms.getInstance(mount));
        const auto result = RenderableManager::Builder(1)
            .boundingBox({{0,0,0}, {float(halfWidth), float(halfHeight), .001f}})
            .layerMask(0xff, 0x02).castShadows(false).receiveShadows(false)
            .material(0, instance)
            .geometry(0, RenderableManager::PrimitiveType::TRIANGLES, vertices, triangles)
            .build(engine, glass);
        if (result != RenderableManager::Builder::Success)
            throw std::runtime_error("Falha ao criar a superfície do retrovisor");
        scene.addEntity(glass);
    }

    ~State() {
        engine.destroy(view);
        if (glass) {
            scene.remove(glass);
            engine.destroy(glass);
            utils::EntityManager::get().destroy(glass);
        }
        if (cameraEntity) {
            engine.destroyCameraComponent(cameraEntity);
            utils::EntityManager::get().destroy(cameraEntity);
        }
        engine.destroy(instance);
        engine.destroy(material);
        engine.destroy(triangles);
        engine.destroy(vertices);
        engine.destroy(target);
        engine.destroy(depth);
        engine.destroy(color);
    }
};

RearMirror::RearMirror(Engine& engine, Scene& scene, utils::Entity mount, const char* assetDirectory)
    : state_(std::make_unique<State>(engine, scene, mount)) {
    state_->build(assetDirectory);
}

RearMirror::~RearMirror() = default;

void RearMirror::update(const Camera& driver, Renderer& renderer) {
    auto& s = *state_;
    const auto& transforms = s.engine.getTransformManager();
    const auto plane = transforms.getWorldTransform(transforms.getInstance(s.mount));
    const math::double3 center = plane[3].xyz;
    const math::double3 right = normalize(plane[0].xyz);
    const math::double3 up = normalize(plane[1].xyz);
    const math::double3 normal = normalize(plane[2].xyz);
    const auto eye = driver.getPosition();
    const double distance = dot(eye - center, normal);
    if (distance <= .01) return;

    // Reflect the driver's eye in the glass, then project through its four edges.
    // Clipping immediately beyond the glass removes the housing behind the panel.
    const auto virtualEye = eye - normal * (2.0 * distance);
    const double clip = distance + .006;
    const auto offset = center - virtualEye;
    const double x = dot(offset, -right), y = dot(offset, up);
    const double scale = clip / distance;
    s.camera->setProjection(Camera::Projection::PERSPECTIVE,
        (x - halfWidth) * scale, (x + halfWidth) * scale,
        (y - halfHeight) * scale, (y + halfHeight) * scale, clip, 330.);
    s.camera->setExposure(driver.getAperture(), driver.getShutterSpeed(), driver.getSensitivity());
    s.camera->lookAt(virtualEye, virtualEye + normal, up);
    renderer.render(s.view);
}

}
