# TWRP for the Moto G4 (athene)

![TWRP](https://img.shields.io/badge/TWRP-twrp--14.1-0C5DA5)
![Status](https://img.shields.io/badge/status-release_(build_6)-brightgreen)
![License](https://img.shields.io/badge/license-Apache_2.0-blue)

TWRP device tree for the **Motorola Moto G4 (athene, XT1622)**, built from the
[TWRP minimal manifest](https://github.com/minimal-manifest-twrp/platform_manifest_twrp_aosp)
branch `twrp-14.1`.

It is the recovery for the unofficial LineageOS builds made with
[athene-port-kit](https://github.com/loque036/athene-port-kit) (LineageOS 17.1 to 24), and uses the
same patched 3.10 kernel. The kernel is what makes adb work: the stock 3.10 kernel has no
FunctionFS AIO, so adb in older TWRP builds for this phone stayed "offline" or "unauthorized".

**64-bit**, like the LineageOS builds: an arm64 kernel and recovery (`arm64-v8a`), with 32-bit (`armv7`)
as the second architecture. Motorola's stock firmware for this phone is 32-bit only.

> **Made by an AI.** The device tree, build scripts and docs in this repository were written by
> **Claude** (Anthropic's AI model, working through Claude Code). [@loque036](https://github.com/loque036)
> owns the project and the phone, decides what to work on and tests every build on the device.
> Review it before you rely on it, as you would any other unofficial recovery.

## What works

Tested on the XT1622 (details in [CHANGELOG.md](CHANGELOG.md)):

- Boots with the phone's QCDT device tree image (`dt.img`) in the boot image header and fits the
  16,879,616-byte recovery partition.
- adb over USB.
- Wipe (Dalvik/ART cache, cache, data).
- Installing the LineageOS 24 zip (it writes `/dev/block/bootdevice/by-name/{system,oem,boot}`),
  MindTheGapps 17 (finds the product partition, `oem` on this phone, as `by-name/product`) and
  the port kit's GApps add-on.
- Safe with the 3.10 kernel's f2fs `/data`: no `fsck.f2fs` and no modern `mkfs.f2fs` features,
  both of which corrupt `/data` or make the kernel panic on this phone.

Not tested: adb sideload, backup and restore. Not included: MTP (switching the USB gadget to MTP
hangs a kernel worker on this kernel; use adb push/pull) and decryption (data is not encrypted on
the LineageOS builds for this phone).

## Installing

You need an unlocked bootloader and a PC with `fastboot`. Download `twrp-athene-build6.img`
from the [latest release](https://github.com/loque036/android_device_motorola_athene-twrp/releases/latest)
and check its SHA-256.

1. Power the phone off, then hold **Power + Volume Down** to reach the bootloader.
2. Optional, to try it without writing anything: `fastboot boot twrp-athene-build6.img`.
3. Flash it:

   ```
   fastboot flash recovery twrp-athene-build6.img
   ```

   `Image not signed or corrupt` from the bootloader is normal on an unlocked Moto.
4. With the volume keys select **Recovery Mode** and press Power. Go straight into TWRP the first
   time: the stock firmware can restore its own recovery if it boots first.

Later, reach TWRP from the bootloader menu (steps 1 and 4) or with `adb reboot recovery`.
Installing LineageOS: see the port kit's
[INSTALL.md](https://github.com/loque036/athene-port-kit/blob/lineageos/docs/INSTALL.md).

## Building

On a Linux x86-64 host with Docker; the port kit's `rom-build:athene` image works
(`tools/server/Dockerfile.athene` there).

1. Sync the TWRP tree and add this repository:

   ```
   mkdir twrp && cd twrp
   repo init -u https://github.com/minimal-manifest-twrp/platform_manifest_twrp_aosp.git -b twrp-14.1 --depth=1
   repo sync -c -j8 --no-tags --no-clone-bundle
   git clone <this repository> device/motorola/athene
   ```

2. Build, with the TWRP tree mounted at `/src`:

   ```
   docker run --rm -v $PWD:/src rom-build:athene bash /src/device/motorola/athene/tools/build.sh
   ```

   `tools/build.sh` applies `tools/patch-twrp.py` to the TWRP sources, builds only the recovery
   ramdisk (`lunch twrp_athene-ap2a-eng`; the build's own `recovery.img` is over the partition
   size), trims it with `tools/trim-ramdisk.py`, and packs the image with the prebuilt kernel and
   `dt.img` (`tools/pack-recovery.py`, which refuses an image over the partition size).
3. The result is `out/target/product/athene/twrp-athene.img`.

### Kernel

`prebuilt/Image.gz` and `prebuilt/dt.img` are a Linux 3.10.108 kernel built with GCC 4.9, see
[prebuilt/README.md](prebuilt/README.md). Its source is [loque036/android_kernel_motorola_athene](https://github.com/loque036/android_kernel_motorola_athene)
(tag `twrp-build6`; this recovery's kernel config is `athene/twrp-build5.config` on branch `lineage-24.0`).

## Credits

TeamWin (TWRP), the minimal-manifest-twrp project, Moto-G4-Plus-CAF (device tree, kernel),
acroreiser (kernel backports), LineageOS, AOSP.

## License

Apache License 2.0: see [LICENSE](LICENSE). The kernel image built into the recovery is GPL-2.0;
its source is [loque036/android_kernel_motorola_athene](https://github.com/loque036/android_kernel_motorola_athene).
