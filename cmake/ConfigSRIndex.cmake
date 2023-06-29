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
download_project(PROJ sr-index
        GIT_REPOSITORY https://github.com/duscob/sr-index-private.git
        GIT_TAG main
        ${UPDATE_DISCONNECTED_IF_AVAILABLE})


set(sr-index_build_tools OFF CACHE BOOL "")
set(sr-index_build_tests OFF CACHE BOOL "")
set(sr-index_build_benchmarks OFF CACHE BOOL "")
set(sr-index_install OFF CACHE BOOL "")

add_subdirectory(${sr-index_SOURCE_DIR} ${ri_BINARY_DIR})

include_directories("${sr-index_SOURCE_DIR}/include")
