# Adapted from https://github.com/Crascit/DownloadProject/blob/master/CMakeLists.txt
#
# CAVEAT: use DownloadProject.cmake
#~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
#
if (CMAKE_VERSION VERSION_LESS 3.2)
    set(UPDATE_DISCONNECTED_IF_AVAILABLE "")
else ()
    set(UPDATE_DISCONNECTED_IF_AVAILABLE "UPDATE_DISCONNECTED 1")
endif ()

include(DownloadProject)
download_project(PROJ rlcsa
        GIT_REPOSITORY https://github.com/duscob/rlcsa.git
        GIT_TAG master
        ${UPDATE_DISCONNECTED_IF_AVAILABLE})


set(rlcsa_build_tools OFF CACHE BOOL "")
set(rlcsa_build_tests OFF CACHE BOOL "")
set(rlcsa_build_benchmarks OFF CACHE BOOL "")
set(rlcsa_install OFF CACHE BOOL "")

add_subdirectory(${rlcsa_SOURCE_DIR} ${rlcsa_BINARY_DIR} EXCLUDE_FROM_ALL)

include_directories("${rlcsa_SOURCE_DIR}")
