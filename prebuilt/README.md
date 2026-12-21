# Prebuilt kernel

- `Image.gz`: Linux 3.10.108 for athene, built with GCC 4.9 from the athene kernel plus the
  backports and local patches listed in
  [athene-port-kit](https://github.com/loque036/athene-port-kit) `kernel/` (up to local patch 0010,
  the kernfs write fix; commit 690c0a2f8f0). GPL-2.0. The full source with this kernel's config
  (`twrp_release.config`) is published with the port kit's LineageOS 24 release as
  `kernel-athene-3.10.108-source.tar.xz` (see `ATHENE-BUILDS.txt` in it).
  Since build 5 the version string names a neutral build user (`athene@…`); the code is unchanged.
- `dt.img`: the Qualcomm QCDT device tree image built from the same kernel's msm8952 device trees
  (dtbTool, `--force-v3 --motorola 1`).

Same kernel and `dt.img` as the LineageOS 24 boot image of port kit fix 146.
