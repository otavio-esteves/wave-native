#include "game/chase_camera.hpp"

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <numbers>

namespace {
void check(bool condition, const char* message) {
    if (!condition) {
        std::fprintf(stderr, "%s\n", message);
        std::exit(1);
    }
}
void set_heading(wave::Pose& pose, float radians) {
    pose.qy = std::sin(.5f * radians);
    pose.qw = std::cos(.5f * radians);
}
}

int main() {
    constexpr float pi = std::numbers::pi_v<float>;
    wave::Pose pose;
    wave::CameraView camera;
    wave::ChaseCamera follow;
    follow.update(camera, pose, 0, false);
    const auto start = wave::chase_placement(pose, camera);
    check(!camera.cockpit && std::abs(start.eye.x) < 1e-6f && start.eye.z > 4.f &&
          std::abs(start.target.x) < 1e-6f && start.target.z < 0,
          "The default camera must start on the longitudinal centreline behind the car.");
    // Project two points on the stationary Gol into the frame (0 = top).
    const auto screen_y = [&](float height, float z) {
        const float aim = std::atan2(start.target.y - start.eye.y, start.eye.z - start.target.z);
        const float ray = std::atan2(height - start.eye.y, start.eye.z - z);
        return .5f - .5f * std::tan(ray - aim) / std::tan(start.fov * pi / 360.f);
    };
    const float roof = screen_y(1.37f, .75f);
    const float rearTyre = screen_y(0.f, 1.179f);
    check(roof > .37f && roof < .49f && rearTyre > .75f && rearTyre < .90f,
          "Leave road visible above the roof and ground below the rear tyres.");
    // Cross the -pi/pi seam in a continuous turn without swinging to the side.
    for (int i = 0; i <= 240; ++i) {
        set_heading(pose, i * .018f);
        follow.update(camera, pose, 1.f / 60.f, false);
        check(camera.chaseLag > -.22f && camera.chaseLag <= 1e-5f, "Wrong lag through a turn.");
    }
    // Reverse and sideways displacement must never flip the follow direction.
    pose.speed = -7.f;
    for (int i = 0; i < 120; ++i) {
        pose.x += .018f;
        follow.update(camera, pose, 1.f / 60.f, false);
    }
    const auto reverse = wave::chase_placement(pose, camera);
    const float heading = wave::chassis_heading(pose);
    const float rear = (reverse.eye.x - pose.x) * std::sin(heading) +
                       (reverse.eye.z - pose.z) * std::cos(heading);
    check(rear > 5.f && std::abs(camera.chaseLag) < 1e-5f, "Lost the rear of a reversing car.");

    camera.yaw = pi / 2.f;
    camera.pitch = -.2f;
    follow.update(camera, pose, .1f, true);
    check(std::abs(camera.yaw - pi / 2.f) < 1e-6f, "Held inspection should remain stationary.");
    follow.update(camera, pose, 1.f / 60.f, false);
    check(camera.yaw > 1.f && camera.yaw < pi / 2.f, "Release must ease back from inspection.");
    for (int i = 0; i < 120; ++i) follow.update(camera, pose, 1.f / 60.f, false);
    check(std::abs(camera.yaw) < .001f && std::abs(camera.pitch) < .001f, "Inspection failed to recenter.");
    camera.cockpit = true;
    camera.yaw = 1.2f;
    follow.update(camera, pose, .1f, false);
    check(camera.yaw == 1.2f, "Chase return must preserve cockpit free look.");

    camera.cockpit = false;
    pose = {};
    pose.z = 33.f;
    follow.update(camera, pose, 1.f / 60.f, false);
    check(camera.yaw == 0 && camera.chaseLag == 0, "A teleport must re-anchor immediately.");
    camera.pitch = -.375f;
    const auto wall = wave::chase_placement(pose, camera);
    const float crossing = (36.f - wall.target.z) / (wall.eye.z - wall.target.z);
    check(crossing > 0 && crossing < 1 &&
          std::lerp(wall.target.y, wall.eye.y, crossing) > 1.1f,
          "The line of sight must clear the top of the perimeter wall.");

    pose = {};
    pose.z = 17.f;
    camera.zoom = .72f;
    camera.pitch = .92f;
    for (int degree = 0; degree < 360; ++degree) {
        camera.yaw = degree * pi / 180.f;
        const auto inspected = wave::chase_placement(pose, camera);
        const float distance = std::hypot(inspected.eye.x - pose.x, inspected.eye.y - .8f,
                                          inspected.eye.z - pose.z);
        check(inspected.eye.y < 3.56f && std::abs(distance - 5.5f / .72f) < .001f,
              "An overhead inspection must fit below the trusses without zooming into the car.");
    }
    pose.z = -18.f;
    check(wave::chase_placement(pose, camera).eye.y > 7.f,
          "The elevated inspection must regain its full height in the open yard.");
    pose.x = 20.8f;
    pose.z = 15.55f;
    camera.pitch = 0.f;
    camera.yaw = pi / 2.f;
    const auto pillar = wave::chase_placement(pose, camera);
    check(pillar.eye.x > 21.7f && pillar.eye.x < 22.54f,
          "The side inspection must stay outside the support footing and clear of the car.");
    pose.x = -14.f;
    pose.z = -34.5f;
    camera.yaw = pi;
    const auto shop = wave::chase_placement(pose, camera);
    check(shop.eye.z > -38.1f && shop.eye.z < -37.6f,
          "The far-end inspection must stop ahead of the workshop awning.");
}
