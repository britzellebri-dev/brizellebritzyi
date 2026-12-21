#!/bin/sh
# Montaje final: imagen 4K (edit.py) + sonido (mix.py) a -14 LUFS, H.264 High 5.1 + AAC.
#   CLIPS=<carpeta con los clips originales> SRC=<borrador .mov (voz)> sh montaje.sh [--solo-audio]
set -e
cd "$(dirname "$0")"
[ "$1" = "--solo-audio" ] || { RES=2160 python3 edit.py && RES=2160 python3 edit.py --limpia; }
python3 mix.py
A=out/mix.wav
M=$(ffmpeg -hide_banner -nostats -i $A -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000"
for v in "picture:Terreno-Aguada_4K_9x16" "picture_limpia:Terreno-Aguada_Limpia_4K_9x16"; do
  ffmpeg -hide_banner -loglevel error -y -i out/${v%%:*}.mp4 -i $A -filter_complex "[1:a]$LN[a]" -map 0:v -map "[a]" \
    -c:v libx264 -preset slow -crf 16 -maxrate 60M -bufsize 120M -profile:v high -level 5.1 -pix_fmt yuv420p -r 30 \
    -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest ${v##*:}.mp4
done
echo listo
