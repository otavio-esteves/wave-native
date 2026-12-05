include(FetchContent)

# Only the CPU rigid-body library is needed by the test yard.
foreach(option_name IN ITEMS JPH_USE_DX12 JPH_USE_VK JPH_USE_MTL JPH_USE_CPU_COMPUTE
        ENABLE_OBJECT_STREAM ENABLE_INSTALL DEBUG_RENDERER_IN_DEBUG_AND_RELEASE
        PROFILER_IN_DEBUG_AND_RELEASE ENABLE_ALL_WARNINGS GENERATE_DEBUG_SYMBOLS
        INTERPROCEDURAL_OPTIMIZATION OVERRIDE_CXX_FLAGS USE_STATIC_MSVC_RUNTIME_LIBRARY
        USE_SSE4_1 USE_SSE4_2 USE_AVX USE_AVX2 USE_AVX512 USE_LZCNT USE_TZCNT
        USE_F16C USE_FMADD)
    set(${option_name} OFF)
endforeach()
set(CPP_RTTI_ENABLED ON)
FetchContent_Declare(Jolt
    URL https://codeload.github.com/jrouwe/JoltPhysics/tar.gz/cf16769bb0ede9c45d57d06068ff0689e9702f5c
    URL_HASH SHA256=4a6b3fed152fd0fa3d9a855f0e8ed06e74ecd5fa1021ae2e1fc3249c30d769bd
    SOURCE_SUBDIR Build
)
FetchContent_MakeAvailable(Jolt)

add_library(wave_sim STATIC drive.cpp)
target_compile_features(wave_sim PUBLIC cxx_std_20)
target_link_libraries(wave_sim PUBLIC wave_core PRIVATE Jolt)
