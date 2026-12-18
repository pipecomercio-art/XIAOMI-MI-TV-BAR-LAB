#!/usr/bin/env python3
"""Diagnóstico ADB de SOLO LECTURA para Xiaomi MDZ-18-DA.

Uso:
  python3 adb_discovery.py --connect 192.168.1.50      # ADB por red
  python3 adb_discovery.py --serial XXXXXXXX           # dispositivo ya visible
  python3 adb_discovery.py --dry-run                   # solo muestra comandos
  python3 adb_discovery.py --only audio,security       # categorías parciales

Genera diagnostics/reports/<AAAAMMDD-HHMMSS>_<id>/ con:
  raw/*.txt        salida cruda de cada comando
  MANIFEST.json    comando, código de salida, duración y SHA-256 por archivo
  SUMMARY.md       resumen legible (hechos extraídos de este reporte)

Cada comando pasa por readonly_guard.check(); si no pasa, se aborta.
Solo usa la biblioteca estándar de Python.
"""

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import readonly_guard  # noqa: E402
import summary  # noqa: E402

REPO = HERE.parent.parent
DEFAULT_OUT = REPO / "diagnostics" / "reports"
SCRIPT_VERSION = "0.1.0"

# (categoría, archivo, comando adb shell)
COMMANDS = [
    # identidad y build
    ("identity", "getprop", "getprop"),
    ("identity", "build_prop", "cat /system/build.prop"),
    ("identity", "default_prop", "cat /default.prop"),
    ("identity", "uname", "uname -a"),
    ("identity", "proc_version", "cat /proc/version"),
    ("identity", "proc_cmdline", "cat /proc/cmdline"),
    ("identity", "uptime", "uptime"),
    # hardware
    ("hardware", "cpuinfo", "cat /proc/cpuinfo"),
    ("hardware", "meminfo", "cat /proc/meminfo"),
    ("hardware", "cpu_freq", "cat /sys/devices/system/cpu/cpu0/cpufreq/cpuinfo_max_freq"),
    ("hardware", "asound_cards", "cat /proc/asound/cards"),
    ("hardware", "asound_pcm", "cat /proc/asound/pcm"),
    ("hardware", "dev_snd", "ls -l /dev/snd"),
    ("hardware", "input_devices", "cat /proc/bus/input/devices"),
    ("hardware", "display_size", "wm size"),
    ("hardware", "display_density", "wm density"),
    # almacenamiento
    ("storage", "partitions", "cat /proc/partitions"),
    ("storage", "mounts", "cat /proc/mounts"),
    ("storage", "df", "df"),
    ("storage", "by_name_platform", "ls -l /dev/block/platform/*/by-name/"),
    ("storage", "by_name_root", "ls -l /dev/block/by-name/"),
    ("storage", "block_dir", "ls -l /dev/block/"),
    ("storage", "emmc_info", "cat /sys/class/mmc_host/mmc0/mmc0:0001/name"),
    # software
    ("software", "packages_all", "pm list packages -f"),
    ("software", "packages_system", "pm list packages -s"),
    ("software", "packages_thirdparty", "pm list packages -3"),
    ("software", "packages_disabled", "pm list packages -d"),
    ("software", "service_list", "service list"),
    ("software", "processes", "ps"),
    ("software", "settings_global", "settings list global"),
    ("software", "settings_system", "settings list system"),
    ("software", "settings_secure", "settings list secure"),
    # seguridad / acceso
    ("security", "id", "id"),
    ("security", "selinux", "getenforce"),
    ("security", "su_paths", "ls -l /system/xbin/su /system/bin/su /sbin/su /su/bin/su"),
    ("security", "xbin", "ls -l /system/xbin/"),
    ("security", "sbin", "ls -l /sbin/"),
    # audio (carril AUDIO)
    ("audio", "dumpsys_audio", "dumpsys audio"),
    ("audio", "dumpsys_audio_flinger", "dumpsys media.audio_flinger"),
    ("audio", "dumpsys_audio_policy", "dumpsys media.audio_policy"),
    ("audio", "dumpsys_hdmi_control", "dumpsys hdmi_control"),
    ("audio", "dumpsys_tv_input", "dumpsys tv_input"),
    ("audio", "packages_tv_source", "pm list packages mstar"),
    ("audio", "packages_mitv", "pm list packages mitv"),
    # red
    ("network", "ip_addr", "ip addr"),
    ("network", "ip_route", "ip route"),
    ("network", "netcfg", "netcfg"),
    ("network", "dumpsys_wifi", "dumpsys wifi"),
    ("network", "dumpsys_bluetooth", "dumpsys bluetooth_manager"),
    # logs (lectura de buffer, sin borrar)
    ("logs", "logcat", "logcat -d -v time -t 3000"),
    ("logs", "dmesg", "dmesg"),
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run(cmd, timeout):
    t0 = time.monotonic()
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           timeout=timeout)
        out, rc = p.stdout, p.returncode
    except subprocess.TimeoutExpired as e:
        out, rc = (e.stdout or b"") + b"\n[TIMEOUT]\n", -1
    return out.replace(b"\r\n", b"\n").replace(b"\r", b""), rc, round(time.monotonic() - t0, 3)


