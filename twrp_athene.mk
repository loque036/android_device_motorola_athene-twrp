# Inherit from those products. Most specific first.
$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)

# TWRP common configuration
$(call inherit-product, vendor/twrp/config/common.mk)

# Device
$(call inherit-product, device/motorola/athene/device.mk)

PRODUCT_DEVICE := athene
PRODUCT_NAME := twrp_athene
PRODUCT_BRAND := motorola
PRODUCT_MODEL := Moto G4
PRODUCT_MANUFACTURER := motorola
