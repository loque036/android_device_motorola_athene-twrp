#
# TWRP BoardConfig for the Moto G4 (athene, XT1622)
# Values from the Moto-G4-Plus-CAF / athene-port-kit LineageOS device tree.
#

DEVICE_PATH := device/motorola/athene

# Architecture
TARGET_ARCH := arm64
TARGET_ARCH_VARIANT := armv8-a
TARGET_CPU_ABI := arm64-v8a
TARGET_CPU_ABI2 :=
TARGET_CPU_VARIANT := generic
TARGET_CPU_VARIANT_RUNTIME := cortex-a53

TARGET_2ND_ARCH := arm
TARGET_2ND_ARCH_VARIANT := armv8-a
TARGET_2ND_CPU_ABI := armeabi-v7a
TARGET_2ND_CPU_ABI2 := armeabi
TARGET_2ND_CPU_VARIANT := generic
TARGET_2ND_CPU_VARIANT_RUNTIME := cortex-a53

# Platform
TARGET_BOARD_PLATFORM := msm8952
TARGET_BOOTLOADER_BOARD_NAME := MSM8952
TARGET_NO_BOOTLOADER := true
TARGET_NO_RADIOIMAGE := true

# Kernel: prebuilt 3.10 kernel from athene-port-kit (GCC 4.9, with FunctionFS AIO for adb,
# binder, renameat2 and the kernfs write fix). The QCDT dt.img is not supported by the
# Android 14 mkbootimg; tools/pack-recovery.py puts it in the v0 boot image header.
BOARD_KERNEL_CMDLINE := androidboot.console=ttyHSL0 androidboot.hardware=qcom msm_rtb.filter=0x237 ehci-hcd.park=3 androidboot.bootdevice=7824900.sdhci lpm_levels.sleep_disabled=1 androidboot.selinux=permissive
BOARD_KERNEL_CMDLINE += androidboot.boot_devices=soc.0/7824900.sdhci
BOARD_KERNEL_BASE := 0x80000000
BOARD_KERNEL_PAGESIZE := 2048
BOARD_KERNEL_IMAGE_NAME := Image.gz
BOARD_MKBOOTIMG_ARGS := --ramdisk_offset 0x01000000 --tags_offset 0x00000100
TARGET_PREBUILT_KERNEL := $(DEVICE_PATH)/prebuilt/Image.gz

# Partitions (sizes from the real XT1622 partition table)
BOARD_FLASH_BLOCK_SIZE := 131072
BOARD_BOOTIMAGE_PARTITION_SIZE := 16777216
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 16879616
BOARD_SYSTEMIMAGE_PARTITION_SIZE := 2684354560
BOARD_USERDATAIMAGE_PARTITION_SIZE := 27258650624
BOARD_CACHEIMAGE_PARTITION_SIZE := 260014080
BOARD_CACHEIMAGE_FILE_SYSTEM_TYPE := ext4
TARGET_USERIMAGES_USE_EXT4 := true
TARGET_USERIMAGES_USE_F2FS := true
TARGET_COPY_OUT_VENDOR := vendor

# Recovery
BOARD_HAS_NO_SELECT_BUTTON := true
BOARD_HAS_LARGE_FILESYSTEM := true
TARGET_RECOVERY_FSTAB := $(DEVICE_PATH)/recovery.fstab
TARGET_RECOVERY_DEVICE_DIRS += $(DEVICE_PATH)  # recovery/root/*
TARGET_RECOVERY_PIXEL_FORMAT := RGBX_8888
BOARD_RAMDISK_USE_XZ := true
BOARD_SUPPRESS_SECURE_ERASE := true

# TWRP
TW_THEME := portrait_hdpi
TW_DEVICE_VERSION := athene
RECOVERY_SDCARD_ON_DATA := true
TW_DEFAULT_EXTERNAL_STORAGE := true
TARGET_RECOVERY_QCOM_RTC_FIX := true
TW_BRIGHTNESS_PATH := "/sys/class/leds/lcd-backlight/brightness"
TW_MAX_BRIGHTNESS := 255
TW_DEFAULT_BRIGHTNESS := 128
TW_INPUT_BLACKLIST := "hbtp_vm"
TW_USE_TOOLBOX := true
TW_NO_SCREEN_TIMEOUT := false

# Battery: read /sys/class/power_supply/battery directly. Without this TWRP 14.1 asks the health
# HAL, which this recovery does not ship, and the battery level stays empty. (TW_CUSTOM_BATTERY_PATH
# alone does not turn this on: Android.mk tests the flag before it sets it.)
TW_USE_LEGACY_BATTERY_SERVICES := true

# No MTP: switching the USB gadget to mtp,adb hangs a kernel worker on this 3.10 kernel and the
# hung task watchdog panics the phone after ~60 s (first fastboot boot test). USB stays in adb
# mode; copy files with adb push/pull.
TW_EXCLUDE_MTP := true

# twrp-14.1 links recovery against libboot_control_client but does not copy it into the ramdisk
# (recovery then fails with "CANNOT LINK EXECUTABLE" and init restarts it every 5 s).
TARGET_RECOVERY_DEVICE_MODULES += libboot_control_client android.hardware.boot-V1-ndk
TW_RECOVERY_ADDITIONAL_RELINK_LIBRARY_FILES +=     $(TARGET_OUT_SHARED_LIBRARIES)/libboot_control_client.so     $(TARGET_OUT_SHARED_LIBRARIES)/android.hardware.boot-V1-ndk.so

# /data is not encrypted on this phone (3.10 kernel f2fs) - no crypto, saves space.
TW_INCLUDE_CRYPTO := false
TW_INCLUDE_FBE := false

# Size: kernel + dt.img already take ~8.6 MB of the 16.1 MB recovery partition.
TW_EXCLUDE_TWRPAPP := true
TW_EXCLUDE_PYTHON := true
TW_EXCLUDE_NANO := true
TW_EXCLUDE_BASH := true
TW_EXCLUDE_TZDATA := true
TW_EXCLUDE_LPDUMP := true
TW_EXCLUDE_LPTOOLS := true
TW_EXCLUDE_APEX := true
TW_EXTRA_LANGUAGES := false
TW_INCLUDE_NTFS_3G := false
TW_NO_EXFAT_FUSE := true
TW_NO_FASTBOOTD := true
# TW_EXCLUDE_ENCRYPTED_BACKUPS must stay unset: in twrp-14.1 "true" makes recovery link libopenaes
# while openaes/Android.mk skips building it. Unset already builds recovery with
# -DTW_EXCLUDE_ENCRYPTED_BACKUPS (bootable/recovery/Android.mk).

# No logcat/logd: no room in the recovery partition. TWRP's own log is /tmp/recovery.log
# (adb pull), and dmesg works.
