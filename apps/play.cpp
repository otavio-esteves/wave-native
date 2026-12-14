#include "game/controls.hpp"
#include "game/presentation.hpp"
#include "render/yard.hpp"
#include "sim/drive.hpp"

#include <SDL3/SDL.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <filesystem>
#include <iostream>
#include <memory>
#include <numbers>
#include <stdexcept>
#include <string_view>

namespace {
using Clock = std::chrono::steady_clock;

void* native_handle(SDL_Window* window) {
    const auto props = SDL_GetWindowProperties(window);
    const std::string_view driver = SDL_GetCurrentVideoDriver();
    if (driver == "x11") {
        auto xid = SDL_GetNumberProperty(props, SDL_PROP_WINDOW_X11_WINDOW_NUMBER, 0);
        return reinterpret_cast<void*>(static_cast<std::uintptr_t>(xid));
    }
    if (driver == "windows") return SDL_GetPointerProperty(props, SDL_PROP_WINDOW_WIN32_HWND_POINTER, nullptr);
    throw std::runtime_error("Driver de janela sem adapter: " + std::string(driver));
}

void run(bool fullscreen) {
    int window_width = 1280;
    SDL_Rect work_area{};
    if (SDL_GetDisplayUsableBounds(SDL_GetPrimaryDisplay(), &work_area)) {
        const int available_height = std::max(1, work_area.h - 64);
        window_width = std::max(1, std::min({1600, work_area.w, available_height * 16 / 9}));
    }
    std::unique_ptr<SDL_Window, decltype(&SDL_DestroyWindow)> window(
        SDL_CreateWindow("Wave | Gol 1000", window_width, std::max(1, window_width * 9 / 16),
                         SDL_WINDOW_RESIZABLE | SDL_WINDOW_HIGH_PIXEL_DENSITY | SDL_WINDOW_HIDDEN),
        SDL_DestroyWindow);
    if (!window) throw std::runtime_error(SDL_GetError());
    if (fullscreen && !SDL_SetWindowFullscreen(window.get(), true))
        std::cerr << "Tela cheia indisponível: " << SDL_GetError() << '\n';
    if (!SDL_ShowWindow(window.get())) throw std::runtime_error(SDL_GetError());
    auto handle = native_handle(window.get());
    const char* base = SDL_GetBasePath();
    if (!handle || !base) throw std::runtime_error("Janela ou diretório do jogo indisponível");
    const auto assets = (std::filesystem::path(base) / "assets").string();
    wave::Yard yard(handle, assets.c_str());
    constexpr unsigned hz = 120;
    constexpr double dt = 1.0 / hz;
    wave::Drive drive(hz);
    auto current = drive.pose();
    auto previous = current;
    auto clock = Clock::now();
    double accumulator = 0;
    bool reverse = false, reset = false;
    bool headlights = true;
    yard.setHeadlights(headlights);
    wave::CameraView camera;
    wave::ChaseCamera chase;
    const auto recenter = [&] {
        camera = {.cockpit = camera.cockpit};
        chase = {};
    };
    int title_speed = -1;
    bool title_reverse = false;
    bool title_high_quality = false;
    std::uint64_t delayed_frames = 0;

    for (;;) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_EVENT_QUIT || event.type == SDL_EVENT_WINDOW_CLOSE_REQUESTED) return;
            if (event.type == SDL_EVENT_WINDOW_FOCUS_LOST || event.type == SDL_EVENT_WINDOW_FOCUS_GAINED) {
                SDL_ResetKeyboard();
                reset = false;
                clock = Clock::now();
                accumulator = 0;
                previous = current;
                recenter();
            }
            if (event.type == SDL_EVENT_MOUSE_MOTION &&
                (event.motion.state & SDL_BUTTON_LMASK)) {
                constexpr float radians_per_pixel = 0.006f;
                const float yaw = camera.yaw - event.motion.xrel * radians_per_pixel;
                const float pitch_delta = event.motion.yrel * radians_per_pixel;
                if (camera.cockpit) {
                    camera.yaw = std::clamp(yaw, -2.83f, 2.83f);
                    camera.pitch = std::clamp(camera.pitch - pitch_delta, -1.13f, 0.87f);
                } else {
                    camera.yaw = std::remainder(yaw, 2.f * std::numbers::pi_v<float>);
                    camera.pitch = std::clamp(camera.pitch + pitch_delta, -.375f, .92f);
                }
            }
            if (event.type == SDL_EVENT_MOUSE_WHEEL) {
                const auto scroll = event.wheel.direction == SDL_MOUSEWHEEL_FLIPPED ? -event.wheel.y : event.wheel.y;
                camera.zoom = std::clamp(camera.zoom * std::exp(0.13f * scroll), 0.72f, 1.8f);
            }
            if (event.type != SDL_EVENT_KEY_DOWN || event.key.repeat) continue;
            if (event.key.scancode == SDL_SCANCODE_ESCAPE) return;
            if (event.key.scancode == SDL_SCANCODE_L) {
                headlights = !headlights;
                yard.setHeadlights(headlights);
            }
            if (event.key.scancode == SDL_SCANCODE_F8) yard.setHighQuality(!yard.highQuality());
            if (event.key.scancode == SDL_SCANCODE_F11) {
                const bool was_fullscreen = (SDL_GetWindowFlags(window.get()) & SDL_WINDOW_FULLSCREEN) != 0;
                if (!SDL_SetWindowFullscreen(window.get(), !was_fullscreen))
                    std::cerr << "Falha ao alternar tela cheia: " << SDL_GetError() << '\n';
            }
            if (event.key.scancode == SDL_SCANCODE_R) reset = true;
            if (event.key.scancode == SDL_SCANCODE_C) {
                camera.cockpit = !camera.cockpit;
                recenter();
            }
        }

        const auto now = Clock::now();
        const double elapsed = std::chrono::duration<double>(now - clock).count();
        clock = now;
        const auto flags = SDL_GetWindowFlags(window.get());
        const bool active = (flags & SDL_WINDOW_INPUT_FOCUS) && !(flags & SDL_WINDOW_MINIMIZED);
        if (active) {
            accumulator += elapsed;
            if (accumulator >= 9 * dt) {
                if ((++delayed_frames % 600) == 1) std::cerr << "Atraso na apresentação; recuperação limitada a 8 ticks.\n";
                accumulator = 8 * dt + std::fmod(accumulator, dt);
            }
            auto keys = SDL_GetKeyboardState(nullptr);
            while (accumulator >= dt) {
                bool left = keys[SDL_SCANCODE_A] || keys[SDL_SCANCODE_LEFT];
                bool right = keys[SDL_SCANCODE_D] || keys[SDL_SCANCODE_RIGHT];
                const wave::Pedals pedals{
                    keys[SDL_SCANCODE_W] || keys[SDL_SCANCODE_UP],
                    keys[SDL_SCANCODE_S] || keys[SDL_SCANCODE_DOWN],
                    float(right) - float(left), keys[SDL_SCANCODE_SPACE], reset};
                auto input = wave::resolve_pedals(pedals, current.speed, reverse);
                reverse = input.reverse;
                previous = current;
                drive.step(input);
                current = drive.pose();
                if (reset) {
                    previous = current;
                    recenter();
                }
                reset = false;
                accumulator -= dt;
            }
        }

        int width = 0, height = 0;
        if (!SDL_GetWindowSizeInPixels(window.get(), &width, &height)) throw std::runtime_error(SDL_GetError());
        if (!(flags & SDL_WINDOW_MINIMIZED) && width > 0 && height > 0) {
            const auto pose = wave::interpolate(previous, current, static_cast<float>(accumulator / dt));
            const bool inspecting = SDL_GetMouseState(nullptr, nullptr) & SDL_BUTTON_LMASK;
            chase.update(camera, pose, active ? static_cast<float>(elapsed) : 0.f, inspecting);
            yard.draw(pose, width, height, camera);
        }
        int speed = static_cast<int>(std::lround(std::abs(current.speed) * 3.6f));
        const bool high_quality = yard.highQuality();
        if (speed != title_speed || reverse != title_reverse || high_quality != title_high_quality) {
            char title[240];
            std::snprintf(title, sizeof(title),
                "Wave | Gol 1000   %d km/h   [%s] | AA %s · WASD ou setas · Espaço freio de mão · F8 qualidade · F11 tela · C câmera · L faróis · R reposicionar · Esc sair",
                speed, reverse ? "Ré" : "D", high_quality ? "alto" : "padrão");
            SDL_SetWindowTitle(window.get(), title);
            title_speed = speed;
            title_reverse = reverse;
            title_high_quality = high_quality;
        }
        SDL_Delay(active ? 1 : 40);
    }
}
}

