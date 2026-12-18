#!/usr/bin/env python3
"""Verifica la integridad de un reporte contra su MANIFEST.json.

Uso: python3 verify_report.py diagnostics/reports/CARPETA
Sale con código 0 si todo coincide, 1 si hay diferencias.
"""

import hashlib
import json
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    d = Path(sys.argv[1])
    man = json.loads((d / "MANIFEST.json").read_text(encoding="utf-8"))
    bad = 0
    for e in man["entries"]:
        p = d / e["file"]
        if not p.exists():
            print(f"FALTA     {e['file']}")
            bad += 1
            continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h != e["sha256"]:
            print(f"ALTERADO  {e['file']}")
            bad += 1
    s = d / "SUMMARY.md"
    if "summary_sha256" in man and s.exists():
        if hashlib.sha256(s.read_bytes()).hexdigest() != man["summary_sha256"]:
            print("ALTERADO  SUMMARY.md (¿regenerado?)")
            bad += 1
    print(f"{len(man['entries'])} archivos revisados, {bad} problemas.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
