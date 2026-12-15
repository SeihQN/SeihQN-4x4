cmake_minimum_required(VERSION 3.20)

# Point E16_SDK at a clone of https://github.com/OXI-Instruments/E16-SDK
# (with its submodules), e.g. cmake -DE16_SDK=../E16-SDK ..
set(E16_SDK "${CMAKE_CURRENT_LIST_DIR}/../E16-SDK" CACHE PATH "E16 SDK")
set(CMAKE_TOOLCHAIN_FILE "${E16_SDK}/cmake/arm-none-eabi.cmake")

project(e16_live C CXX ASM)

add_subdirectory(${E16_SDK} e16_sdk)

e16_add_firmware(e16_live main.c proto.c USB_NAME "E16 Live")
