#!/usr/bin/env python3
"""Pruebas: guardia de solo lectura + flujo completo con adb simulado.

Uso: python3 tests/test_discovery.py
"""
import json
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts" / "discovery"))
import readonly_guard as g  # noqa: E402
from adb_discovery import COMMANDS  # noqa: E402

ok = 0


def expect(cond, msg):
    global ok
    if not cond:
        sys.exit(f"FALLA: {msg}")
    ok += 1


# 1. Todo el plan pasa la guardia
for _, name, cmd in COMMANDS:
    g.check(cmd)
    ok += 1

# 2. Comandos peligrosos son rechazados
DANGEROUS = [
    "rm -rf /data", "reboot", "reboot bootloader", "pm uninstall com.x", "pm disable-user com.x",
    "pm clear com.x", "setprop ro.debuggable 1", "settings put global x 1", "dd if=/dev/zero of=/dev/block/mmcblk0",
    "getprop; reboot", "getprop && rm x", "cat /proc/version > /sdcard/x", "logcat -c",
    "mount -o remount,rw /system", "su -c id", "am start -n x/y", "input keyevent 3",
    "cat /proc/$(reboot)", "ls `reboot`", "dumpsys package | sh", "svc wifi disable",
    "settings delete global x", "pm grant com.x perm", "echo $PATH",
]
for c in DANGEROUS:
    try:
        g.check(c)
    except g.ReadOnlyViolation:
        ok += 1
        continue
    sys.exit(f"FALLA: la guardia aceptó '{c}'")

# 3. Flujo completo con adb simulado
with tempfile.TemporaryDirectory() as tmp:
    wrapper = Path(tmp) / "adb"
    wrapper.write_text(f"#!/bin/sh\nexec {sys.executable} {REPO / 'tests' / 'fake_adb.py'} \"$@\"\n")
    wrapper.chmod(wrapper.stat().st_mode | stat.S_IEXEC)
    out = Path(tmp) / "reports"
    r = subprocess.run([sys.executable, str(REPO / "scripts/discovery/adb_discovery.py"),
                        "--adb", str(wrapper), "--connect", "10.0.0.5", "--out", str(out)],
                       capture_output=True, text=True)
    expect(r.returncode == 0, f"discovery terminó con {r.returncode}: {r.stderr}")
    rep = next(out.iterdir())
    man = json.loads((rep / "MANIFEST.json").read_text())
    expect(len(man["entries"]) == len(COMMANDS), "manifest incompleto")
    expect(man["readonly"] is True, "manifest sin readonly")
    summ = (rep / "SUMMARY.md").read_text()
    expect("5.0.2" in summ and "| 21 |" in summ, "versión Android no extraída")
    expect("1823 MB" in summ, "RAM no extraída")
    expect("SECRET123" not in summ, "serial filtrado en SUMMARY")
    expect("no encontrado" in summ, "detección su incorrecta")
    expect("com.mstar.tv.tvplayer" in summ, "paquete mstar no listado")
    expect(b"\r" not in (rep / "raw" / "getprop.txt").read_bytes(), "CRLF no normalizado")
    v = subprocess.run([sys.executable, str(REPO / "scripts/analysis/verify_report.py"), str(rep)],
                       capture_output=True, text=True)
    expect(v.returncode == 0, "verify_report falló sobre reporte intacto")
    (rep / "raw" / "getprop.txt").write_text("manipulado")
    v = subprocess.run([sys.executable, str(REPO / "scripts/analysis/verify_report.py"), str(rep)],
                       capture_output=True, text=True)
    expect(v.returncode == 1 and "ALTERADO" in v.stdout, "verify_report no detectó alteración")

print(f"OK — {ok} comprobaciones pasaron.")
