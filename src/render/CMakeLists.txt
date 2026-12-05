# The packaged Linux SDK uses libc++. Keep its ABI private to this adapter.
if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux" OR NOT CMAKE_SYSTEM_PROCESSOR MATCHES "^(x86_64|amd64|AMD64)$")
    message(FATAL_ERROR "The graphical preset currently supports Linux x86-64")
endif()
if(NOT CMAKE_CXX_COMPILER_ID STREQUAL "Clang")
    message(FATAL_ERROR "The Filament SDK for Linux requires Clang with libc++")
endif()

set(WAVE_FILAMENT_SDK "" CACHE PATH "Pre-extracted Filament v1.56.0 SDK")
if(NOT WAVE_FILAMENT_SDK)
    if(IS_DIRECTORY "${PROJECT_SOURCE_DIR}/deps/sdk/filament/include")
        set(WAVE_FILAMENT_SDK "${PROJECT_SOURCE_DIR}/deps/sdk/filament")
    else()
        include(FetchContent)
        FetchContent_Declare(filament_sdk
            URL https://github.com/google/filament/releases/download/v1.56.0/filament-v1.56.0-linux.tgz
            URL_HASH SHA256=393dcc066987345282f4b5c3f525ab053d9c21087141cdc8015f403cddf455f0)
        FetchContent_MakeAvailable(filament_sdk)
        set(WAVE_FILAMENT_SDK "${filament_sdk_SOURCE_DIR}")
    endif()
endif()
set(asset_dir "${CMAKE_BINARY_DIR}/assets")
set(daylight_dir "${asset_dir}/daylight")
set(daylight_assets "${daylight_dir}/daylight_skybox.ktx" "${daylight_dir}/daylight_ibl.ktx")
set(yard_sources "${PROJECT_SOURCE_DIR}/assets/yard")
set(yard_textures)
foreach(surface asphalt concrete)
    foreach(channel color arm normal)
        list(APPEND yard_textures "${yard_sources}/${surface}_${channel}.jpg")
    endforeach()
endforeach()
add_custom_command(OUTPUT "${asset_dir}/yard.glb"
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/make_yard.py" "${asset_dir}"
    DEPENDS make_yard.py inspection_canopy.py ${yard_textures} "${yard_sources}/gol_ground_visibility.png" VERBATIM)
add_custom_command(OUTPUT ${daylight_assets}
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${daylight_dir}"
    COMMAND "${WAVE_FILAMENT_SDK}/bin/cmgen" -q --size=256 --ibl-samples=256
        --format=ktx "--deploy=${daylight_dir}" "${yard_sources}/park_parking_indirect.hdr"
    COMMAND "${WAVE_FILAMENT_SDK}/bin/cmgen" -q --size=1024 --format=ktx
        "--extract=${daylight_dir}" "${yard_sources}/park_parking.hdr"
    DEPENDS "${yard_sources}/park_parking_indirect.hdr" "${yard_sources}/park_parking.hdr" "${WAVE_FILAMENT_SDK}/bin/cmgen" VERBATIM)
set(probe_names open)
foreach(z 8 17 26)
    foreach(x -18 0 18)
        list(APPEND probe_names "x${x}_z${z}")
    endforeach()
endforeach()
foreach(probe IN LISTS probe_names)
    set(src "${yard_sources}/inspection_probes/${probe}.ktx")
    set(dst "${asset_dir}/inspection_probes/${probe}.ktx")
    add_custom_command(OUTPUT "${dst}"
        COMMAND "${CMAKE_COMMAND}" -E make_directory "${asset_dir}/inspection_probes"
        COMMAND "${CMAKE_COMMAND}" -E copy_if_different "${src}" "${dst}" DEPENDS "${src}" VERBATIM)
    list(APPEND inspection_assets "${dst}")
endforeach()
add_custom_target(wave_yard_assets DEPENDS "${asset_dir}/yard.glb" ${daylight_assets} ${inspection_assets})

set(mirror_package "${asset_dir}/rear_mirror.filamat")
add_custom_command(OUTPUT "${mirror_package}"
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${asset_dir}"
    COMMAND "${WAVE_FILAMENT_SDK}/bin/matc" -p desktop -a vulkan
        -o "${mirror_package}" "${CMAKE_CURRENT_SOURCE_DIR}/rear_mirror.mat"
    DEPENDS rear_mirror.mat "${WAVE_FILAMENT_SDK}/bin/matc" VERBATIM)
add_custom_target(wave_mirror_material DEPENDS "${mirror_package}")

add_library(wave_render STATIC yard.cpp rear_mirror.cpp vehicle_lights.cpp inspection_reflections.cpp)
add_dependencies(wave_render wave_mirror_material)
add_dependencies(wave_render wave_yard_assets)
target_include_directories(wave_render PUBLIC "${PROJECT_SOURCE_DIR}/src")
target_include_directories(wave_render SYSTEM PRIVATE "${WAVE_FILAMENT_SDK}/include")
target_compile_options(wave_render PRIVATE -stdlib=libc++)
find_path(libcxx_include __config PATH_SUFFIXES lib/llvm-18/include/c++/v1 include/c++/v1)
if(libcxx_include)
    target_include_directories(wave_render SYSTEM BEFORE PRIVATE "${libcxx_include}")
endif()
find_library(libcxx NAMES libc++.so.1 REQUIRED PATH_SUFFIXES lib/llvm-18/lib)
find_library(libcxxabi NAMES libc++abi.so.1 REQUIRED PATH_SUFFIXES lib/llvm-18/lib)
set(filament_archives)
foreach(name gltfio_core uberarchive uberzlib filament backend filabridge filaflat shaders
        utils geometry bluegl bluevk ibl smol-v vkshaders ktxreader image basis_transcoder
        dracodec meshoptimizer mikktspace stb zstd)
    list(APPEND filament_archives "${WAVE_FILAMENT_SDK}/lib/x86_64/lib${name}.a")
endforeach()
# Filament's static libraries have cyclic dependencies.
list(JOIN filament_archives "," filament_group)
target_link_libraries(wave_render PRIVATE "$<LINK_GROUP:RESCAN,${filament_group}>"
    "${libcxx}" "${libcxxabi}" ${CMAKE_DL_LIBS} pthread)
