#!/usr/bin/env python3
# Remove files from the TWRP recovery ramdisk that athene does not need, so the image fits the
# 16879616-byte recovery partition next to the 7.7 MB kernel and the 0.9 MB QCDT dt.img.
#
# usage: trim-ramdisk.py ramdisk-recovery.img trimmed.img
#
# Reads the xz-compressed newc cpio from the build, drops the entries in REMOVE (keeping every
# other entry's mode, owner and contents exactly as built) and writes it again as xz with a CRC32
# check (the kernel's xz decompressor does not support CRC64). Inode numbers and timestamps are
# normalised like mkbootfs does (sequential inodes, mtime 0): smaller after compression and
# reproducible.
import lzma, sys

REMOVE = {
    # Only used for decrypting /data (TW_INCLUDE_CRYPTO is off: /data is not encrypted here).
    "system/lib64/libandroidicu.so",
    "system/lib64/libicuuc.so",
    "system/lib64/libicui18n.so",
    "system/bin/keystore_cli_v2",
    "system/lib64/libchrome.so",               # only keystore_cli_v2
    "system/lib64/libevent.so",                # only libchrome
    # fsck.f2fs from Android 14 "repairs" the 3.10 kernel f2fs /data into a broken one, and
    # sload_f2fs is only used after a modern make_f2fs. Never run either on this phone.
    "system/bin/fsck.f2fs",
    "system/bin/sload_f2fs",
    # TWRP app installer (TW_EXCLUDE_TWRPAPP does not drop it in twrp-14.1)
    "system/bin/me.twrp.twrpapp.apk",
    "system/bin/privapp-permissions-twrpapp.xml",
    # OPPO/Realme firmware decryption
    "system/bin/ozip_decrypt",
}

src, dst = sys.argv[1], sys.argv[2]
data = lzma.decompress(open(src, "rb").read())


def pad4(n):
    return (4 - n % 4) % 4


out = bytearray()
pos = 0
removed = []
ino = 300000
while True:
    hdr = data[pos:pos + 110]
    if hdr[:6] not in (b"070701", b"070702"):
        sys.exit("bad cpio header at %d" % pos)
    f = [int(hdr[6 + 8 * i:14 + 8 * i], 16) for i in range(13)]
    filesize, namesize = f[6], f[11]
    name_end = pos + 110 + namesize
    name = data[pos + 110:name_end - 1].decode()
    data_start = name_end + pad4(110 + namesize)
    end = data_start + filesize + pad4(filesize)
    entry = data[pos:end]
    pos = end
    if name == "TRAILER!!!":
        out += entry
        break
    if name.lstrip("./") in REMOVE:
        removed.append((name, filesize))
        continue
    ino += 1
    f[0], f[5] = ino, 0  # c_ino, c_mtime
    out += hdr[:6] + b"".join(b"%08X" % v for v in f) + entry[110:]

missing = REMOVE - {n.lstrip("./") for n, _ in removed}
for n, s in removed:
    print("removed %8d %s" % (s, n))
for n in sorted(missing):
    print("not in ramdisk (skipped): %s" % n)

xz = lzma.compress(bytes(out), format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC32,
                   filters=[{"id": lzma.FILTER_LZMA2, "preset": 9 | lzma.PRESET_EXTREME,
                             "dict_size": 32 << 20}])
open(dst, "wb").write(xz)
print("ramdisk: %d -> %d bytes" % (len(open(src, "rb").read()), len(xz)))
