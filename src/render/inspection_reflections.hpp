#pragma once

#include <filesystem>
#include <memory>

namespace filament { class Engine; class Texture; }

namespace wave {

// Prefiltered specular light around the single player vehicle in the inspection bay.
class InspectionReflections {
public:
    InspectionReflections(filament::Engine&, const std::filesystem::path& directory);
    ~InspectionReflections();
    filament::Texture* texture() const;
    bool update(float x, float z);
private:
    struct State;
    std::unique_ptr<State> state_;
};

}
