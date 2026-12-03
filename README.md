# TWRP for the Moto G4 (athene)

![TWRP](https://img.shields.io/badge/TWRP-twrp--14.1-0C5DA5)
![Status](https://img.shields.io/badge/status-in_development-orange)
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

## Goals

- Boots on the XT1622 with its prebuilt QCDT device tree image (`dt.img`) in the boot image header.
- Fits the 16,879,616-byte recovery partition (kernel and `dt.img` already use about 8.6 MB).
- Working adb, sideload and MTP over USB.
- Backup and restore of boot, system and data.
- Safe with the 3.10 kernel's f2fs `/data`: no `fsck.f2fs` and no modern `mkfs.f2fs` features,
  both of which corrupt `/data` or make the kernel panic on this phone.

## Status

In development. See [CHANGELOG.md](CHANGELOG.md).

## Testing a build

Boot it once without writing anything to the phone:

```
fastboot boot twrp-athene.img
```

Flash it to the recovery partition only after it works:

```
fastboot flash recovery twrp-athene.img
```

## Credits

TeamWin (TWRP), the minimal-manifest-twrp project, Moto-G4-Plus-CAF (device tree, kernel),
acroreiser (kernel backports), LineageOS, AOSP.

## License

Apache License 2.0: see [LICENSE](LICENSE). The kernel image built into the recovery is GPL-2.0;
its source and patches are in athene-port-kit (`kernel/`).
