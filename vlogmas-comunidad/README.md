# Tambor Media · «Vlogmas no es para hacerte viral, es para construir comunidad»

Video animado en estilo cartoon 2D, formato 9:16 (1080×1920, 30 fps, 28,6 s, con voz en off), para TikTok y Reels. Usa las ilustraciones de Britzy sin cambiarlas: el rig de la intro, la pose de paz y el saludo de frente.

| Escena | Tiempo | Qué pasa |
|---|---|---|
| 1 · El trend | 0–3,6 s | Gancho con impacto: «LO QUE ESTÁ EN TENDENCIA: VLOGMAS». Britzy sube con el celular, entre luces, esferas y regalos. La cámara entra al celular. |
| 2 · El mito | 3,6–9 s | Vistas, me gusta y seguidores suben sin parar. Glitch, los números se caen y baja el letrero «¿Y SI TE DIGO QUE VLOGMAS NO ES PARA HACERTE VIRAL?». |
| 3 · Comunidad | 9–13,4 s | Ambiente cálido. Personitas conectadas a su celular con hilos dorados, corazones y comentarios. «VLOGMAS ES PARA CONSTRUIR COMUNIDAD». |
| 4 · 5 seguidores | 13,4–17,9 s | «+5 seguidores nuevos». Britzy celebra con confeti junto a cinco tarjetas de personas reales que comentan, comparten y la esperan. |
| 5 · Mensaje final | 17,9–23,6 s | Árbol luminoso. Britzy saluda a cámara: «NO BUSQUES SOLAMENTE VIEWS» (VIEWS se tacha), luego «CONSTRUYE UNA COMUNIDAD QUE QUIERA QUEDARSE». Cierra con el logo de Tambor Media y «¡Feliz Vlogmas!». |

## Regenerar

Las imágenes (assets/) no están en el repositorio. Se copian de `vlogmas-intro/assets/cut/` (rig-*, pose-saludo-*, regalos-pastel, esferas, arbol), junto con la pose de paz, `tambor-logo.png` y `paper.jpg`.

Voz en off: `lines.json` → `vo/` con Kokoro (voz `ef_dora`, comprobada con Whisper). La animación va más lenta en algunos tramos para darle espacio a la voz; el mapa `WARP` es el mismo en `src/index.html` y `src/audio.py`.

```bash
python3 src/voz.py CARPETA_MODELOS   # vo/v1..v8.wav (kokoro-v1.0.onnx + voices-v1.0.bin)
python3 src/audio.py                 # assets/audio.wav (voz + música + efectos, ≈ -14 LUFS)
python3 src/audio.py --sin-voz       # assets/audio-sin-voz.wav (para grabar tu voz en CapCut; guion en GUION.md)
node src/render.js                   # frames/ (858 jpg)
ffmpeg -framerate 30 -i frames/f%04d.jpg -i assets/audio.wav -c:v libx264 -crf 17 -pix_fmt yuv420p \
       -c:a aac -b:a 192k -shortest -movflags +faststart tambor-vlogmas-comunidad-voz.mp4
```

Para revisar cuadros sueltos: `node src/render.js --stills 1.2,7.6,11.5`. Vista previa en vivo: abre `src/index.html` con un servidor local.
