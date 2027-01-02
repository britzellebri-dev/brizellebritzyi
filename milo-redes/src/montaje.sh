#!/bin/sh
# montaje.sh <carpeta de fotogramas> : une fotogramas + sonido -> MP4 finales
set -e; cd "$(dirname "$0")/.."; F="$1"; mkdir -p out
V="scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:3:3:0.0"; Q="-c:v libx264 -preset slow -crf 17 -maxrate 14M -bufsize 20M -pix_fmt yuv420p -profile:v high -r 24 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -b:a 224k -ar 48000"
A="loudnorm=I=-14:TP=-1.2:LRA=9"
ffmpeg -y -loglevel error -framerate 24 -pattern_type glob -i "$F/p*.jpg" -i out/mezcla.wav -vf "$V,subtitles=subtitulos.ass:fontsdir=fonts" -af "$A" $Q -shortest Milo_Ep1_9x16.mp4 &
ffmpeg -y -loglevel error -framerate 24 -pattern_type glob -i "$F/p*.jpg" -i out/mezcla_sin_narrador.wav -vf "$V,subtitles=titulo.ass:fontsdir=fonts" -af "$A" $Q -shortest Milo_Ep1_SinNarrador_9x16.mp4 &
wait
