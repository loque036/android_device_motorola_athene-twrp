#!/bin/bash
# Build TWRP for athene. Run inside the build container with the TWRP tree (twrp-14.1 minimal
# manifest) at /src and this repository at /src/device/motorola/athene.
#   OUT_DIR    build output (default /src/out)
# Result: $OUT_DIR/target/product/athene/twrp-athene.img
set -e
cd /src
D=device/motorola/athene
export OUT_DIR=${OUT_DIR:-/src/out}
P=$OUT_DIR/target/product/athene

echo "##### [$(date "+%F %T")] patches"
python3 $D/tools/patch-twrp.py

echo "##### [$(date "+%F %T")] build"
export ALLOW_MISSING_DEPENDENCIES=true
# neutral build user/host in prop.default (ro.build.user, the eng.<user> build id)
export BUILD_USERNAME=builder BUILD_HOSTNAME=athene
set +u
source build/envsetup.sh
lunch twrp_athene-ap2a-eng  # Android 14: <product>-<release>-<variant>
# Build the ramdisk only: the build's own recovery.img (kernel + untrimmed ramdisk, no dt) is
# over the partition size and stops ninja. The image is packed below.
# The build never removes files from recovery/root once a module is dropped: start clean.
rm -rf $P/recovery/root $P/ramdisk-recovery.img $P/ramdisk-recovery.cpio
mka -j$(nproc) $P/ramdisk-recovery.img

echo "##### [$(date "+%F %T")] trim ramdisk"
python3 $D/tools/trim-ramdisk.py $P/ramdisk-recovery.img $P/ramdisk-recovery-trimmed.img

echo "##### [$(date "+%F %T")] pack"
# Same command line as the LineageOS boot image.
CMDLINE="androidboot.console=ttyHSL0 androidboot.hardware=qcom msm_rtb.filter=0x237 ehci-hcd.park=3 androidboot.bootdevice=7824900.sdhci lpm_levels.sleep_disabled=1 androidboot.selinux=permissive androidboot.boot_devices=soc.0/7824900.sdhci"
python3 $D/tools/pack-recovery.py \
    --kernel $D/prebuilt/Image.gz --ramdisk $P/ramdisk-recovery-trimmed.img --dt $D/prebuilt/dt.img \
    --cmdline "$CMDLINE" --base 0x80000000 --pagesize 2048 \
    --ramdisk_offset 0x01000000 --tags_offset 0x00000100 \
    --max-size 16879616 -o $P/twrp-athene.img
sha256sum $P/twrp-athene.img
echo "##### [$(date "+%F %T")] DONE"
