#pragma once

#include "game/chase_camera.hpp"

namespace wave {

// The SDL adapter retains the native window until this renderer is destroyed.
// assetDirectory contains cooked GLBs and the daylight environment.
class Yard {
public:
    Yard(void* nativeWindow, const char* assetDirectory);
    ~Yard();
    Yard(const Yard&) = delete;
    Yard& operator=(const Yard&) = delete;
    void draw(const Pose& pose, int pixelWidth, int pixelHeight, const CameraView& camera = {});
    void setHeadlights(bool enabled);
    void setHighQuality(bool enabled);
    bool highQuality() const;

private:
    struct Scene;
    Scene* scene_;
};

}  // namespace wave
