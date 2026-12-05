#pragma once

namespace wave {

struct Pose;

// Orbit offsets in radians are presentation state, independent of vehicle input.
struct CameraView {
    bool cockpit{true};
    float yaw{};
    float pitch{};
    float zoom{1.f};
};

// The SDL adapter retains the native window until this renderer is destroyed.
// assetDirectory contains cooked GLBs and the daylight environment.
class Yard {
public:
    Yard(void* nativeWindow, const char* assetDirectory);
    ~Yard();
    Yard(const Yard&) = delete;
    Yard& operator=(const Yard&) = delete;
    void draw(const Pose& pose, int pixelWidth, int pixelHeight, const CameraView& camera = {});

private:
    struct Scene;
    Scene* scene_;
};

}  // namespace wave
