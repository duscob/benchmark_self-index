cmake_minimum_required(VERSION 3.0)

#Project Information
project(benchmark_self-index)


# Location of internal cmake modules
set(CMAKE_MODULE_PATH
        ${CMAKE_MODULE_PATH}
        ${PROJECT_SOURCE_DIR}/cmake)

# Guard against in-source builds and bad build-type strings
include(ConfigSafeGuards)


#Global Setup
set(CMAKE_CXX_STANDARD 14)


# Set common include folder for module
set(COMMON_INCLUDES
        ${PROJECT_SOURCE_DIR}/include
        ${CMAKE_INSTALL_PREFIX}/include
        ${CMAKE_PREFIX_PATH}/include)

include_directories(${COMMON_INCLUDES})

#TODO Verify these compilation flags
set(CMAKE_CXX_FLAGS_DEBUG "-O0 -ggdb -g")
set(CMAKE_CXX_FLAGS_RELEASE "-Ofast -fstrict-aliasing -DNDEBUG -march=native -fopenmp")
set(CMAKE_CXX_FLAGS_RELWITHDEBINFO "-g -ggdb -Ofast -fstrict-aliasing -march=native")


include(ConfigGBenchmark)

include(ConfigRI)
set(RI_LIB ri)
set(LIBS ${LIBS} ${RI_LIB})

include(ConfigRLCSA)
set(RLCSA_LIB rlcsa)
set(LIBS ${LIBS} ${RLCSA_LIB})

find_library(GFLAGS_LIB gflags REQUIRED)
find_package(Threads)

find_library(SDSL_LIB sdsl REQUIRED)
find_library(DIVSUFSORT_LIB divsufsort REQUIRED)
find_library(DIVSUFSORT64_LIB divsufsort64 REQUIRED)
set(SDSL_LIBS ${SDSL_LIB} ${DIVSUFSORT_LIB} ${DIVSUFSORT64_LIB})
set(LIBS ${LIBS} ${SDSL_LIBS})

find_package(OpenMP REQUIRED)
set(LIBS ${LIBS} ${OpenMP_CXX_LIBRARIES})


cxx_executable_with_flags(bm_build_items "" "${GFLAGS_LIB};benchmark;${LIBS};${CMAKE_THREAD_LIBS_INIT}" benchmark/bm_build_items.cpp)
cxx_executable_with_flags(bm_locate "" "${GFLAGS_LIB};benchmark;${LIBS};${CMAKE_THREAD_LIBS_INIT}" benchmark/bm_locate.cpp)
