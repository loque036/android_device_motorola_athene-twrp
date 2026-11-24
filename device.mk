LOCAL_PATH := device/motorola/athene

# Non-A/B, no dynamic partitions, no vendor partition (pre-Treble phone).
PRODUCT_USE_DYNAMIC_PARTITIONS := false
AB_OTA_UPDATER := false

# The XT1622 shipped with Android 6; recovery only needs a sane value here.
PRODUCT_SHIPPING_API_LEVEL := 23
