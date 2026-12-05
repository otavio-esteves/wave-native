#include "render/inspection_reflections.hpp"
#include "render/read_asset.hpp"

#include <filament/Engine.h>
#include <filament/Texture.h>
#include <image/Ktx1Bundle.h>
#include <math/half.h>
#include <math/vec4.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <vector>
#include <stdexcept>

namespace wave {
using namespace filament;
namespace {
constexpr int faceSize = 128, mipCount = 4;
constexpr std::array xStations{-18, 0, 18};
constexpr std::array zStations{-12, 8, 17, 26, 44};
using Probe = std::array<std::vector<math::float4>, mipCount>;

Probe loadProbe(const std::filesystem::path& path) {
    const auto bytes = readAsset(path);
    constexpr std::array<uint8_t, 12> ktx1Magic{0xab, 'K', 'T', 'X', ' ', '1', '1', 0xbb, 13, 10, 26, 10};
    if (bytes.size() < 64 || !std::equal(ktx1Magic.begin(), ktx1Magic.end(), bytes.begin()))
        throw std::runtime_error("Cabeçalho KTX inválido: " + path.string());
    image::Ktx1Bundle bundle(bytes.data(), static_cast<uint32_t>(bytes.size()));
    const auto& info = bundle.getInfo();
    if (!bundle.isCubemap() || info.pixelWidth != faceSize || info.pixelHeight != faceSize ||
        info.glInternalFormat != image::Ktx1Bundle::R11F_G11F_B10F || bundle.getNumMipLevels() != mipCount)
        throw std::runtime_error("Sonda de reflexão incompatível: " + path.string());
    Probe probe;
    for (uint32_t level = 0; level < mipCount; ++level) {
        const auto side = faceSize >> level;
        auto& texels = probe[level];
        texels.reserve(6 * side * side);
        for (uint32_t face = 0; face < 6; ++face) {
            uint8_t* data = nullptr;
            uint32_t size = 0;
            if (!bundle.getBlob({level, 0, face}, &data, &size) || size != 4 * side * side)
                throw std::runtime_error("Face da sonda incompleta: " + path.string());
            for (uint32_t offset = 0; offset < size; offset += 4) {
                uint32_t packed;
                std::memcpy(&packed, data + offset, sizeof(packed));
                // UF11 and UF10 share the exponent of binary16, with no sign bit.
                texels.push_back({float(math::makeHalf((packed & 2047) << 4)),
                                  float(math::makeHalf(((packed >> 11) & 2047) << 4)),
                                  float(math::makeHalf((packed >> 22) << 5)), 1.f});
            }
        }
    }
    return probe;
}
}

struct InspectionReflections::State {
    Engine& engine;
    Probe open;
    std::array<std::array<Probe, 3>, 3> bay;
    Texture* texture{};
    float lastX = -1000, lastZ = -1000;

    State(Engine& e, const std::filesystem::path& dir) : engine(e), open(loadProbe(dir / "open.ktx")) {
        for (size_t j = 0; j < bay.size(); ++j)
            for (size_t i = 0; i < xStations.size(); ++i)
                bay[j][i] = loadProbe(dir / ("x" + std::to_string(xStations[i]) +
                                            "_z" + std::to_string(zStations[j + 1]) + ".ktx"));
        texture = Texture::Builder().width(faceSize).height(faceSize).levels(mipCount)
                .sampler(Texture::Sampler::SAMPLER_CUBEMAP).format(Texture::InternalFormat::RGBA32F)
                .build(engine);
    }

    ~State() { engine.destroy(texture); }

    const Probe& at(int row, int col) const {
        return row == 0 || row == 4 ? open : bay[row - 1][col];
    }
};

InspectionReflections::InspectionReflections(Engine& engine, const std::filesystem::path& dir)
    : state_(std::make_unique<State>(engine, dir)) {}
InspectionReflections::~InspectionReflections() = default;
Texture* InspectionReflections::texture() const { return state_->texture; }

bool InspectionReflections::update(float x, float z) {
    if (z <= zStations.front() || z >= zStations.back()) return false;
    auto& s = *state_;
    x = std::clamp(x, float(xStations.front()), float(xStations.back()));
    // A static orbit costs no uploads. Bound the spatial error while driving to 12 cm.
    const float dx = x - s.lastX, dz = z - s.lastZ;
    if (dx * dx + dz * dz < .12f * .12f) return true;
    const int col = x < 0 ? 0 : 1;
    const int row = int(std::upper_bound(zStations.begin(), zStations.end(), z) - zStations.begin()) - 1;
    const float u = (x - xStations[col]) / (xStations[col + 1] - xStations[col]);
    const float v = (z - zStations[row]) / (zStations[row + 1] - zStations[row]);
    const auto& a = s.at(row, col);
    const auto& b = s.at(row, col + 1);
    const auto& c = s.at(row + 1, col);
    const auto& d = s.at(row + 1, col + 1);
    const float wa = (1 - u) * (1 - v), wb = u * (1 - v);
    const float wc = (1 - u) * v, wd = u * v;
    for (size_t level = 0; level < mipCount; ++level) {
        const int side = faceSize >> level;
        const size_t count = 6 * side * side;
        auto* pixels = new math::float4[count];
        for (size_t n = 0; n < count; ++n)
            pixels[n] = a[level][n] * wa + b[level][n] * wb + c[level][n] * wc + d[level][n] * wd;
        // Filament owns the upload until the driver has consumed all six faces.
        s.texture->setImage(s.engine, level, 0, 0, 0, side, side, 6,
                Texture::PixelBufferDescriptor(pixels, count * sizeof(*pixels), Texture::Format::RGBA,
                    Texture::Type::FLOAT, [](void* ptr, size_t, void*) { delete[] static_cast<math::float4*>(ptr); }));
    }
    s.lastX = x;
    s.lastZ = z;
    return true;
}
}
