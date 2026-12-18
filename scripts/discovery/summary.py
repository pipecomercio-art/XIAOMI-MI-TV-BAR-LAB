#!/usr/bin/env python3
"""Construye SUMMARY.md a partir de la carpeta raw/ de un reporte.

Uso standalone (regenerar):  python3 summary.py diagnostics/reports/CARPETA
"""

import re
import sys
from pathlib import Path

KEY_PROPS = [
    ("Modelo", "ro.product.model"),
    ("Dispositivo", "ro.product.device"),
    ("Nombre producto", "ro.product.name"),
    ("Marca / fabricante", "ro.product.manufacturer"),
    ("Board / plataforma", "ro.board.platform"),
    ("Hardware", "ro.hardware"),
    ("Android", "ro.build.version.release"),
    ("SDK", "ro.build.version.sdk"),
    ("Build display", "ro.build.display.id"),
    ("Build incremental", "ro.build.version.incremental"),
    ("Fingerprint", "ro.build.fingerprint"),
    ("Fecha build", "ro.build.date"),
    ("Tipo build", "ro.build.type"),
    ("Tags build", "ro.build.tags"),
    ("ABI", "ro.product.cpu.abi"),
    ("ABI list", "ro.product.cpu.abilist"),
    ("Parche seguridad", "ro.build.version.security_patch"),
]
SECURITY_PROPS = ["ro.secure", "ro.debuggable", "ro.adb.secure", "service.adb.root",
                  "ro.boot.veritymode", "ro.boot.verifiedbootstate",
                  "ro.boot.flash.locked", "ro.oem_unlock_supported", "persist.sys.usb.config"]
SENSITIVE = re.compile(r"(serial|mac|imei|wifi\.addr|bt\.addr|ssid)", re.I)


def read(raw: Path, name: str) -> str:
    p = raw / f"{name}.txt"
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def parse_getprop(text: str) -> dict:
    props = {}
    for m in re.finditer(r"^\[([^\]]+)\]: \[(.*)\]$", text, re.M):
        props[m.group(1)] = m.group(2)
    return props


def looks_failed(text: str) -> bool:
    t = text.strip().lower()
    return (not t) or any(s in t for s in ("not found", "no such file", "permission denied",
                                           "can't find service", "unknown command",
                                           "[timeout]", "inaccessible"))


