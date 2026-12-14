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
    const float orbitElevation = std::clamp(.185f + camera.pitch, -.055f, 1.24f);
    const float speed = std::clamp(std::abs(pose.speed) / 20.f, 0.f, 1.f);
    // A close wide-angle view makes the nose loom over the roof and hides
    // the tyres. Back off for low inspection angles and zoom with the lens.
    const auto smooth = [](float value) {
        const float t = std::clamp(value, 0.f, 1.f);
        return t * t * (3.f - 2.f * t);
    };
    const float inspection = std::max(smooth(-camera.pitch / .14f),
                                      smooth(std::abs(camera.yaw) / .95f) * smooth((.82f - orbitElevation) / .50f));
    // Keep the rear tyre contact patches in sight below the bumper. Ease back
    // to the original orbit as the driver looks up, down or around the car.
    const float following = (1.f - inspection) * (1.f - smooth(camera.pitch / .36f));
    const float elevation = orbitElevation - .089f * following;
    const float chaseRadius = (5.50f + .95f * following + .42f * speed) / std::clamp(camera.zoom, .72f, 1.8f);
    const float radius = std::lerp(chaseRadius, 8.25f, inspection);
    const float lateral = std::sin(azimuth), longitudinal = std::cos(azimuth);
    // Lower a high orbit under the inspection shelter while keeping the chosen
    // eye-to-car radius. Outside the eaves the height limit recedes continuously.
    const float flatEndZ = pose.z + radius * longitudinal;
    const float pastEaves = std::max({5.10f - std::max(flatEndZ, pose.z),
                                      std::min(flatEndZ, pose.z) - 25.95f, 0.f});
    const float reachX = std::max(std::abs(pose.x), std::abs(pose.x + lateral * radius));
    const float nearKneeBrace = std::clamp(reachX - 19.5f, 0.f, 1.f);
    const float ceiling = std::lerp(3.47f, 2.43f, nearKneeBrace) + 1.5f * pastEaves;
    const float pivotY = pose.y + .8f;
    const float lift = std::min(radius * std::sin(elevation), std::max(0.f, ceiling - pivotY));
    const float groundRadius = std::sqrt(std::max(0.f, radius * radius - lift * lift));
    ChasePlacement::Point eye{pose.x + lateral * groundRadius, pivotY + lift,
                              pose.z + longitudinal * groundRadius};
    // Look down the road when following. A side or front inspection faces the body.
    const float lead = (1.05f + .75f * speed) * std::max(0.f, std::cos(camera.yaw)) * (1.f - inspection);
    const ChasePlacement::Point target{pose.x - std::sin(heading) * lead,
                                       std::max(.89f, pose.y + .89f) + .20f * following - .17f * inspection,
                                       pose.z - std::cos(heading) * lead};
    // A ray to the centre can clear the wall while the bumper is hidden.
    // Project the body footprint onto each wall normal and lift the eye
    // above the line from the lower bumper through the top of the wall.
    const auto clearWall = [&](float center, float extent, float to, float limit) {
        const float past = std::abs(to) - limit;
        if (past <= -1.f) return;
        const float gap = limit - (to < 0.f ? -center : center) - extent;
        // Bound the slope when parked against the wall, and respect the roof.
        const float rise = .85f * std::max(past, 0.f) / std::max(gap, 1.f);
        const float height = std::min(ceiling, 1.24f + rise);
        eye.y = std::lerp(eye.y, std::max(eye.y, height), smooth(1.f + past));
    };
    const float sinH = std::abs(std::sin(heading)), cosH = std::abs(std::cos(heading));
    clearWall(pose.x, 1.95f * sinH + .81f * cosH, eye.x, 22.f);
    clearWall(pose.z, 1.95f * cosH + .81f * sinH, eye.z, 36.f);
    // Keep the whole sightline in front of the pillar rows and the workshop.
    // The bounds include the trim and a margin for the camera's near plane.
    float arm = 1.f;
    const auto avoid = [&](ChasePlacement::Point lo, ChasePlacement::Point hi) {
        float enter = 0.f, leave = arm;
        const auto slab = [&](float from, float to, float low, float high) {
            const float distance = to - from;
            if (std::abs(distance) < 1e-6f) return from >= low && from <= high;
            const float a = (low - from) / distance, b = (high - from) / distance;
            enter = std::max(enter, std::min(a, b));
            leave = std::min(leave, std::max(a, b));
            return enter <= leave;
        };
        if (slab(target.x, eye.x, lo.x, hi.x) && slab(target.y, eye.y, lo.y, hi.y) &&
            slab(target.z, eye.z, lo.z, hi.z) && enter > 0.f) arm = enter;
    };
    avoid({22.36f, -.2f, 5.1f}, {24.05f, 7.4f, 25.95f});
    avoid({-24.05f, -.2f, 5.1f}, {-22.36f, 7.4f, 25.95f});
    avoid({-24.0f, -.2f, -46.9f}, {-3.5f, 4.5f, -37.98f});
    eye = {std::lerp(target.x, eye.x, arm), std::lerp(target.y, eye.y, arm),
           std::lerp(target.z, eye.z, arm)};
    // Widen the lens again when an obstacle shortens the arm.
    constexpr float radians = std::numbers::pi_v<float> / 180.f;
    const float chaseFov = 45.f - 8.f * following + 3.f * speed;
    if (inspection == 0.f) return {eye, target, chaseFov};
    const float distance = std::max(chaseRadius, arm * radius);
    const float scale = (1.f - .15f * inspection) * chaseRadius / distance;
    const float fov = 2.f * std::atan(std::tan(.5f * chaseFov * radians) * scale) / radians;
    return {eye, target, fov};
}

}  // namespace wave
