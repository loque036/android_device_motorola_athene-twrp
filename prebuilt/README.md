# Prebuilt kernel

- `Image.gz`: Linux 3.10.108 for athene, built with GCC 4.9 from the athene kernel plus the
  backports and local patches listed in
  [athene-port-kit](https://github.com/loque036/athene-port-kit) `kernel/` (up to local patch 0011
  and 0017, the USB freeze fix). GPL-2.0. Source with every commit:
  [loque036/android_kernel_motorola_athene](https://github.com/loque036/android_kernel_motorola_athene),
  tag `twrp-build6`; the exact config is `athene/twrp-build5.config` on branch `lineage-24.0`.
  Since build 5 the version string names a neutral build user (`athene@…`); builds 5 and 6 use the same config.
- `dt.img`: the Qualcomm QCDT device tree image built from the same kernel's msm8952 device trees
  (dtbTool, `--force-v3 --motorola 1`).

Same `dt.img` as the LineageOS 24 boot image.
