#pragma once

#include <memory>
#include <utils/Entity.h>

namespace filament {
class Camera;
class Engine;
class Renderer;
class Scene;
}

namespace wave {

// The mount's +Z faces the driver. Its local XY plane is the reflecting glass.
class RearMirror {
public:
    RearMirror(filament::Engine& engine, filament::Scene& scene, utils::Entity mount,
               const char* assetDirectory);
    ~RearMirror();
    void update(const filament::Camera& driver, filament::Renderer& renderer);

private:
    struct State;
    std::unique_ptr<State> state_;
};

}
