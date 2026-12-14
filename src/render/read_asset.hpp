#pragma once

#include <cstdint>
#include <filesystem>
#include <fstream>
#include <stdexcept>
#include <vector>

namespace wave {
inline std::vector<uint8_t> readAsset(const std::filesystem::path& path,
                                      std::streamoff maxBytes = 256 * 1024 * 1024) {
    std::ifstream stream(path, std::ios::binary | std::ios::ate);
    auto length = stream.tellg();
    if (length <= 0 || length > maxBytes) {
        throw std::runtime_error("Recurso ausente, vazio ou grande demais: " + path.string());
    }
    std::vector<uint8_t> bytes(static_cast<size_t>(length));
    stream.seekg(0);
    if (!stream.read(reinterpret_cast<char*>(bytes.data()), length)) {
        throw std::runtime_error("Erro de leitura: " + path.string());
    }
    return bytes;
}
}
