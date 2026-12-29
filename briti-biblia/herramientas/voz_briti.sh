#!/bin/sh
# Convierte una grabación limpia en la voz de Briti: sube el tono sin efecto «ardilla»,
# aclara la dicción, suaviza las eses y normaliza a -16 LUFS.
# Uso: sh voz_briti.sh entrada.wav salida.wav [semitonos]   (por defecto 3; probar entre 2 y 4)
set -eu
[ $# -ge 2 ] || { sed -n '2,4p' "$0"; exit 1; }
ST="${3:-3}"
P=$(awk "BEGIN{printf \"%.5f\", 2^($ST/12)}")   # tono final
F=$(awk "BEGIN{printf \"%.5f\", 2^(1/12)}")     # solo 1 semitono mueve también el timbre
Q=$(awk "BEGIN{printf \"%.5f\", $P/$F}")        # el resto conserva los formantes
ffmpeg -y -hide_banner -loglevel error -i "$1" -af "\
highpass=f=100,afftdn=nf=-28,\
rubberband=pitch=$Q:formant=preserved:pitchq=quality,\
rubberband=pitch=$F:formant=shifted:pitchq=quality,\
equalizer=f=300:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1:g=2,deesser=i=0.3,\
acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,\
loudnorm=I=-16:TP=-1.5:LRA=9" -ar 48000 -ac 1 "$2"
echo "Lista: $2 (+$ST semitonos)"
