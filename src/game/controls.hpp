#pragma once

#include "core/drive_types.hpp"

namespace wave {

struct Pedals {
    bool forward{};
    bool backward{};
    float steering{};
    bool handbrake{};
    bool reset{};
};

// Resolve keyboard intent on each physics tick, so a held pedal changes
// direction even at a low presentation frame rate.
inline Input resolve_pedals(Pedals pedals, float speed_mps, bool reverse) {
    if (pedals.reset)
        return {.reset = true};
    Input input{.steering = pedals.steering, .reverse = reverse,
                .handbrake = pedals.handbrake ? 1.f : 0.f};
    if (pedals.forward == pedals.backward) {
        input.brake = pedals.forward ? 1.f : 0.f;
    } else if ((pedals.forward && speed_mps < -0.1f) || (pedals.backward && speed_mps > 0.1f)) {
        input.brake = 1;
    } else {
        input.reverse = pedals.backward;
        input.throttle = 1;
    }
    return input;
}

}  // namespace wave
