#!/usr/bin/env python3
"""Calcula o verifica SHA-256 de todos los archivos bajo una carpeta.

Uso:
  python3 hash_tree.py firmware/original --write firmware/checksums/original.sha256
  python3 hash_tree.py firmware/original --verify firmware/checksums/original.sha256

Formato compatible con `sha256sum -c` (rutas relativas a la carpeta).
"""

import argparse
import hashlib
import sys
from pathlib import Path


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): sha256_file(p)
            for p in sorted(root.rglob("*")) if p.is_file() and p.name != ".gitkeep"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write")
    g.add_argument("--verify")
    a = ap.parse_args()
    root = Path(a.root)
    cur = collect(root)
    if a.write:
        Path(a.write).parent.mkdir(parents=True, exist_ok=True)
        Path(a.write).write_text("".join(f"{h}  {n}\n" for n, h in cur.items()), encoding="utf-8")
        print(f"{len(cur)} hashes escritos en {a.write}")
        return 0
    ref = {}
    for line in Path(a.verify).read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, n = line.split(None, 1)
            ref[n.strip()] = h
    bad = 0
    for n, h in ref.items():
        if n not in cur:
            print(f"FALTA    {n}"); bad += 1
        elif cur[n] != h:
            print(f"DISTINTO {n}"); bad += 1
    for n in cur.keys() - ref.keys():
        print(f"NUEVO    {n}"); bad += 1
    print(f"{len(ref)} referencias, {bad} problemas.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
