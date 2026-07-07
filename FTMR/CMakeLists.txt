cmake_minimum_required(VERSION 3.14)
project(FTMR)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(FTMR_SRC_DIR ${CMAKE_CURRENT_SOURCE_DIR}/src)

enable_testing()

add_subdirectory(src)
add_subdirectory(tools)
add_subdirectory(test)
add_subdirectory(example)