#pragma once

#include "core/drive_types.hpp"

#include <algorithm>
#include <cmath>
#include <numbers>

namespace wave {

struct CameraView {
    bool cockpit{};
    float yaw{}, pitch{};  // Mouse inspection angles, radians.
    float zoom{1.f};
    float chaseLag{};     // Filtered azimuth relative to the chassis, radians.
};

inline float chassis_heading(const Pose& pose) {
    // Azimuth of the local +Z (rear) vector projected onto the yard.
    return std::atan2(2.f * (pose.qx * pose.qz + pose.qw * pose.qy),
                      1.f - 2.f * (pose.qx * pose.qx + pose.qy * pose.qy));
}

class ChaseCamera {
public:
    void update(CameraView& camera, const Pose& pose, float seconds, bool inspecting) {
        constexpr float turn = 2.f * std::numbers::pi_v<float>;
        const float heading = chassis_heading(pose);
        const float dt = std::clamp(seconds, 0.f, .25f);
        const bool teleported = initialized && std::hypot(pose.x - previousX, pose.z - previousZ) > 5.f;
        if (teleported) camera = {.cockpit = camera.cockpit};
        if (initialized && !teleported) {
            const float error = std::remainder(filteredHeading - heading, turn);
            // Bound the lag during a spin so the camera stays behind the chassis.
            camera.chaseLag = std::clamp(error * std::exp(-8.5f * dt), -.21f, .21f);
        } else {
            camera.chaseLag = 0;
        }
        filteredHeading = heading + camera.chaseLag;
        previousX = pose.x;
        previousZ = pose.z;
        initialized = true;

        if (!camera.cockpit && !inspecting) {
            const float remaining = std::exp(-3.8f * dt);
            camera.yaw *= remaining;
            camera.pitch *= remaining;
        }
    }

private:
    bool initialized{};
    float filteredHeading{}, previousX{}, previousZ{};
};

struct ChasePlacement {
    struct Point { float x, y, z; };
    Point eye, target;
    float fov;
};

inline ChasePlacement chase_placement(const Pose& pose, const CameraView& camera) {
    const float heading = chassis_heading(pose);
    const float azimuth = heading + camera.chaseLag + camera.yaw;
    const float elevation = std::clamp(.185f + camera.pitch, -.055f, 1.24f);
    const float speed = std::clamp(std::abs(pose.speed) / 20.f, 0.f, 1.f);
    const float radius = (5.50f + .42f * speed) / std::clamp(camera.zoom, .72f, 1.8f);
    const float groundRadius = radius * std::cos(elevation);
    ChasePlacement::Point eye{pose.x + std::sin(azimuth) * groundRadius,
                              pose.y + .8f + std::sin(elevation) * radius,
                              pose.z + std::cos(azimuth) * groundRadius};
    // Ease a low inspection angle above the 1 m perimeter before crossing it.
    const float wallDistance = std::min(22.f - std::abs(eye.x), 36.f - std::abs(eye.z));
    const float nearWall = std::clamp(1.f - wallDistance, 0.f, 1.f);
    eye.y = std::lerp(eye.y, std::max(eye.y, 1.24f), nearWall * nearWall * (3.f - 2.f * nearWall));
    // Look down the road when following. A side or front inspection faces the body.
    const float lead = (1.05f + .75f * speed) * std::max(0.f, std::cos(camera.yaw));
    const ChasePlacement::Point target{pose.x - std::sin(heading) * lead,
                                       std::max(1.30f, pose.y + 1.30f),
                                       pose.z - std::cos(heading) * lead};
    return {eye, target, 45.f + 3.f * speed};
}

}  // namespace wave
