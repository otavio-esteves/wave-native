#include "data/scenario.hpp"

#include <fstream>
#include <nlohmann/json.hpp>
#include <stdexcept>
#include <unordered_set>
#include <vector>

namespace wave {
namespace {
using Json = nlohmann::json;

Json parse_document(std::istream& stream) {
    std::vector<std::unordered_set<std::string>> object_keys;
    auto check_key = [&](int, Json::parse_event_t event, Json& value) {
        if (event == Json::parse_event_t::object_start) {
            object_keys.emplace_back();
        } else if (event == Json::parse_event_t::object_end) {
            object_keys.pop_back();
        } else if (event == Json::parse_event_t::key) {
            const auto& key = value.get_ref<const std::string&>();
            if (!object_keys.back().insert(key).second) {
                throw std::invalid_argument("chave JSON duplicada " + value.dump() +
                                            " no byte " + std::to_string(stream.tellg()));
            }
        }
        return true;
    };
    return Json::parse(stream, check_key);
}

// This first session can only resolve the Gol, the yard and their starting pose.
void require(bool condition, const std::string& field) {
    if (!condition) throw std::invalid_argument(field + ": valor inválido para o pátio do Gol");
}

void fields(const Json& value, std::initializer_list<const char*> keys, const std::string& path) {
    require(value.is_object(), path);
    for (auto key : keys) require(value.contains(key), path + "/" + key);
    require(value.size() == keys.size(), path + " (campos desconhecidos)");
}

std::uint64_t integer(const Json& value, const std::string& path, std::uint64_t low, std::uint64_t high) {
    require(value.is_number_unsigned(), path);
    auto n = value.get<std::uint64_t>();
    require(n >= low && n <= high, path);
    return n;
}

float axis(const Json& actions, const char* key, float low, const std::string& path) {
    const auto& v = actions.at(key);
    require(v.is_number() && v >= low && v <= 1, path + "/" + key);
    return v.get<float>();
}
}

Scenario load_scenario(const std::filesystem::path& file) {
    std::ifstream stream(file, std::ios::binary);
    if (!stream) throw std::invalid_argument(file.string() + ": falha ao abrir cenário");
    try {
        auto data = parse_document(stream);
        fields(data, {"$schema","schema_version","example_only","id","map_id","vehicle_id",
                      "spawn_id","physics_hz","duration_ticks","rng_seed","simulation_profile_id",
                      "input_keyframes","assertion_profile_id"}, "");
        require(data["$schema"].is_string(), "/$schema");
        integer(data["schema_version"], "/schema_version", 1, 1);
        require(data["example_only"] == false, "/example_only");
        require(data["vehicle_id"] == "vehicle.gol1000", "/vehicle_id");
        require(data["map_id"] == "map.yard", "/map_id");
        require(data["spawn_id"] == "spawn.start", "/spawn_id");
        require(data["simulation_profile_id"] == "simulation.yard.v1", "/simulation_profile_id");
        require(data["assertion_profile_id"] == "assertions.none", "/assertion_profile_id");
        integer(data["rng_seed"], "/rng_seed", 0, 9007199254740991ULL);
        require(data["id"].is_string(), "/id");
        std::string id = data["id"];
        require(!id.empty() && id.front() >= 'a' && id.front() <= 'z'
                && id.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789._-") == id.npos, "/id");
        Scenario scenario{id, static_cast<unsigned>(integer(data["physics_hz"], "/physics_hz", 30, 480)),
                          integer(data["duration_ticks"], "/duration_ticks", 1, 9007199254740991ULL), {}};
        auto& frames = data["input_keyframes"];
        require(frames.is_array() && !frames.empty(), "/input_keyframes");
        bool reverse = false;
        for (std::size_t i = 0; i < frames.size(); ++i) {
            auto path = "/input_keyframes/" + std::to_string(i);
            const auto& frame = frames[i];
            fields(frame, {"tick", "actions"}, path);
            auto tick = integer(frame["tick"], path + "/tick", 0, scenario.duration - 1);
            require(i == 0 ? tick == 0 : tick > scenario.frames.back().tick, path + "/tick");
            const auto& actions = frame["actions"];
            path += "/actions";
            fields(actions, {"throttle","brake","steering","handbrake","gear_request","reset_vehicle"}, path);
            const auto& gear = actions["gear_request"];
            require(gear == "drive" || gear == "reverse" || gear == "hold", path + "/gear_request");
            if (gear != "hold") reverse = gear == "reverse";
            require(actions["reset_vehicle"].is_boolean(), path + "/reset_vehicle");
            scenario.frames.push_back({tick, {axis(actions, "throttle", 0, path),
                axis(actions, "brake", 0, path), axis(actions, "steering", -1, path),
                reverse, actions["reset_vehicle"].get<bool>(), axis(actions, "handbrake", 0, path)}});
        }
        return scenario;
    } catch (const std::exception& e) {
        throw std::invalid_argument(file.string() + ": " + e.what());
    }
}
}
