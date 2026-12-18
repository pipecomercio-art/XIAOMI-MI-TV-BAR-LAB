#!/usr/bin/env python3
"""adb simulado para probar los scripts sin dispositivo. Imita un MIUI TV antiguo."""
import sys

args = sys.argv[1:]
if args[:1] == ["-s"]:
    args = args[2:]

CANNED = {
    "getprop": "[ro.product.model]: [MiTV3]\n[ro.product.device]: [fake_device]\n"
               "[ro.build.version.release]: [5.0.2]\n[ro.build.version.sdk]: [21]\n"
               "[ro.secure]: [1]\n[ro.debuggable]: [0]\n[ro.serialno]: [SECRET123]\n"
               "[ro.board.platform]: [monaco]\n[ro.build.fingerprint]: [Xiaomi/fake/fake:5.0.2/x/1:user/release-keys]\n",
    "cat /proc/meminfo": "MemTotal:        1867000 kB\n",
    "cat /proc/cpuinfo": "processor\t: 0\nprocessor\t: 1\nprocessor\t: 2\nprocessor\t: 3\nHardware\t: Monaco\n",
    "cat /proc/partitions": "major minor  #blocks  name\n\n 179        0    7634944 mmcblk0\n 179        1     204800 mmcblk0p1\n",
    "ls -l /dev/block/platform/*/by-name/": "lrwxrwxrwx root root 2015-01-01 00:00 system -> /dev/block/mmcblk0p1\n",
    "pm list packages -f": "package:/system/app/A.apk=com.a\npackage:/system/app/B.apk=com.b\n",
    "pm list packages mstar": "package:com.mstar.tv.tvplayer\n",
    "getenforce": "Enforcing\n",
    "ls -l /system/xbin/su /system/bin/su /sbin/su /su/bin/su": "/system/xbin/su: No such file or directory\r\n",
}

if args == ["version"]:
    print("Android Debug Bridge version 1.0.41 (fake)")
elif args[:1] == ["connect"]:
    print(f"connected to {args[1]}")
elif args == ["get-state"]:
    print("device")
elif args == ["devices"]:
    print("List of devices attached\nFAKE0001\tdevice\n")
elif args[:1] == ["shell"]:
    out = CANNED.get(args[1], f"/system/bin/sh: {args[1].split()[0]}: not found\n")
    sys.stdout.write(out.replace("\n", "\r\n"))  # imita CRLF de adb antiguo
else:
    sys.exit(f"fake_adb: no soportado {args}")
