# Prebuilt kernel

- `Image.gz`: Linux 3.10.108 for athene, built with GCC 4.9 from the athene kernel plus the
  backports and local patches listed in
  [athene-port-kit](https://github.com/loque036/athene-port-kit) `kernel/` (up to local patch 0010,
  the kernfs write fix). GPL-2.0; the source and patches are there.
- `dt.img`: the Qualcomm QCDT device tree image built from the same kernel's msm8952 device trees
  (dtbTool, `--force-v3 --motorola 1`).

Same kernel and `dt.img` as the LineageOS 24 boot image (port kit fix 146).