int main(int argc, char** argv) {
    const bool windowed = argc == 2 && std::string_view(argv[1]) == "--windowed";
    if (argc != 1 && !windowed) { std::cerr << "Uso: wave_app [--windowed]\n"; return 2; }
#ifdef WAVE_VULKAN_DEFAULT_VARIABLE
    // Configure the process environment before SDL or Filament starts any threads.
    if (!SDL_getenv_unsafe("VK_LOADER_DRIVERS_DISABLE") && !SDL_getenv_unsafe("VK_LOADER_DRIVERS_SELECT") &&
        !SDL_getenv_unsafe("VK_DRIVER_FILES") && !SDL_getenv_unsafe("VK_ICD_FILENAMES") &&
        !SDL_getenv_unsafe("VK_ADD_DRIVER_FILES")) {
        if (SDL_setenv_unsafe(WAVE_VULKAN_DEFAULT_VARIABLE, WAVE_VULKAN_DEFAULT_VALUE, 0) != 0) {
            std::cerr << "Falha ao configurar o driver Vulkan deste build\n";
            return 3;
        }
        std::clog << "Configuração Vulkan do build " << WAVE_VULKAN_DEFAULT_VARIABLE
                  << '=' << WAVE_VULKAN_DEFAULT_VALUE << '\n';
    }
#endif
#if defined(__linux__) && !defined(__ANDROID__)
    SDL_SetHint(SDL_HINT_VIDEO_DRIVER, "x11");
#endif
    if (!SDL_Init(SDL_INIT_VIDEO)) {
        std::cerr << "SDL: " << SDL_GetError() << '\n';
        return 3;
    }
    int status = 0;
    try {
        run(!windowed);
    } catch (const std::exception& e) {
        std::cerr << "Pátio do Gol: " << e.what() << '\n';
        status = 1;
    }
    SDL_Quit();
    return status;
}
