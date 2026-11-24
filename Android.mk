# TWRP device tree for the Moto G4 (athene)
LOCAL_PATH := $(call my-dir)

ifeq ($(TARGET_DEVICE),athene)
include $(call all-subdir-makefiles,$(LOCAL_PATH))
endif
