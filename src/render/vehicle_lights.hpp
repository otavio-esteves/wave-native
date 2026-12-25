#pragma once

namespace filament {
class Engine;
class MaterialInstance;
namespace gltfio { class FilamentAsset; }
}

namespace wave {

class VehicleLights {
public:
    VehicleLights(filament::Engine& engine, filament::gltfio::FilamentAsset& car);
    void setHeadlights(bool enabled);
    bool headlightsOn() const { return headlights_; }
    void update(bool braking, bool reversing);

private:
    // The car asset owns the materials for the lifetime of this adapter.
    filament::MaterialInstance* brake_;
    filament::MaterialInstance* reverse_;
    filament::MaterialInstance* headlamps_;
    filament::MaterialInstance* frontPosition_;
    filament::MaterialInstance* dials_;
    void updateTailLights();
    bool headlights_{}, braking_{}, reversing_{};
};

}
