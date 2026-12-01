#!/bin/sh
# Final edit: animated frames (Claude Animation Base) + titles/subtitles (titulos.ass) + soundtrack at -14 LUFS.
#   FRAMES=<ClaudeAnimationBase>/out/frames  sh montaje.sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE"
F=${FRAMES:-/home/user/ClaudeAnimationBase/out/frames}
OUT=TamborMedia_10-regalos-para-hombres_9x16.mp4; CLEAN=TamborMedia_10-regalos-para-hombres_Limpia_9x16.mp4
A=out/mix.wav
M=$(ffmpeg -hide_banner -nostats -i $A -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
LN="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000"
ffmpeg -hide_banner -loglevel error -y -framerate 24 -i "$F/f%05d.jpg" -i $A -filter_complex "[0:v]subtitles=titulos.ass:fontsdir=fonts,format=yuv420p[v];[1:a]$LN[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -r 24 -c:a aac -b:a 192k -movflags +faststart -shortest $OUT
ffmpeg -hide_banner -loglevel error -y -framerate 24 -i "$F/f%05d.jpg" -i $A -filter_complex "[0:v]format=yuv420p[v];[1:a]$LN[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -r 24 -c:a aac -b:a 192k -movflags +faststart -shortest $CLEAN
echo "listo: $OUT"
