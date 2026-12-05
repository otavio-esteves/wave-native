#pragma once

#include "core/drive_types.hpp"

#include <cstdint>
#include <filesystem>
#include <string>
#include <vector>

namespace wave {

struct Keyframe {
    std::uint64_t tick;
    Input input;
};

struct Scenario {
    std::string id;
    unsigned hz;
    std::uint64_t duration;
    std::vector<Keyframe> frames;
};

Scenario load_scenario(const std::filesystem::path& file);

}
