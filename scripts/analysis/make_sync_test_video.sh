#!/usr/bin/env bash
# Genera el video de prueba A/V (destello blanco + beep 1 kHz simultáneos, 1 por segundo).
# Uso: ./make_sync_test_video.sh [salida.mp4] [offset_audio_s]
#   offset_audio_s permite crear videos con desfase conocido para validar av_sync_measure.py.
# Reproducir en el Samsung desde USB y grabar con el celular (60 fps, con audio).
set -euo pipefail
OUT="${1:-av-sync-test-60fps.mp4}"
OFF="${2:-0}"
ffmpeg -loglevel error -y \
  -f lavfi -i "color=black:s=1280x720:r=60:d=60,drawbox=c=white:t=fill:enable='lt(mod(t,1),0.1)'" \
  -f lavfi -i "aevalsrc='if(gte(t,${OFF})*lt(mod(t-${OFF},1),0.1),0.8*sin(2*PI*1000*t),0)':s=48000:d=60" \
  -c:v libx264 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 128k -shortest "$OUT"
echo "Generado: $OUT (offset de audio ${OFF}s)"
