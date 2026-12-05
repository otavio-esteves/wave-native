#include "game/controls.hpp"
#include "game/presentation.hpp"
#include "sim/drive.hpp"

#include <cmath>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <numbers>
#include <stdexcept>

namespace {
void check(bool condition, const char* reason) {
    if (!condition)
        throw std::runtime_error(reason);
}

wave::Pose run(wave::Drive& car, wave::Input input, unsigned ticks) {
    for (unsigned i = 0; i < ticks; ++i) {
        car.step(input);
        auto p = car.pose();
        check(std::isfinite(p.x) && std::isfinite(p.y) && std::isfinite(p.z) &&
                  std::isfinite(p.speed), "non-finite drive state");
        check(p.y > -0.20f && p.y < 1.25f, "chassis left test floor");
        check(std::abs(p.x) < 22 && std::abs(p.z) < 36, "chassis escaped yard");
        const auto norm = p.qx * p.qx + p.qy * p.qy + p.qz * p.qz + p.qw * p.qw;
        check(std::abs(norm - 1) < 0.001f, "orientation is not normalized");
    }
    return car.pose();
}

void exercise(unsigned hz) {
    wave::Drive car(hz);
    auto spawn = car.pose();
    auto still = run(car, {}, 2 * hz);
    check(std::abs(still.speed) < 0.01f && std::abs(still.y) < 0.05f,
          "chassis did not settle on wheels");
    check(std::abs(still.z - spawn.z) < 0.03f, "car drifted at rest");
    for (const auto& wheel : still.wheels)
        check(std::abs(still.y + wheel.y - 0.284f) < 0.01f, "tyre above or below floor");

    const wave::Input gas{.throttle = 1};
    auto moving = run(car, gas, 3 * hz);
    check(moving.z < still.z - 4 && moving.speed > 3, "drive did not accelerate forward");
    check(std::abs(moving.x) < 0.1f, "uncommanded lateral motion");

    auto stopped = run(car, {.brake = 1}, 3 * hz);
    check(std::abs(stopped.speed) < 0.1f && stopped.z < moving.z, "service brake failed");
    auto reverse = run(car, {.throttle = 0.8f, .reverse = true}, 3 * hz);
    check(reverse.z > stopped.z + 2 && reverse.speed < -1, "reverse failed");

    car.step({.reset = true});
    auto reset = car.pose();
    check(std::abs(reset.z - spawn.z) < 0.01f && std::abs(reset.speed) < 0.01f, "reset failed");
    auto right = run(car, {.throttle = 0.7f, .steering = 0.6f}, 3 * hz);
    check(right.x > 1 && right.qy < -0.1f, "positive steering did not turn right");

    car.step({.reset = true});
    check(right.wheels[0].steering < -0.1f && right.wheels[1].steering < -0.1f &&
          right.wheels[2].steering == 0 && right.wheels[3].steering == 0, "wrong steering axle");
    auto impact = run(car, gas, 12 * hz);
    check(impact.z < -31 && impact.z > -35 && std::abs(impact.speed) < 0.5f,
          "chassis did not stop against end wall");
}

void keyboard_direction_change() {
    wave::Drive car;
    bool reverse = false;
    auto hold = [&](wave::Pedals pedals, int ticks) {
        wave::Input input;
        for (int i = 0; i < ticks; ++i) {
            input = wave::resolve_pedals(pedals, car.pose().speed, reverse);
            car.step(input);
            reverse = input.reverse;
        }
        return input;
    };

    hold({.forward = true}, 300);
    check(car.pose().speed > 3, "W did not accelerate");
    auto braking = hold({.backward = true}, 1);
    check(braking.brake == 1 && braking.throttle == 0 && !reverse, "S reversed at speed");
    auto stopping = car.pose();
    check(stopping.brakeLights && !stopping.reverseLights, "service brake switch failed");
    hold({.backward = true}, 480);
    check(reverse && car.pose().speed < -2, "holding S did not reverse");
    auto backing = car.pose();
    check(!backing.brakeLights && backing.reverseLights, "reverse and brake circuits crossed");
    auto frame = wave::interpolate(stopping, backing, 0.25f);
    check(frame.reverseLights && !frame.brakeLights, "presentation delayed a lamp switch");
    braking = hold({.forward = true}, 1);
    check(braking.brake == 1 && braking.throttle == 0 && reverse, "W skipped braking in reverse");
    check(car.pose().brakeLights && car.pose().reverseLights, "braking in reverse lost a lamp circuit");
    hold({.forward = true}, 480);
    check(!reverse && car.pose().speed > 2, "holding W did not drive forward");
    auto parked = hold({.handbrake = true}, 1);
    check(parked.handbrake == 1 && parked.brake == 0, "space shares the service brake");
    check(!car.pose().brakeLights && !car.pose().reverseLights, "handbrake lit road lamps");
    car.step({.reverse = true});
    check(car.pose().reverseLights, "selected reverse requires throttle to illuminate");
    car.step({.reset = true});
    check(!car.pose().brakeLights && !car.pose().reverseLights, "reset retained a lamp circuit");
}

void corner_with_handbrake() {
    wave::Drive car;
    auto turn = [&](float handbrake) {
        car.step({.reset = true});
        run(car, {.throttle = 1}, 540);
        run(car, {.throttle = 1, .steering = 0.8f}, 35);
        auto before = run(car, {.throttle = 0.35f, .steering = 0.8f, .handbrake = handbrake}, 60);
        auto next = run(car, {.throttle = 0.35f, .steering = 0.8f, .handbrake = handbrake}, 1);
        check(next.speed > 4, "skid trial stalled");
        for (unsigned i = 0; i < 4; ++i) {
            bool locked = before.wheels[i].rotation == next.wheels[i].rotation;
            check(locked == (handbrake > 0 && i >= 2), "unexpected locked axle in turn");
        }
        // Angle between longitudinal axes at spawn and during the corner.
        return std::abs(std::atan2(2.f * (next.qw * next.qy + next.qx * next.qz),
                                   1.f - 2.f * (next.qy * next.qy + next.qx * next.qx)));
    };
    float rolling = turn(0), locked_rear = turn(1);
    check(locked_rear > rolling + 0.17f, "locking rear wheels did not produce oversteer");
    constexpr float degrees = 180.f / std::numbers::pi_v<float>;
    std::cout << "Orientação na curva em graus, livre: " << rolling * degrees
              << ", freio de mão: " << locked_rear * degrees << '\n';
}

void repeatability_and_validation() {
    wave::Drive a, b;
    for (int tick = 0; tick < 600; ++tick) {
        wave::Input input{.throttle = 0.8f, .steering = tick > 200 ? 0.4f : 0.0f, .reset = tick == 350};
        a.step(input);
        b.step(input);
        auto first = a.pose();
        auto second = b.pose();
        check(first.x == second.x && first.y == second.y && first.z == second.z &&
              first.qx == second.qx && first.qy == second.qy && first.qz == second.qz &&
              first.qw == second.qw && first.speed == second.speed, "same-build pose mismatch");
        for (unsigned i = 0; i < first.wheels.size(); ++i) {
            const auto& wheel_a = first.wheels[i];
            const auto& wheel_b = second.wheels[i];
            check(wheel_a.y == wheel_b.y && wheel_a.steering == wheel_b.steering &&
                  wheel_a.rotation == wheel_b.rotation, "same-build wheel pose mismatch");
        }
    }
    try {
        a.step({.steering = std::numeric_limits<float>::quiet_NaN()});
    } catch (const std::invalid_argument&) {
        return;
    }
    throw std::runtime_error("non-finite steering accepted");
}
}  // namespace

int main() {
    try {
        exercise(120);
        exercise(60);
        keyboard_direction_change();
        corner_with_handbrake();
        repeatability_and_validation();
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return EXIT_FAILURE;
    }
}
