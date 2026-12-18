#!/usr/bin/env python3
"""Mide el desfase audio/video en una grabación de un video de prueba (destello + beep).

Uso:
  python3 av_sync_measure.py grabacion.mp4 [--refractory 0.3] [--max-pair 0.6]

Requiere ffmpeg en el PATH. Sin dependencias de Python externas.
Resultado: desfase por evento y mediana. Positivo = el audio llega DESPUÉS de la imagen.

Grabar con el celular en modo de video NORMAL a 60 fps y con audio (el modo cámara
lenta de muchos teléfonos estira o elimina el audio). Resolución ≈ ±8 ms por evento;
la mediana sobre 10+ eventos es mucho más precisa.
"""

import argparse
import array
import re
import shutil
import statistics
import subprocess
import sys

AUDIO_SR = 8000
WIN = 0.002  # ventana de envolvente: 2 ms


def video_luma(path):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an",
           "-vf", "scale=160:-2,signalstats,metadata=print:file=-", "-f", "null", "-"]
    out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    times, lum, t = [], [], None
    for line in out.stdout.decode(errors="replace").splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1))
            continue
        m = re.search(r"lavfi\.signalstats\.YAVG=([\d.]+)", line)
        if m and t is not None:
            times.append(t)
            lum.append(float(m.group(1)))
    return times, lum


def audio_env(path):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-ac", "1",
           "-ar", str(AUDIO_SR), "-f", "s16le", "-"]
    out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    a = array.array("h")
    a.frombytes(out.stdout[: len(out.stdout) // 2 * 2])
    if sys.byteorder == "big":
        a.byteswap()
    n = int(AUDIO_SR * WIN)
    env = [max(abs(x) for x in a[i:i + n]) for i in range(0, len(a) - n, n)]
    return [i * WIN for i in range(len(env))], env


def rising_edges(times, values, refractory):
    if not values:
        return []
    lo = sorted(values)[len(values) // 10]
    hi = sorted(values)[-max(1, len(values) // 100)]
    thr = lo + 0.5 * (hi - lo)
    edges, last, prev = [], -1e9, values[0]
    for t, v in zip(times, values):
        if v >= thr > prev and t - last >= refractory:
            edges.append(t)
            last = t
        prev = v
    return edges


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--refractory", type=float, default=0.3)
    ap.add_argument("--max-pair", type=float, default=0.6)
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("Falta ffmpeg en el PATH.")

    vt, vl = video_luma(a.video)
    at, ae = audio_env(a.video)
    flashes = rising_edges(vt, vl, a.refractory)
    beeps = rising_edges(at, ae, a.refractory)
    fps = (len(vt) - 1) / (vt[-1] - vt[0]) if len(vt) > 1 else 0
    print(f"Video: {len(vt)} cuadros (~{fps:.1f} fps), destellos: {len(flashes)}")
    print(f"Audio: beeps detectados: {len(beeps)}")

    offsets = []
    for f in flashes:
        near = [b - f for b in beeps if abs(b - f) <= a.max_pair]
        if near:
            offsets.append(min(near, key=abs))
    if not offsets:
        sys.exit("No se pudieron emparejar destellos con beeps. Revisa el encuadre y el volumen.")
    for i, o in enumerate(offsets, 1):
        print(f"  evento {i:2}: {o * 1000:+7.1f} ms")
    med = statistics.median(offsets) * 1000
    spread = (statistics.pstdev(offsets) * 1000) if len(offsets) > 1 else 0.0
    print(f"\nMediana: {med:+.1f} ms  (desv. {spread:.1f} ms, n={len(offsets)})")
    print("Positivo = audio atrasado respecto a la imagen.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
