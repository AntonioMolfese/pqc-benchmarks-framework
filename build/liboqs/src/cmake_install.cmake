# Install script for directory: /Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/usr/local")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "Release")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

# Set path to fallback-tool for dependency-resolution.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/usr/bin/objdump")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/common/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/kem/bike/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/kem/frodokem/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/kem/ntruprime/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/kem/ntru/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/kem/classic_mceliece/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/kem/hqc/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/kem/kyber/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/kem/ml_kem/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/sig/ml_dsa/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/sig/falcon/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/sig/sphincs/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/sig/mayo/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/sig/cross/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/sig/uov/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/sig/snova/cmake_install.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for the subdirectory.
  include("/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/sig/slh_dsa/cmake_install.cmake")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/cmake/liboqs" TYPE FILE FILES
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/liboqsConfig.cmake"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/liboqsConfigVersion.cmake"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/pkgconfig" TYPE FILE FILES "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/liboqs.pc")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE STATIC_LIBRARY FILES "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/lib/liboqs.a")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/liboqs.a" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/liboqs.a")
    execute_process(COMMAND "/usr/bin/ranlib" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/liboqs.a")
  endif()
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/cmake/liboqs/liboqsTargets.cmake")
    file(DIFFERENT _cmake_export_file_changed FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/cmake/liboqs/liboqsTargets.cmake"
         "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/CMakeFiles/Export/c7e97583fbc7c9ca02085e7795e05761/liboqsTargets.cmake")
    if(_cmake_export_file_changed)
      file(GLOB _cmake_old_config_files "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/cmake/liboqs/liboqsTargets-*.cmake")
      if(_cmake_old_config_files)
        string(REPLACE ";" ", " _cmake_old_config_files_text "${_cmake_old_config_files}")
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/cmake/liboqs/liboqsTargets.cmake\" will be replaced.  Removing files [${_cmake_old_config_files_text}].")
        unset(_cmake_old_config_files_text)
        file(REMOVE ${_cmake_old_config_files})
      endif()
      unset(_cmake_old_config_files)
    endif()
    unset(_cmake_export_file_changed)
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/cmake/liboqs" TYPE FILE FILES "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/CMakeFiles/Export/c7e97583fbc7c9ca02085e7795e05761/liboqsTargets.cmake")
  if(CMAKE_INSTALL_CONFIG_NAME MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/cmake/liboqs" TYPE FILE FILES "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/CMakeFiles/Export/c7e97583fbc7c9ca02085e7795e05761/liboqsTargets-release.cmake")
  endif()
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/oqs" TYPE FILE FILES
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/oqs.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/common/aes/aes_ops.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/common/common.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/common/rand/rand.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/common/sha2/sha2_ops.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/common/sha3/sha3_ops.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/common/sha3/sha3x4_ops.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/kem.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/sig.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig_stfl/sig_stfl.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/bike/kem_bike.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/frodokem/kem_frodokem.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/ntruprime/kem_ntruprime.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/ntru/kem_ntru.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/classic_mceliece/kem_classic_mceliece.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/hqc/kem_hqc.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/kyber/kem_kyber.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/kem/ml_kem/kem_ml_kem.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/ml_dsa/sig_ml_dsa.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/falcon/sig_falcon.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/sphincs/sig_sphincs.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/mayo/sig_mayo.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/cross/sig_cross.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/uov/sig_uov.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/snova/sig_snova.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/liboqs/src/sig/slh_dsa/sig_slh_dsa.h"
    "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/include/oqs/oqsconfig.h"
    )
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
if(CMAKE_INSTALL_LOCAL_ONLY)
  file(WRITE "/Users/antoniomolfese/Desktop/TESI LM32/Nuova TESI/Framework/pqc-bench/build/liboqs/src/install_local_manifest.txt"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
endif()
