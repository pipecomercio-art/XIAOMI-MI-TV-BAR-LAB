#!/usr/bin/env bash
# Diagnóstico solo lectura. Uso: ./run_discovery.sh IP   |   ./run_discovery.sh (USB / ya conectado)
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
PY="$(command -v python3 || command -v python)"
if [ $# -ge 1 ]; then
  exec "$PY" "$DIR/adb_discovery.py" --connect "$1" "${@:2}"
else
  exec "$PY" "$DIR/adb_discovery.py"
fi
