#!/usr/bin/env python3
# Pack an athene recovery image: Android boot image header v0 with the Qualcomm QCDT dt.img.
#
# The athene bootloader (msm8952, 2016) loads the device tree from a QCDT "dt.img" whose size is
# stored in the v0 header's header_version slot and which follows the second-stage area.
# Android 10+ mkbootimg dropped that (--dt), and without the DT the bootloader falls back to
# fastboot. The LineageOS port kit patches mkbootimg for boot.img (port kit fix 96); here we pack
# the image ourselves from the TWRP build's kernel and ramdisk.
#
# usage: pack-recovery.py --kernel Image.gz --ramdisk ramdisk-recovery.img --dt dt.img
#                         --cmdline "..." --base 0x80000000 --pagesize 2048
#                         --ramdisk_offset 0x01000000 --tags_offset 0x00000100
#                         [--max-size 16879616] [--reference boot.img] -o recovery.img
import argparse, hashlib, struct, sys

ap = argparse.ArgumentParser()
ap.add_argument("--kernel", required=True)
ap.add_argument("--ramdisk", required=True)
ap.add_argument("--dt", required=True)
ap.add_argument("--cmdline", default="")
ap.add_argument("--base", type=lambda x: int(x, 0), default=0x80000000)
ap.add_argument("--kernel_offset", type=lambda x: int(x, 0), default=0x00008000)
ap.add_argument("--ramdisk_offset", type=lambda x: int(x, 0), default=0x01000000)
ap.add_argument("--second_offset", type=lambda x: int(x, 0), default=0x00f00000)
ap.add_argument("--tags_offset", type=lambda x: int(x, 0), default=0x00000100)
ap.add_argument("--pagesize", type=int, default=2048)
ap.add_argument("--os_version", type=lambda x: int(x, 0), default=0, help="packed os_version/patch level word")
ap.add_argument("--max-size", type=int, default=0)
ap.add_argument("--reference", help="a working boot.img: check that the load addresses match")
ap.add_argument("-o", "--output", required=True)
a = ap.parse_args()

K = open(a.kernel, "rb").read()
R = open(a.ramdisk, "rb").read()
D = open(a.dt, "rb").read()
S = b""
ps = a.pagesize
cmd = a.cmdline.encode()
if len(cmd) > 512 + 1024 - 2:
    sys.exit("cmdline too long")


def pad(x):
    return x + b"\0" * ((-len(x)) % ps)


sha = hashlib.sha1()
for part in (K, R, S, D):
    sha.update(part)
    sha.update(struct.pack("<I", len(part)))

hdr = bytearray(ps)
struct.pack_into("<8s10I", hdr, 0, b"ANDROID!",
                 len(K), a.base + a.kernel_offset,
                 len(R), a.base + a.ramdisk_offset,
                 len(S), (a.base + a.second_offset) if S else 0,  # mkbootimg writes 0 without a second stage
                 a.base + a.tags_offset, ps,
                 len(D),  # QCDT: dt size in the header_version slot
                 a.os_version)
hdr[64:64 + min(len(cmd), 511)] = cmd[:511]
hdr[576:576 + 20] = sha.digest()
if len(cmd) > 511:
    hdr[608:608 + len(cmd) - 511] = cmd[511:]

img = bytes(hdr) + pad(K) + pad(R) + pad(S) + pad(D)

if a.reference:
    ref = open(a.reference, "rb").read(48)
    mine = struct.unpack_from("<10I", hdr, 8)
    theirs = struct.unpack_from("<10I", ref, 8)
    # compare kernel/ramdisk/second/tags addresses and page size, not sizes
    for i, name in ((1, "kernel_addr"), (3, "ramdisk_addr"), (5, "second_addr"), (6, "tags_addr"), (7, "page_size")):
        if mine[i] != theirs[i]:
            sys.exit("%s differs from reference: %#x != %#x" % (name, mine[i], theirs[i]))
    print("load addresses match", a.reference)

print("kernel %d, ramdisk %d, dt %d -> image %d bytes" % (len(K), len(R), len(D), len(img)))
if a.max_size and len(img) > a.max_size:
    sys.exit("!!! image is %d bytes, %d over the %d-byte partition" % (len(img), len(img) - a.max_size, a.max_size))
if a.max_size:
    print("fits: %d bytes free in the recovery partition" % (a.max_size - len(img)))
open(a.output, "wb").write(img)
