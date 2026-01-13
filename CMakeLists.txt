cmake_minimum_required(VERSION 3.16)
project(pqc_bench C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)

if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "" FORCE)
endif()

# liboqs atteso come subfolder "liboqs/"
set(OQS_BUILD_ONLY_LIB ON CACHE BOOL "Build only liboqs" FORCE)
set(OQS_DIST_BUILD ON CACHE BOOL "Disable CPU-specific opts unless enabled" FORCE)
add_subdirectory(liboqs)

find_package(OpenSSL REQUIRED)

add_executable(bench_sig src/bench_sig.c)
add_executable(bench_kem src/bench_kem.c)

target_include_directories(bench_sig PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)
target_include_directories(bench_kem PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src)

target_include_directories(bench_sig PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/liboqs/include)
target_include_directories(bench_kem PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/liboqs/include)

target_link_libraries(bench_sig PRIVATE oqs OpenSSL::Crypto)
target_link_libraries(bench_kem PRIVATE oqs OpenSSL::Crypto)

# Header generati da liboqs (oqsconfig.h) stanno nella build di liboqs
target_include_directories(bench_sig PRIVATE ${CMAKE_BINARY_DIR}/liboqs/include)
target_include_directories(bench_kem PRIVATE ${CMAKE_BINARY_DIR}/liboqs/include)