def resolve_device(adb, args):
    if args.connect:
        target = args.connect if ":" in args.connect else f"{args.connect}:5555"
        out, _, _ = run([adb, "connect", target], 20)
        print(out.decode(errors="replace").strip())
        return target
    if args.serial:
        return args.serial
    out, _, _ = run([adb, "devices"], 20)
    devs = [l.split()[0] for l in out.decode(errors="replace").splitlines()[1:]
            if l.strip() and l.split()[-1] == "device"]
    if len(devs) != 1:
        sys.exit(f"Se esperaba 1 dispositivo autorizado, hay {len(devs)}: {devs}. "
                 "Usa --connect IP o --serial.")
    return devs[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--connect", help="IP[:puerto] para adb connect")
    ap.add_argument("--serial", help="serial adb ya conectado")
    ap.add_argument("--adb", default=os.environ.get("ADB", "adb"), help="ruta a adb")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="carpeta de reportes")
    ap.add_argument("--only", help="categorías separadas por coma")
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cats = set(args.only.split(",")) if args.only else None
    plan = [c for c in COMMANDS if cats is None or c[0] in cats]

    # La guardia se aplica a TODO el plan antes de tocar el dispositivo.
    for _, name, cmd in plan:
        readonly_guard.check(cmd)

    if args.dry_run:
        for cat, name, cmd in plan:
            print(f"[{cat:9}] {name:28} adb shell {cmd}")
        print(f"\n{len(plan)} comandos, todos aprobados por readonly_guard.")
        return 0

    adb = shutil.which(args.adb) or args.adb
    if not (Path(adb).exists() or shutil.which(adb)):
        sys.exit("No se encontró adb. Instala Android Platform Tools o usa --adb RUTA.")

    serial = resolve_device(adb, args)
    state, _, _ = run([adb, "-s", serial, "get-state"], 20)
    if state.decode(errors="replace").strip() != "device":
        sys.exit(f"Dispositivo {serial} no está en estado 'device' "
                 f"({state.decode(errors='replace').strip()}). "
                 "¿Aceptaste el diálogo de depuración en la pantalla?")

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    safe_id = re.sub(r"[^A-Za-z0-9]+", "-", serial).strip("-")[-12:]
    outdir = Path(args.out) / f"{stamp}_{safe_id}"
    raw = outdir / "raw"
    raw.mkdir(parents=True, exist_ok=False)

    host_adb, _, _ = run([adb, "version"], 20)
    manifest = {
        "tool": "adb_discovery.py",
        "tool_version": SCRIPT_VERSION,
        "created": dt.datetime.now().astimezone().isoformat(),
        "host": {"os": platform.platform(), "python": platform.python_version(),
                 "adb": host_adb.decode(errors="replace").splitlines()[:1]},
        "device_target": serial,
        "readonly": True,
        "entries": [],
    }

    for i, (cat, name, cmd) in enumerate(plan, 1):
        readonly_guard.check(cmd)
        print(f"[{i:2}/{len(plan)}] {name} ...", end=" ", flush=True)
        out, rc, secs = run([adb, "-s", serial, "shell", cmd], args.timeout)
        f = raw / f"{name}.txt"
        f.write_bytes(out)
        manifest["entries"].append({
            "category": cat, "file": f"raw/{name}.txt", "command": cmd,
            "returncode": rc, "seconds": secs, "bytes": len(out),
            "sha256": sha256_bytes(out),
        })
        print(f"{len(out)} B")

    summ = summary.build(outdir)
    (outdir / "SUMMARY.md").write_text(summ, encoding="utf-8")
    manifest["summary_sha256"] = sha256_bytes(summ.encode("utf-8"))
    (outdir / "MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False),
                                          encoding="utf-8")
    print(f"\nReporte: {outdir}")
    print("Revisa SUMMARY.md. Los raw/ pueden contener MAC y serial: no los publiques.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
