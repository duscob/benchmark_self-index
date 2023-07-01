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
        -D${ExternalProjectName}_build_tools:BOOL=OFF
        -D${ExternalProjectName}_build_tests:BOOL=OFF
        -D${ExternalProjectName}_build_benchmarks:BOOL=ON
        -D${ExternalProjectName}_build_install:BOOL=OFF
        INSTALL_COMMAND ""
)

ExternalProject_Get_property(${ExternalProjectName} BINARY_DIR)
set(${ExternalProjectName}_BINARY_DIR ${BINARY_DIR})
