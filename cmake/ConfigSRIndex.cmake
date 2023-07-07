set(ExternalProjectName sr-index)

include(ExternalProject)
ExternalProject_Add(
        ${ExternalProjectName}
        GIT_REPOSITORY https://github.com/duscob/sr-index-private.git
        GIT_TAG main
        UPDATE_DISCONNECTED ON
        CMAKE_ARGS
        -DCMAKE_INSTALL_PREFIX=${CMAKE_INSTALL_PREFIX}
        CMAKE_CACHE_ARGS
        -DSR-INDEX_ENABLE_TESTS:BOOL=OFF
        -DSR-INDEX_ENABLE_TOOLS:BOOL=OFF
        -DSR-INDEX_ENABLE_BENCHMARKS:BOOL=ON
        -DSR-INDEX_ENABLE_INSTALL:BOOL=OFF
        INSTALL_COMMAND ""
)

ExternalProject_Get_property(${ExternalProjectName} BINARY_DIR)
set(${ExternalProjectName}_BINARY_DIR ${BINARY_DIR})
