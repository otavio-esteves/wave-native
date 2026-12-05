find_package(Python3 REQUIRED COMPONENTS Interpreter)
add_test(NAME scenario_input_contract
    COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scenario_contract.py"
            "$<TARGET_FILE:wave_cli>" "${PROJECT_SOURCE_DIR}/data/scenarios/yard.json")
set_tests_properties(scenario_input_contract PROPERTIES LABELS sim)
