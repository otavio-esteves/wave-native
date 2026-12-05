#pragma once

#include "core/drive_types.hpp"
#include <cmath>
#include <numbers>

namespace wave {

inline Pose interpolate(const Pose& a, const Pose& b, float t) {
    Pose p;
    p.x = std::lerp(a.x, b.x, t);
    p.y = std::lerp(a.y, b.y, t);
    p.z = std::lerp(a.z, b.z, t);
    p.speed = std::lerp(a.speed, b.speed, t);
    p.brakeLights = b.brakeLights;
    p.reverseLights = b.reverseLights;
    const float sign = a.qx*b.qx + a.qy*b.qy + a.qz*b.qz + a.qw*b.qw < 0 ? -1.f : 1.f;
    p.qx = std::lerp(a.qx, sign*b.qx, t);
    p.qy = std::lerp(a.qy, sign*b.qy, t);
    p.qz = std::lerp(a.qz, sign*b.qz, t);
    p.qw = std::lerp(a.qw, sign*b.qw, t);
    const float length = std::sqrt(p.qx*p.qx + p.qy*p.qy + p.qz*p.qz + p.qw*p.qw);
    p.qx /= length;
    p.qy /= length;
    p.qz /= length;
    p.qw /= length;
    for (std::size_t i = 0; i < p.wheels.size(); ++i) {
        const auto& from = a.wheels[i];
        const auto& to = b.wheels[i];
        p.wheels[i].y = std::lerp(from.y, to.y, t);
        p.wheels[i].steering = std::lerp(from.steering, to.steering, t);
        const float turn = std::remainder(to.rotation - from.rotation, 2.f * std::numbers::pi_v<float>);
        p.wheels[i].rotation = from.rotation + t * turn;
    }
    return p;
}

}
