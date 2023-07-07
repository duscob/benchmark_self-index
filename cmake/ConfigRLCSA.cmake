set(ExternalProjectName rlcsa)

include(ExternalProject)
ExternalProject_Add(
        ${ExternalProjectName}
        GIT_REPOSITORY https://github.com/duscob/rlcsa.git
        GIT_TAG master
        UPDATE_DISCONNECTED ON
        CMAKE_ARGS
        -DCMAKE_INSTALL_PREFIX=${CMAKE_INSTALL_PREFIX}
        CMAKE_CACHE_ARGS
        -DRLCSA_ENABLE_TESTS:BOOL=OFF
        -DRLCSA_ENABLE_TOOLS:BOOL=OFF
        -DRLCSA_ENABLE_BENCHMARKS:BOOL=ON
        -DRLCSA_ENABLE_INSTALL:BOOL=OFF
        INSTALL_COMMAND ""
)

ExternalProject_Get_property(${ExternalProjectName} BINARY_DIR)
set(${ExternalProjectName}_BINARY_DIR ${BINARY_DIR})
