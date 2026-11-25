#!/usr/bin/env python3
# Patches for the TWRP sources (bootable/recovery), applied by tools/build.sh. Idempotent.
# Run from the top of the TWRP source tree.
#
# (1) f2fs on the athene 3.10 kernel: the kernel's f2fs driver only knows the "encrypt"
#     feature. A /data made with "make_f2fs -g android -O project_quota,extra_attr" (TWRP's and
#     AOSP recovery's defaults) makes the kernel panic at boot, and fsck.f2fs from Android 15+
#     "repairs" the old on-disk format into a broken one. So:
#       - TWRP "Format data" / "Change file system" (partition.cpp Wipe_F2FS): plain make_f2fs -f
#       - recovery --wipe_data from Android's factory reset (recovery_utils/roots.cpp): same
#       - "Repair file system" is not offered for f2fs (partition.cpp Can_Repair)
import sys

done = []


def patch(path, old, new, tag):
    s = open(path).read()
    if tag in s:
        done.append("already " + tag)
        return
    if s.count(old) != 1:
        sys.exit("!!! PATCH FAILED: %s: %s (matches=%d)" % (tag, path, s.count(old)))
    open(path, "w").write(s.replace(old, new))
    done.append("ok " + tag)


P = "bootable/recovery/partition.cpp"
patch(P,
      '\t\tf2fs_command = "/system/bin/make_f2fs -g android";\n',
      '\t\tf2fs_command = "/system/bin/make_f2fs -f";  // athene (1): no -g android on 3.10 f2fs\n',
      "athene (1)")
patch(P,
      '\tf2fs_command += " -O project_quota,extra_attr";\n\n'
      '\tif(needs_casefold)\n\t\tf2fs_command += " -O casefold -C utf8";\n\n'
      '\tif (Needs_Fs_Compress)\n\t\tf2fs_command += " -O compression,extra_attr";\n',
      '\t// athene (1b): the 3.10 kernel f2fs knows no project_quota/extra_attr/casefold/compression\n'
      '\t(void)needs_casefold;\n',
      "athene (1b)")
patch(P,
      '\tif (TWFunc::Path_Exists("/system/bin/sload_f2fs")) {\n'
      '\t\tf2fs_command += " && sload_f2fs -t /data " + Actual_Block_Device;\n\t}\n',
      '\t// athene (1c): no sload_f2fs (modern on-disk layout)\n',
      "athene (1c)")
patch(P,
      '\telse if (Current_File_System == "f2fs" && TWFunc::Path_Exists("/system/bin/fsck.f2fs"))\n'
      '\t\treturn true;\n',
      '\telse if (Current_File_System == "f2fs")\n'
      '\t\treturn false;  // athene (1d): fsck.f2fs corrupts the 3.10 kernel f2fs /data\n',
      "athene (1d)")

R = "bootable/recovery/recovery_utils/roots.cpp"
patch(R,
      '  std::vector<std::string> make_f2fs_cmd = {\n    "/system/bin/make_f2fs",\n'
      '    "-g",\n    "android",\n  };\n\n'
      '  make_f2fs_cmd.push_back("-O");\n  make_f2fs_cmd.push_back("project_quota,extra_attr");\n\n'
      '  if (needs_casefold) {\n',
      '  // athene (1e): plain make_f2fs -f, the 3.10 kernel f2fs knows no modern features\n'
      '  std::vector<std::string> make_f2fs_cmd = {\n    "/system/bin/make_f2fs",\n    "-f",\n  };\n\n'
      '  if (false && needs_casefold) {\n',
      "athene (1e)")
patch(R,
      '  if (v->fs_mgr_flags.fs_compress) {\n    make_f2fs_cmd.push_back("-O");\n'
      '    make_f2fs_cmd.push_back("compression");\n',
      '  if (false && v->fs_mgr_flags.fs_compress) {  // athene (1f)\n    make_f2fs_cmd.push_back("-O");\n'
      '    make_f2fs_cmd.push_back("compression");\n',
      "athene (1f)")

# (2) TW_INPUT_BLACKLIST never matches with the soong build: the cflag is already a string
#     literal (-DTW_INPUT_BLACKLIST="hbtp_vm") and EXPAND() quotes it a second time, so device
#     names are compared with "\"hbtp_vm\"". athene's hbtp_vm (virtual touch helper with relative
#     axes) is then taken for a mouse and TWRP draws a mouse pointer.
patch("bootable/recovery/minuitwrp/events.cpp",
      '    char* bl = strdup(EXPAND(TW_INPUT_BLACKLIST));\n',
      '    char* bl = strdup(TW_INPUT_BLACKLIST);  // athene (2): soong already quotes it\n',
      "athene (2)")

print("\n".join(done))
