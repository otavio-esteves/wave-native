#pragma once

#include <memory>

namespace filament {
class Camera;
class Engine;
class Renderer;
class Scene;
namespace gltfio { class FilamentAsset; }
}

namespace wave {

// The optical mounts use local XY for the glass, with +Z facing the driver.
class RearMirrors {
public:
    RearMirrors(filament::Engine& engine, filament::Scene& scene, filament::gltfio::FilamentAsset& car,
               const char* assetDirectory);
    ~RearMirrors();
    void update(const filament::Camera& driver, filament::Renderer& renderer);

private:
    struct State;
    std::unique_ptr<State> state_;
};

}
