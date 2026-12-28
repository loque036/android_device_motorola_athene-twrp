# Changelog

Every TWRP build that boots on the phone (Moto G4 XT1622), newest first.

## 2026-12-26, build 6 (flashed to the recovery partition)

- Kernel: fixed a bug in the USB driver behind adb and sideload. It wrote to memory it had
  already freed, which could stop a storage read for good and freeze the recovery while it was
  connected to a PC (port kit fix 241). Earlier builds have this bug.
- Kernel: a cancelled USB transfer no longer keeps the USB endpoint busy (port kit fix 164).

Same device tree and ramdisk contents as build 5 otherwise. Image 16637952 bytes (241664 bytes free),
SHA-256 `87691c5f4efeec58888b227c45455d43222e03bf2f44f78496a8531276757cfb`.
Booted with `fastboot boot` on 2026-12-26: /data (f2fs) and /cache mount, 1.8 GB read over adb, reboot
to system works. Then flashed: the recovery partition reads back identical to the image, and it
installed LineageOS 24 (2026-12-26 build), MindTheGapps 17 and the GApps add-on.

## 2026-12-22, build 5 (flashed to the recovery partition)

- No personal build details in the image: the build user and host in `prop.default`
  (`ro.build.user`, the `eng.<user>` build id) are now neutral, and so is the user in the kernel's
  version string (same kernel code, 10 bytes of the banner changed).
- README: install and build instructions.

Same device tree and ramdisk contents as build 4 otherwise. Image 16637952 bytes (241664 bytes free),
SHA-256 `a756658047be420da5b52aaf67aad2b9bfb1df299146df5738f2ae18fbe0593e`.
Booted with `fastboot boot` on 2026-12-22: neutral `ro.build.user`/`ro.build.host` and kernel banner
checked on the phone, /data (f2fs) and /cache mount, internal storage readable, reboot to system
works.

## 2026-12-21, build 4 (flashed to the recovery partition on 2026-12-21)

- GApps install: `/dev/block/bootdevice/by-name/product` now links to the oem partition, where
  LineageOS 24 keeps its product image, and `/product` is in the fstab. MindTheGapps looks for
  that by-name link (it reads fstabs in AOSP format only); with build 3 it found no product
  partition and copied Play Services and the Play Store into `/system/product`, a link to
  `/product`, which in the recovery was only a folder in RAM. The ROM zip installed fine.

Image 16625664 bytes, 253952 bytes free in the recovery partition.

Tested with `fastboot boot`: boots, `by-name/product` points to `oem` (mmcblk0p45) and mounts,
`/dev/block/bootdevice` is still there. Installing GApps with it is not tested yet.

## 2026-12-21, build 3 (flashed to the recovery partition on 2026-12-21)

- LineageOS zips install: TWRP now creates `/dev/block/bootdevice` at boot, as the stock and
  LineageOS recoveries do. Build 2 did not, so every ROM zip stopped with
  `E1001: Failed to update system image` (the zips write `/dev/block/bootdevice/by-name/system`).

Image 16623616 bytes, 256000 bytes free in the recovery partition.

Tested with `fastboot boot`: boots, `/dev/block/bootdevice` points to the eMMC and
`by-name/system`, `oem` and `boot` resolve through it; `ro.product.device` is athene, so the
LineageOS zip's device check passes. Flashed and used for a clean install: the LineageOS zip
installs and boots; GApps did not land on the product partition (fixed in build 4).

## 2026-11-25, build 2 (flashed to the recovery partition on 2026-11-26)

First release. Image 16623616 bytes, 256000 bytes free in the recovery partition.

- Battery level and charging state show again: TWRP reads them from the kernel
  (`TW_USE_LEGACY_BATTERY_SERVICES`). Build 1 asked the battery HAL, which is not in this recovery.

Tested on the phone:
- Loaded with `fastboot boot`: boots, battery shows, adb works, /system_root mounts read-write.
- Touch works (tested on build 1; same UI code).
- Flashed with `fastboot flash recovery`, then started with `adb reboot recovery`: boots to TWRP,
  battery shows, /data and /cache mount. Android still boots normally afterwards.

Not tested yet: backup and restore, installing zips, adb sideload.

Known limits: same as build 1 (no MTP, no logcat, no decryption, clock wrong until set).

## Unreleased: 2026-11-25, build 1 (tested with `fastboot boot`, not flashed yet)

First build that boots. Image 16625664 bytes, 253952 bytes free in the recovery partition.

Works (checked over adb, loaded with `fastboot boot`):
- Boots to the TWRP home screen in about 14 s; display, brightness.
- adb in recovery: shell, push and pull (16 MB file, checksum matches).
- /data (f2fs) and /cache mount; internal storage visible at /sdcard.
- Stable: no kernel panic after several minutes.

Not tested yet: touch, backup and restore, installing zips, adb sideload.

Known limits:
- No MTP: copy files with `adb push`/`adb pull`. Switching the USB mode is not reliable on
  the 3.10 kernel.
- No logcat in recovery (space). TWRP's log is /tmp/recovery.log.
- The clock is wrong until it is set (same as LineageOS before it has network).
- No decryption: /data is not encrypted on this phone.

How it got there (one fix per test boot):
- Ramdisk trimmed to fit the 16.1 MB partition next to the kernel and dt.img: no crypto
  libraries (ICU, keystore), no fsck.f2fs or sload_f2fs (unsafe for this /data), no logcat.
- recovery could not start: libboot_control_client and the boot HAL library were missing from
  the ramdisk.
- /data and /cache did not mount: fstab now uses /dev/block/by-name.
- The phone panicked after 62 s: the kernel's hung task watchdog flagged an idle power
  management worker. Switched off in recovery, as Android itself does.
- A mouse pointer was drawn: the input blacklist did not work with the soong build (patched).

## Repository created

- README, license, device tree, build and packing scripts.
