#!/bin/sh
# Montaje final: imagen (edit.py) + sonido (mix.py) a -14 LUFS, H.264 + AAC.   SRC=<original.mov> sh montaje.sh
set -e
cd "$(dirname "$0")"
[ "$1" = "--solo-audio" ] || { python3 edit.py && python3 edit.py --limpia; }
python3 mix.py
A=out/mix.wav
M=$(ffmpeg -hide_banner -nostats -i $A -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000"
for v in "picture:TamborMedia_Terreno-Aguada_9x16" "picture_limpia:TamborMedia_Terreno-Aguada_Limpia_9x16"; do
  ffmpeg -hide_banner -loglevel error -y -i out/${v%%:*}.mp4 -i $A -filter_complex "[1:a]$LN[a]" -map 0:v -map "[a]" \
    -c:v libx264 -preset slow -crf 19 -maxrate 14M -bufsize 28M -profile:v high -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest ${v##*:}.mp4
done
echo listo
