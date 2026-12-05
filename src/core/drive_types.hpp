#pragma once

#include <array>

namespace wave {

struct Input {
    float throttle{};  // [0, 1]
    float brake{};     // [0, 1]
    float steering{};  // [-1, 1], positive to the right
    bool reverse{};
    bool reset{};
    float handbrake{}; // [0, 1], rear wheels only
};

struct WheelPose {
    float y{};         // Local wheel centre height above the visual origin (m).
    float steering{};  // Radians about local +Y.
    float rotation{};  // Radians about steered +X. Wraps once per revolution.
};

struct Pose {
    float x{}, y{}, z{};              // Visual origin in metres, at tyre ground level.
    float qx{}, qy{}, qz{}, qw{1};    // Local to world. Local forward is -Z.
    float speed{};                    // Signed forward speed in m/s.
    std::array<WheelPose, 4> wheels{};  // Front left, front right, rear left, rear right.
    bool brakeLights{};                // Service brake switch on this tick.
    bool reverseLights{};              // Reverse selected, including while stationary.
};

}  // namespace wave
