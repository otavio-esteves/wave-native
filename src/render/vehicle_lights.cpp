#include "render/vehicle_lights.hpp"

#include <filament/Engine.h>
#include <filament/Material.h>
#include <filament/MaterialInstance.h>
#include <filament/RenderableManager.h>
#include <gltfio/FilamentAsset.h>
#include <stdexcept>
#include <string>
#include <string_view>

namespace wave {

VehicleLights::VehicleLights(filament::Engine& engine, filament::gltfio::FilamentAsset& car) {
    auto& renderables = engine.getRenderableManager();
    const auto part = [&](const char* name) {
        auto entity = car.getFirstEntityByName(name);
        auto instance = renderables.getInstance(entity);
        if (!instance) throw std::runtime_error(std::string("Ótica ausente em gol.glb: ") + name);
        return instance;
    };
    const auto bulb = [&](const char* name, std::string_view surface) {
        auto instance = part(name);
        filament::MaterialInstance* material = nullptr;
        for (size_t i = 0; i < renderables.getPrimitiveCount(instance); ++i) {
            auto* candidate = renderables.getMaterialInstanceAt(instance, i);
            if (candidate && candidate->getName() && candidate->getName() == surface) {
                material = candidate;
                break;
            }
        }
        if (!material || !material->getMaterial()->hasParameter("emissiveStrength") ||
            !material->getMaterial()->hasParameter("emissiveFactor"))
            throw std::runtime_error(std::string("Material sem emissão em ") + name);
        // gltfio folds the asset's initial strength (zero) into its RGB factor.
        // The texture carries the filament colour, and the switch controls strength.
        material->setParameter("emissiveFactor", filament::math::float3{1.f});
        material->setParameter("emissiveStrength", 0.f);
        return material;
    };
    brake_ = bulb("BrakeLamps", "BrakeLamps reflector");
    reverse_ = bulb("ReverseLamps", "ReverseLamps reflector");
    headlamps_ = bulb("HeadlampLensCovers", "Hatch1000_optic_cover");
    frontPosition_ = bulb("HeadlampLensCovers", "Front indicator amber lens");
    dials_ = bulb("DialFace", "InstrumentSilkScreen");
    dials_->setParameter("emissiveFactor", filament::math::float3{1.f, .57f, .24f});
    // The transparent covers admit daylight to the recessed reflectors.
    renderables.setCastShadows(part("HeadlampLensCovers"), false);
    renderables.setCastShadows(part("RearLensCovers"), false);
}

void VehicleLights::setHeadlights(bool enabled) {
    if (enabled == headlights_) return;
    headlights_ = enabled;
    headlamps_->setParameter("emissiveStrength", enabled ? 18.f : 0.f);
    frontPosition_->setParameter("emissiveStrength", enabled ? 6.f : 0.f);
    dials_->setParameter("emissiveStrength", enabled ? .48f : 0.f);
    updateTailLights();
}

void VehicleLights::updateTailLights() {
    // The rear position and stop filaments share the same red chamber.
    brake_->setParameter("emissiveStrength", braking_ ? 2.3f : (headlights_ ? .52f : 0.f));
}

void VehicleLights::update(bool braking, bool reversing) {
    if (braking != braking_) {
        braking_ = braking;
        updateTailLights();
    }
    if (reversing != reversing_) {
        reverse_->setParameter("emissiveStrength", reversing ? 1.6f : 0.f);
        reversing_ = reversing;
    }
}

}
