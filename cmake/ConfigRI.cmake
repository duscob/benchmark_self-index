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
download_project(PROJ ri
        GIT_REPOSITORY https://github.com/duscob/ri.git
        GIT_TAG master
        ${UPDATE_DISCONNECTED_IF_AVAILABLE})


set(ri_build_tools OFF CACHE BOOL "")
set(ri_build_tests OFF CACHE BOOL "")
set(ri_build_benchmarks OFF CACHE BOOL "")
set(ri_install OFF CACHE BOOL "")

add_subdirectory(${ri_SOURCE_DIR} ${ri_BINARY_DIR} EXCLUDE_FROM_ALL)

include_directories("${ri_SOURCE_DIR}/include")
