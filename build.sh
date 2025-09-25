#!/bin/bash

make -C mpy-cross/

# cp patch/libffi/ffi.c lib/libffi/src/arm/

cd ports/unix/
export CROSS_COMPILE=aarch64-v01c01-linux-gnu-
# export CROSS_COMPILE=aarch64-v01c01-linux-musl-
# export CROSS_COMPILE=arm-himix410-linux-
# export CROSS_COMPILE=arm-linux-gnueabihf-
# export CROSS_COMPILE=arm-v01c02-linux-musleabi-
# export CROSS_COMPILE=arm-sigmastar-linux-uclibcgnueabihf-
# export CROSS_COMPILE=arm-unknown-linux-uclibcgnueabihf-
# export CROSS_COMPILE=x86_64-linux-gnu-

# VARIANT=standard
VARIANT=lvgl
make VARIANT=${VARIANT} clean
make VARIANT=${VARIANT} deplibs -j12
make VARIANT=${VARIANT} submodules -j12
make VARIANT=${VARIANT} CHIP_PLATFORM=CHIP_PLATFORM_HISI_V6_0 -j12
