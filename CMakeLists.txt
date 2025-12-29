cmake_minimum_required(VERSION 3.10)

#Project Information
project(benchmark_self-index)


# Location of internal cmake modules
set(CMAKE_MODULE_PATH
        ${CMAKE_MODULE_PATH}
        ${PROJECT_SOURCE_DIR}/cmake)

# Guard against in-source builds and bad build-type strings
include(ConfigSafeGuards)


# Include benchmarks
include(ConfigSRIndex)
include(ConfigRLCSA)
include(ConfigFMIndex)
include(ConfigGIndex)
include(ConfigLZIndex)
include(ConfigHIndex)
