#include "data/scenario.hpp"
#include "sim/drive.hpp"

#include <charconv>
#include <iostream>
#include <nlohmann/json.hpp>
#include <string_view>

int main(int argc, char** argv) {
    if (argc < 2 || argc > 3) {
        std::cerr << "Uso: wave_cli CENARIO.json [TICKS]\n";
        return 2;
    }
    try {
        const auto scenario = wave::load_scenario(argv[1]);
        auto ticks = scenario.duration;
        if (argc == 3) {
            const std::string_view arg(argv[2]);
            auto [end, error] = std::from_chars(arg.data(), arg.data() + arg.size(), ticks);
            if (error != std::errc{} || end != arg.end()) throw std::invalid_argument("ticks inválidos");
        }

        wave::Drive drive(scenario.hz);
        std::size_t index = 0;
        for (std::uint64_t tick = 0; tick < ticks; ++tick) {
            if (index + 1 < scenario.frames.size() && tick == scenario.frames[index+1].tick) ++index;
            auto input = scenario.frames[index].input;
            if (tick != scenario.frames[index].tick) input.reset = false;
            drive.step(input);
        }
        const auto pose = drive.pose();
        nlohmann::json result{
            {"schema_version", 1}, {"scenario_id", scenario.id}, {"vehicle_id", "vehicle.gol1000"},
            {"physics_hz", scenario.hz}, {"state_tick", ticks}, {"position_m", {pose.x, pose.y, pose.z}},
            {"orientation_xyzw", {pose.qx, pose.qy, pose.qz, pose.qw}}, {"speed_mps", pose.speed}};
        std::cout << result.dump() << '\n';
        return 0;
    } catch (const std::invalid_argument& e) {
        std::cerr << e.what() << '\n';
        return 2;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