def build(report_dir) -> str:
    report_dir = Path(report_dir)
    raw = report_dir / "raw"
    props = parse_getprop(read(raw, "getprop"))
    L = [f"# Resumen de diagnóstico — {report_dir.name}", "",
         "Todos los valores de este archivo son **[V-UNIDAD]** citando esta carpeta.",
         "Identificadores sensibles (serial, MAC) se omiten aquí; ver raw/ en local.", ""]

    L += ["## Identidad y build", "", "| Campo | Propiedad | Valor |", "|---|---|---|"]
    for label, key in KEY_PROPS:
        L.append(f"| {label} | `{key}` | {props.get(key, '—') or '—'} |")
    miui = {k: v for k, v in props.items() if "miui" in k.lower() or "mitv" in k.lower()}
    if miui:
        L += ["", "Propiedades MIUI/MiTV:", ""]
        L += [f"- `{k}` = {v}" for k, v in sorted(miui.items()) if not SENSITIVE.search(k)]

    L += ["", "## Kernel y CPU", ""]
    L.append("- Kernel: " + (read(raw, "proc_version").strip() or "—"))
    cpu = read(raw, "cpuinfo")
    hw = re.findall(r"^(Hardware|model name|Processor|CPU part)\s*:\s*(.+)$", cpu, re.M)
    for k, v in dict(hw).items():
        L.append(f"- {k}: {v.strip()}")
    ncores = len(re.findall(r"^processor\s*:", cpu, re.M))
    L.append(f"- Núcleos listados: {ncores}")
    mem = re.search(r"MemTotal:\s+(\d+)\s*kB", read(raw, "meminfo"))
    L.append(f"- MemTotal: {int(mem.group(1)) // 1024} MB" if mem else "- MemTotal: —")
    L.append("- Frecuencia máx cpu0 (kHz): " + (read(raw, "cpu_freq").strip() or "—"))

    L += ["", "## Seguridad / acceso", "", "| Propiedad | Valor |", "|---|---|"]
    for key in SECURITY_PROPS:
        L.append(f"| `{key}` | {props.get(key, '—') or '—'} |")
    L.append(f"| SELinux (getenforce) | {read(raw, 'selinux').strip() or '—'} |")
    L.append(f"| id del shell | {read(raw, 'id').strip() or '—'} |")
    su = read(raw, "su_paths")
    su_found = [l for l in su.splitlines() if re.search(r"/su$", l) and "No such" not in l]
    L.append(f"| Binario su | {'ENCONTRADO: ' + '; '.join(su_found) if su_found else 'no encontrado'} |")

    L += ["", "## Almacenamiento", ""]
    parts = re.findall(r"^\s*\d+\s+\d+\s+(\d+)\s+(\S+)$", read(raw, "partitions"), re.M)
    if parts:
        L += ["| Bloque | Tamaño (MB) |", "|---|---|"]
        L += [f"| {n} | {int(b) // 1024} |" for b, n in parts]
    byname = read(raw, "by_name_platform")
    if looks_failed(byname):
        byname = read(raw, "by_name_root")
    names = re.findall(r"(\S+)\s+->\s+(\S+)", byname)
    L += ["", "Particiones por nombre:", ""]
    L += [f"- `{a}` → `{b}`" for a, b in names] or ["- (no disponible sin permisos o ruta distinta)"]

    L += ["", "## Software", ""]
    for label, name in [("Paquetes totales", "packages_all"), ("Sistema", "packages_system"),
                        ("Terceros", "packages_thirdparty"), ("Deshabilitados", "packages_disabled")]:
        n = len(re.findall(r"^package:", read(raw, name), re.M))
        L.append(f"- {label}: {n}")
    srv = read(raw, "service_list")
    m = re.search(r"Found (\d+) services", srv)
    L.append(f"- Servicios: {m.group(1) if m else '—'}")

    L += ["", "## Audio (carril AUDIO)", ""]
    L.append("Tarjetas ALSA:")
    L += ["```", read(raw, "asound_cards").strip() or "—", "```"]
    for name in ("packages_tv_source", "packages_mitv"):
        pk = re.findall(r"^package:(\S+)", read(raw, name), re.M)
        L.append(f"- {name}: " + (", ".join(pk) if pk else "—"))
    devs = sorted(set(re.findall(r"\b(AUDIO_DEVICE_(?:IN|OUT)_[A-Z_]+)", read(raw, "dumpsys_audio_policy")
                                 + read(raw, "dumpsys_audio_flinger"))))
    L.append("- Dispositivos de audio mencionados: " + (", ".join(devs) if devs else "—"))

    L += ["", "## Comandos sin resultado útil", ""]
    failed = [p.stem for p in sorted(raw.glob("*.txt"))
              if looks_failed(p.read_text(encoding="utf-8", errors="replace")[:400])]
    L += [f"- {f}" for f in failed] or ["- ninguno"]

    L += ["", "## Próximos pasos sugeridos", "",
          "1. Copiar a INVENTORY.md los valores de identidad, kernel, RAM y particiones (etiqueta V-UNIDAD).",
          "2. Buscar firmware solo si coincide con `ro.product.device` + fingerprint de arriba.",
          "3. Revisar `raw/dumpsys_audio_*.txt` para la ruta de la entrada AV.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1])
    (d / "SUMMARY.md").write_text(build(d), encoding="utf-8")
    print(f"SUMMARY.md regenerado en {d} (el hash en MANIFEST.json ya no coincidirá).")
