#!/usr/bin/env python3
"""Respaldo de particiones por tramos, reanudable y verificado. SOLO LECTURA en el dispositivo.

Requiere root funcional (su). El su de KingRoot exige terminal (pty), que corrompe binarios;
por eso cada bloque se copia como root a un archivo temporal en RAM (/dev, tmpfs), se calcula
su SHA-256 en el dispositivo, se baja con `adb exec-out cat` (sin pty), se compara y se borra.
Nunca se escribe en la eMMC.
Se puede cortar y volver a correr: continúa donde quedó (estado en <out>/_state.json).

Uso:
  python3 backup_partitions.py --adb ADB --serial IP:5555 --out firmware/original/AAAAMMDD \
         [--only boot,misc] [--budget 150] [--chunk 64]
Al terminar todo escribe SHA256SUMS (formato sha256sum -c).
"""
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path

BYNAME = "/dev/block/platform/mstar_mci.0/by-name"
BB = "/system/xbin/busybox_xm"
MB = 1 << 20


def sh(adb, serial, cmd, binary=False, timeout=120):
    p = subprocess.run([adb, "-s", serial, "exec-out", cmd], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=timeout)
    return p.stdout if binary else p.stdout.decode(errors="replace")


TMP = "/dev/mitvlab_chunk.bin"


def su(adb, serial, cmd, timeout=170):
    """Ejecuta como root vía adb shell (pty). Devuelve texto sin \\r."""
    p = subprocess.run([adb, "-s", serial, "shell", f"su -c '{cmd}'"], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, timeout=timeout)
    return p.stdout.decode(errors="replace").replace("\r", "")


def list_parts(adb, serial):
    out = su(adb, serial, f"ls -l {BYNAME}/")
    parts = {}
    for line in out.splitlines():
        if "->" in line:
            name, dev = line.split()[-3], line.split()[-1]
            blk = dev.rsplit("/", 1)[-1]
            size = int(sh(adb, serial, f"cat /sys/class/block/{blk}/size").strip()) * 512
            parts[name] = {"dev": dev, "size": size}
    return parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adb", default="adb")
    ap.add_argument("--serial", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only")
    ap.add_argument("--budget", type=float, default=150, help="segundos por ejecución")
    ap.add_argument("--chunk", type=int, default=32, help="MB por bloque (RAM temporal)")
    a = ap.parse_args()
    t0 = time.monotonic()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    st_path = out / "_state.json"
    st = json.loads(st_path.read_text()) if st_path.exists() else {}
    if "parts" not in st:
        st["parts"] = list_parts(a.adb, a.serial)
        st["done"] = {}
        st["created"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        st_path.write_text(json.dumps(st, indent=1))
    names = sorted(st["parts"], key=lambda n: st["parts"][n]["size"])
    if a.only:
        names = [n for n in names if n in a.only.split(",")]
    for name in names:
        info = st["parts"][name]
        f = out / f"{name}.img"
        size = info["size"]
        while True:
            have = f.stat().st_size if f.exists() else 0
            if have >= size:
                break
            if time.monotonic() - t0 > a.budget:
                st_path.write_text(json.dumps(st, indent=1))
                print(f"PAUSA en {name}: {have // MB}/{size // MB} MB. Vuelve a ejecutar para continuar.")
                return 2
            if have % MB:
                sys.exit(f"{name}: tamaño parcial no alineado, borra {f} y reintenta")
            skip = have // MB
            count = min(a.chunk, (size - have + MB - 1) // MB)
            dd = f"dd if={info['dev']} of={TMP} bs=1048576 skip={skip} count={count} 2>/dev/null"
            want = min(count * MB, size - have)
            r = su(a.adb, a.serial, f"{dd}; chmod 644 {TMP}; {BB} head -c {want} {TMP} | {BB} sha256sum")
            remote = r.split()[0] if r.split() else ""
            data = sh(a.adb, a.serial, f"cat {TMP}", binary=True, timeout=170)[:want]
            su(a.adb, a.serial, f"rm -f {TMP}")
            local = hashlib.sha256(data).hexdigest()
            if remote != local or len(data) != want:
                print(f"{name}: bloque {skip} no coincide ({len(data)} B), reintento")
                continue
            with f.open("ab") as fh:
                fh.write(data)
        if name not in st["done"]:
            h = hashlib.sha256(f.read_bytes()).hexdigest()
            st["done"][name] = h
            st_path.write_text(json.dumps(st, indent=1))
            print(f"OK {name} {size // MB} MB {h[:16]}")
    pend = [n for n in st["parts"] if n not in st["done"]]
    if pend:
        print("Pendientes:", ", ".join(pend)); return 2
    (out / "SHA256SUMS").write_text("".join(f"{h}  {n}.img\n" for n, h in sorted(st["done"].items())))
    print("RESPALDO COMPLETO. SHA256SUMS escrito.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
