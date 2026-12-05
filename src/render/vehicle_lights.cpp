#include "render/vehicle_lights.hpp"

#include <filament/Engine.h>
#include <filament/Material.h>
#include <filament/MaterialInstance.h>
#include <filament/RenderableManager.h>
#include <gltfio/FilamentAsset.h>
#include <stdexcept>
#include <string>

namespace wave {

VehicleLights::VehicleLights(filament::Engine& engine, filament::gltfio::FilamentAsset& car) {
    auto& renderables = engine.getRenderableManager();
    const auto part = [&](const char* name) {
        auto entity = car.getFirstEntityByName(name);
        auto instance = renderables.getInstance(entity);
        if (!instance) throw std::runtime_error(std::string("Ótica ausente em gol.glb: ") + name);
        return instance;
    };
    const auto bulb = [&](const char* name) {
        auto instance = part(name);
        auto* material = renderables.getMaterialInstanceAt(instance, 0);
        if (!material || !material->getMaterial()->hasParameter("emissiveStrength") ||
            !material->getMaterial()->hasParameter("emissiveFactor"))
            throw std::runtime_error(std::string("Material sem emissão em ") + name);
        // gltfio folds the asset's initial strength (zero) into its RGB factor.
        // The texture carries the filament colour, and the switch controls strength.
        material->setParameter("emissiveFactor", filament::math::float3{1.f});
        material->setParameter("emissiveStrength", 0.f);
        return material;
    };
    brake_ = bulb("BrakeLamps");
    reverse_ = bulb("ReverseLamps");
    // The transparent covers admit daylight to the recessed reflectors.
    renderables.setCastShadows(part("HeadlampLensCovers"), false);
    renderables.setCastShadows(part("RearLensCovers"), false);
}

void VehicleLights::update(bool braking, bool reversing) {
    if (braking != braking_) {
        brake_->setParameter("emissiveStrength", braking ? 2.3f : 0.f);
        braking_ = braking;
    }
    if (reversing != reversing_) {
        reverse_->setParameter("emissiveStrength", reversing ? 1.6f : 0.f);
        reversing_ = reversing;
    }
}

}
