add_library(ftmr_check_lib STATIC ftmr_check_lib.cpp)
target_include_directories(ftmr_check_lib PUBLIC ${CMAKE_CURRENT_SOURCE_DIR} ${FTMR_SRC_DIR})
target_link_libraries(ftmr_check_lib PUBLIC ftmr)
target_compile_features(ftmr_check_lib PUBLIC cxx_std_17)

add_executable(ftmr_check ftmr_check.cpp)
target_link_libraries(ftmr_check PRIVATE ftmr_check_lib)
target_compile_features(ftmr_check PRIVATE cxx_std_17)
