cmake_minimum_required(VERSION 3.28)
project(Wave VERSION 0.1 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_CXX_SCAN_FOR_MODULES OFF)
option(WAVE_GRAPHICS "Build the interactive test yard" ON)
include(CTest)
add_library(wave_core INTERFACE)
target_include_directories(wave_core INTERFACE "${PROJECT_SOURCE_DIR}/src")
add_subdirectory(src/sim)

include(FetchContent)
FetchContent_Declare(json
    URL https://codeload.github.com/nlohmann/json/tar.gz/55f93686c01528224f448c19128836e7df245f72
    URL_HASH SHA256=67f4cdd9ca930c9c1e130af4a437c7fc98fab77a2846fc2d2a14b4943831f8ef)
FetchContent_MakeAvailable(json)
add_library(wave_data STATIC src/data/scenario.cpp)
target_link_libraries(wave_data PUBLIC wave_core PRIVATE nlohmann_json::nlohmann_json)
add_executable(wave_cli apps/simulate.cpp)
target_link_libraries(wave_cli PRIVATE wave_sim wave_data nlohmann_json::nlohmann_json)
if(WAVE_GRAPHICS)
    find_package(Python3 3.12 REQUIRED COMPONENTS Interpreter)
    find_package(SDL3 3.2 CONFIG REQUIRED COMPONENTS SDL3-shared)
    add_subdirectory(src/render)
    add_executable(wave_app apps/play.cpp)
    target_link_libraries(wave_app PRIVATE wave_sim wave_render SDL3::SDL3-shared)

    set(WAVE_VULKAN_DRIVER_FILES "" CACHE STRING "Vulkan driver manifest paths for the local Wave build")
    set(WAVE_VULKAN_DRIVERS_DISABLE "" CACHE STRING "Vulkan driver manifest filters for the local Wave build")
    if(WAVE_VULKAN_DRIVER_FILES)
        target_compile_definitions(wave_app PRIVATE
            WAVE_VULKAN_DEFAULT_VARIABLE="VK_DRIVER_FILES"
            WAVE_VULKAN_DEFAULT_VALUE="${WAVE_VULKAN_DRIVER_FILES}")
    elseif(WAVE_VULKAN_DRIVERS_DISABLE)
        target_compile_definitions(wave_app PRIVATE
            WAVE_VULKAN_DEFAULT_VARIABLE="VK_LOADER_DRIVERS_DISABLE"
            WAVE_VULKAN_DEFAULT_VALUE="${WAVE_VULKAN_DRIVERS_DISABLE}")
    endif()

    set(wave_linux_tools "${PROJECT_SOURCE_DIR}/deps/sdk/linux-tools/usr")
    foreach(runtime_path IN ITEMS "${SDL3_DIR}" "${libcxx}" "${libcxxabi}")
        cmake_path(IS_PREFIX wave_linux_tools "${runtime_path}" NORMALIZE uses_linux_tools)
        if(uses_linux_tools)
            # The extracted Debian libraries also need their indirect dependencies from the SDK.
            target_link_options(wave_app PRIVATE "LINKER:--disable-new-dtags")
            break()
        endif()
    endforeach()

    set(gol_source "${PROJECT_SOURCE_DIR}/assets/gol/source/gol.gltf")
    set(gol_packer "${PROJECT_SOURCE_DIR}/tools/assets/rebuild_gol.py")
    set(gol_output "${CMAKE_BINARY_DIR}/assets/gol.glb")
    add_custom_command(OUTPUT "${gol_output}"
        COMMAND "${Python3_EXECUTABLE}" "${gol_packer}" --source "${gol_source}"
                --output "${gol_output}" --depfile "${gol_output}.d"
        DEPENDS "${gol_source}" "${gol_packer}"
        DEPFILE "${gol_output}.d"
        VERBATIM)
    add_custom_target(wave_gol DEPENDS "${gol_output}")
    add_dependencies(wave_app wave_gol)
endif()
if(BUILD_TESTING)
    if(WAVE_GRAPHICS)
        add_test(NAME gol_asset_packing
            COMMAND "${Python3_EXECUTABLE}" "${PROJECT_SOURCE_DIR}/tests/tools/test_rebuild_gol.py")
        set_tests_properties(gol_asset_packing PROPERTIES LABELS assets)
    endif()
    add_subdirectory(tests/data)
    add_executable(wave_camera_tests tests/game/chase_camera_test.cpp)
    target_link_libraries(wave_camera_tests PRIVATE wave_core)
    add_test(NAME chase_camera COMMAND wave_camera_tests)
    set_tests_properties(chase_camera PROPERTIES LABELS presentation)
    add_executable(wave_sim_tests tests/sim/drive_test.cpp)
    target_link_libraries(wave_sim_tests PRIVATE wave_sim)
    add_test(NAME yard_driving COMMAND wave_sim_tests)
    add_test(NAME yard_scenario COMMAND wave_cli "${PROJECT_SOURCE_DIR}/data/scenarios/yard.json" 720)
    set_tests_properties(yard_driving yard_scenario PROPERTIES LABELS sim)
endif()
