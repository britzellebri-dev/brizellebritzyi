# Noticias de marketing en 1 minuto (HyperFrames)

Versión larga de [`noticias-marketing/`](../noticias-marketing/): vertical 1080×1920, 30 fps, 60 s, las 10 noticias del carrusel del 30 de noviembre. Voz `es-DO-RamonaNeural` (edge-tts), subtítulos palabra a palabra (Whisper), música hecha en código, efectos y cierre Tambor Media. −14 LUFS.

| Tiempo | Escena |
|---|---|
| 0–7,4 s | **Hook**: «¿Un perro vestido de repartidor de pizza? Es Dogino's, de Domino's. Y no es lo más loco de la semana» |
| 7,4–11,5 s | 1/10 Goose: app de citas para hombres que funciona como red social (perfil con fotos, check-in) |
| 11,5–15,9 s | 2/10 Meta: el 37 % busca regalos de Navidad en redes (gráfico de barras) |
| 15,9–21,1 s | 3/10 LinkedIn: pestaña de monetización (patrocinios, marcas, anuncios en vídeo) |
| 21,1–25 s | 4/10 TikTok: Navidad rosa +210 % (y manicuras, jerséis y pijamas en pantalla) |
| 25–31 s | 5/10 Stabilo: vuelve el boli de baloncesto de 1999 + tenis, golf y motor · «Nostalgia» |
| 31–35,8 s | 6/10 Cheetos: micrófono con forma de Cheeto, publicidad gratis en vídeos ajenos |
| 35,8–40 s | 7/10 Häagen-Dazs: helado como adornos de Navidad |
| 40–44 s | 8/10 Babybel × Anya Hindmarch: llavero de lujo de 195 € |
| 44–47,8 s | 9/10 Starbucks Japón × BEAMS: ropa inspirada en el café negro |
| 47,8–51,2 s | 10/10 The North Face: valla acolchada como su abrigo |
| 51,2–60 s | Lección «Tu marca tiene que vivir FUERA del anuncio» → logo + «Síguenos» |

Las ilustraciones son propias (sin fotos ni logotipos de las marcas).

## Regenerar
1. Voz: `tts_zh.py lines.json assets/vo` (Lemo-Opuscar) y Whisper para `assets/vo/words.json`.
2. `python3 tools/build.py` (index, subtítulos y efectos) y `python3 tools/music.py`.
3. `npx hyperframes render -q delivery -o out/raw.mp4` y `ffmpeg -i out/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5 -c:a aac -b:a 192k Noticias-marketing-1min_9x16.mp4`.
