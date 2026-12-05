#include "sim/drive.hpp"

#include <Jolt/Jolt.h>
#include <Jolt/RegisterTypes.h>
#include <Jolt/Core/Factory.h>
#include <Jolt/Core/JobSystemSingleThreaded.h>
#include <Jolt/Core/TempAllocator.h>
#include <Jolt/Physics/PhysicsSystem.h>
#include <Jolt/Physics/Body/BodyCreationSettings.h>
#include <Jolt/Physics/Collision/Shape/BoxShape.h>
#include <Jolt/Physics/Collision/Shape/OffsetCenterOfMassShape.h>
#include <Jolt/Physics/Vehicle/VehicleCollisionTester.h>
#include <Jolt/Physics/Vehicle/VehicleConstraint.h>
#include <Jolt/Physics/Vehicle/WheeledVehicleController.h>

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace wave {
namespace {
using namespace JPH;

constexpr float body_origin_height = 0.537f;
constexpr float wheel_radius = 0.284f;
constexpr float suspension_max_length = 0.32f;
constexpr ObjectLayer road_layer = 0;
constexpr ObjectLayer car_layer = 1;

struct JoltRegistry {
    JoltRegistry() {
        RegisterDefaultAllocator();
        Factory::sInstance = new Factory;
        RegisterTypes();
    }

    ~JoltRegistry() {
        UnregisterTypes();
        delete Factory::sInstance;
        Factory::sInstance = nullptr;
    }
};

struct YardLayers final : BroadPhaseLayerInterface, ObjectVsBroadPhaseLayerFilter,
                          ObjectLayerPairFilter {
    uint GetNumBroadPhaseLayers() const override { return 2; }
    BroadPhaseLayer GetBroadPhaseLayer(ObjectLayer layer) const override {
        return BroadPhaseLayer(static_cast<BroadPhaseLayer::Type>(layer));
    }
    bool ShouldCollide(ObjectLayer a, BroadPhaseLayer b) const override {
        return GetBroadPhaseLayer(a) != b;
    }
    bool ShouldCollide(ObjectLayer a, ObjectLayer b) const override { return a != b; }
#if defined(JPH_PROFILE_ENABLED) || defined(JPH_EXTERNAL_PROFILE)
    const char* GetBroadPhaseLayerName(BroadPhaseLayer layer) const override {
        return layer == GetBroadPhaseLayer(road_layer) ? "road" : "car";
    }
#endif
};

void add_yard_box(PhysicsSystem& physics, Vec3 half_size, RVec3 centre) {
    BodyCreationSettings box(new BoxShape(half_size), centre, Quat::sIdentity(),
                             EMotionType::Static, road_layer);
    box.mFriction = 0.95f;
    if (physics.GetBodyInterface().CreateAndAddBody(box, EActivation::DontActivate).IsInvalid())
        throw std::runtime_error("Unable to create yard collider");
}

// Provisional front-wheel-drive tuning; dimensions follow the Wave hatch scene.
// Brake torque (N m), spring frequency (Hz), lengths (m), angles (rad).
VehicleConstraintSettings hatch_settings() {
    VehicleConstraintSettings settings;
    settings.mForward = -Vec3::sAxisZ();
    settings.mUp = Vec3::sAxisY();
    for (float z : {-1.179f, 1.179f}) {
        const float half_track = z < 0 ? 0.675f : 0.685f;
        for (float x : {-half_track, half_track}) {
            auto* wheel = new WheelSettingsWV;
            settings.mWheels.push_back(wheel);
            wheel->mPosition = Vec3(x, 0, z);
            wheel->mWheelForward = settings.mForward;
            wheel->mRadius = wheel_radius;
            wheel->mWidth = 0.1754f;
            wheel->mSuspensionMinLength = 0.13f;
            wheel->mSuspensionMaxLength = suspension_max_length;
            wheel->mSuspensionSpring.mFrequency = 1.9f;
            wheel->mSuspensionSpring.mDamping = 0.75f;
            wheel->mMaxSteerAngle = z < 0 ? 0.52f : 0.0f;
            wheel->mMaxBrakeTorque = z < 0 ? 950.0f : 650.0f;
            wheel->mMaxHandBrakeTorque = z < 0 ? 0.0f : 2200.0f;
        }
    }
    auto* drivetrain = new WheeledVehicleControllerSettings;
    settings.mController = drivetrain;
    drivetrain->mEngine.mMaxTorque = 115.0f;
    drivetrain->mDifferentials.resize(1);
    drivetrain->mDifferentials[0].mLeftWheel = 0;
    drivetrain->mDifferentials[0].mRightWheel = 1;
    for (unsigned left : {0u, 2u}) {
        VehicleAntiRollBar bar;
        bar.mLeftWheel = left;
        bar.mRightWheel = left + 1;
        settings.mAntiRollBars.push_back(bar);
    }
    return settings;
}
}  // namespace

struct Drive::World {
    YardLayers layers;
    JPH::TempAllocatorImpl scratch{4 * 1024 * 1024};
    JPH::JobSystemSingleThreaded jobs{JPH::cMaxPhysicsJobs};
    JPH::PhysicsSystem physics;  // Owns all bodies and outlives the constraint.
    JPH::Ref<JPH::VehicleConstraint> vehicle;
    float steering{};
    bool brake_lights{};
    bool reverse_lights{};

    World() {
        using namespace JPH;
        physics.Init(16, 1, 64, 64, layers, layers, layers);
        add_yard_box(physics, Vec3(23, 0.5f, 37), RVec3(0, -0.5f, 0));
        for (int side : {-1, 1}) {
            add_yard_box(physics, Vec3(0.25f, 0.5f, 36.5f), RVec3(side * 22.25f, 0.5f, 0));
            add_yard_box(physics, Vec3(22, 0.5f, 0.25f), RVec3(0, 0.5f, side * 36.25f));
        }

        RefConst<Shape> chassis = OffsetCenterOfMassShapeSettings(
            Vec3(0, -0.13f, 0), new BoxShape(Vec3(0.80f, 0.35f, 1.825f))).Create().Get();
        // At state_tick zero the suspension is fully extended, with all tyres on the floor.
        const RVec3 spawn(0, wheel_radius + suspension_max_length, 17);
        BodyCreationSettings body_settings(chassis, spawn, Quat::sIdentity(),
                                           EMotionType::Dynamic, car_layer);
        body_settings.mOverrideMassProperties = EOverrideMassProperties::CalculateInertia;
        body_settings.mMassPropertiesOverride.mMass = 900.0f;
        auto& bodies = physics.GetBodyInterface();
        Body* body = bodies.CreateBody(body_settings);
        if (!body)
            throw std::runtime_error("Unable to create Gol chassis");
        bodies.AddBody(body->GetID(), EActivation::Activate);
        vehicle = new VehicleConstraint(*body, hatch_settings());
        vehicle->SetVehicleCollisionTester(new VehicleCollisionTesterRay(car_layer));
        auto* controller = static_cast<WheeledVehicleController*>(vehicle->GetController());
        controller->SetTireMaxImpulseCallback(
            [this](unsigned i, float& longitudinal, float& lateral, float load,
                   float mu_long, float mu_lat, float slip, float slip_angle, float) {
                longitudinal = load * mu_long;
                lateral = load * mu_lat;
                const auto* wheel = static_cast<const WheelWV*>(vehicle->GetWheels()[i]);
                if (wheel->mBrakeImpulse > 0 && slip >= 0.9f) {
                    // A sliding, locked tyre has one friction budget along the skid direction.
                    longitudinal *= std::max(0.f, std::cos(slip_angle));
                    lateral *= std::sin(slip_angle);
                }
            });
        physics.AddConstraint(vehicle);
        physics.AddStepListener(vehicle);
    }

    ~World() {
        physics.RemoveStepListener(vehicle);
        physics.RemoveConstraint(vehicle);
    }
};

Drive::Drive(unsigned tick_rate) {
    if (tick_rate < 30 || tick_rate > 480)
        throw std::invalid_argument("tick_rate outside [30,480] Hz");
    timestep_ = 1.0f / static_cast<float>(tick_rate);
    static JoltRegistry registry;
    world_ = std::make_unique<World>();
}

Drive::~Drive() = default;

void Drive::step(Input input) {
    using namespace JPH;
    if (!(input.throttle >= 0 && input.throttle <= 1 && input.brake >= 0 && input.brake <= 1 &&
          input.steering >= -1 && input.steering <= 1 &&
          input.handbrake >= 0 && input.handbrake <= 1))
        throw std::invalid_argument("throttle/brake/handbrake must be in [0,1], steering in [-1,1]");
    if (input.reset)
        world_ = std::make_unique<World>();  // Clears solver caches, engine, wheels and all velocities.

    auto& world = *world_;
    float steering_step = 2.6f * timestep_;
    world.steering += std::clamp(input.steering - world.steering, -steering_step, steering_step);
    auto* controller = static_cast<WheeledVehicleController*>(world.vehicle->GetController());
    controller->SetDriverInput(input.reverse ? -input.throttle : input.throttle,
                               world.steering, input.brake, input.handbrake);
    if (input.throttle || input.brake || input.handbrake || world.steering)
        world.physics.GetBodyInterface().ActivateBody(world.vehicle->GetVehicleBody()->GetID());
    auto error = world.physics.Update(timestep_, 1, &world.scratch, &world.jobs);
    if (error != EPhysicsUpdateError::None)
        throw std::runtime_error("Jolt exceeded collision capacity");
    world.brake_lights = input.brake > 0.f;
    world.reverse_lights = input.reverse;
}

Pose Drive::pose() const {
    using namespace JPH;
    const Body* body = world_->vehicle->GetVehicleBody();
    const Quat rotation = body->GetRotation();
    const Vec3 origin = body->GetPosition() + rotation * Vec3(0, -body_origin_height, 0);
    float speed = body->GetLinearVelocity().Dot(rotation * -Vec3::sAxisZ());
    Pose pose{origin.GetX(), origin.GetY(), origin.GetZ(), rotation.GetX(), rotation.GetY(),
            rotation.GetZ(), rotation.GetW(), speed};
    pose.brakeLights = world_->brake_lights;
    pose.reverseLights = world_->reverse_lights;
    for (unsigned i = 0; i < pose.wheels.size(); ++i) {
        const auto* wheel = world_->vehicle->GetWheels()[i];
        pose.wheels[i] = {body_origin_height - wheel->GetSuspensionLength(),
                          wheel->GetSteerAngle(), -wheel->GetRotationAngle()};
    }
    return pose;
}
}  // namespace wave
