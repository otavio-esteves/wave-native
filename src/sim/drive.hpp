#pragma once

#include "core/drive_types.hpp"

#include <memory>

namespace wave {

class Drive {
public:
    explicit Drive(unsigned tick_rate = 120);
    ~Drive();
    void step(Input input);
    [[nodiscard]] Pose pose() const;

private:
    struct World;
    std::unique_ptr<World> world_;
    float timestep_;
};

}  // namespace wave
