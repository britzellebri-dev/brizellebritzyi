#!/bin/sh
# Final assembly: picture + mix, loudness −14 LUFS; with burned subtitles and clean.
set -e; cd "$(dirname "$0")"
A='loudnorm=I=-14:TP=-1:LRA=11'
ffmpeg -v error -y -i out/picture.mp4 -i out/mix.wav -vf "subtitles=subtitulos.ass:fontsdir=fonts" -af "$A" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest TamborMedia_No-copies-diferenciate_9x16.mp4
ffmpeg -v error -y -i out/picture.mp4 -i out/mix.wav -af "$A" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest TamborMedia_No-copies-diferenciate_Limpia_9x16.mp4
