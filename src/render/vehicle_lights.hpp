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
    void update(bool braking, bool reversing);

private:
    // The car asset owns both materials for the lifetime of this adapter.
    filament::MaterialInstance* brake_;
    filament::MaterialInstance* reverse_;
    bool braking_{}, reversing_{};
};

}
