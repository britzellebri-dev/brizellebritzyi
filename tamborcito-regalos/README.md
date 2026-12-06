# Regalos de menos de $20 · Tamborcito (Claude Animation Base)

Corto animado pintado a mano, vertical 1080×1920, 24 fps, **60 s**, voz en español con subtítulos y cierre de **Tambor Media**.
Protagonista: **Tamborcito**, el tambor que habla, con el mismo estilo que `../tamborcito-que-publicar/`.

| Tiempo | Qué pasa | Voz |
|---|---|---|
| 0–7,6 s | Caja de regalo vacía; abre la cartera y sale una polilla; bombilla | «¿Tienes que dar un regalo y el presupuesto no da? No te preocupes: aquí van ideas de menos de veinte dólares.» |
| 7,6–25,4 s | **Para ella** (mundo rosa, lazo): vela aromática $10, taza con su nombre o foto $12, set de mascarillas $8, plantita $6. Cada regalo cae al pedestal, sale su precio y sube a la repisa | «Primero, para ella…» |
| 25,4–43,2 s | **Para él** (mundo azul, pajarita): calcetines divertidos $8, termo $15, kit de barba $15, llavero de cuero con iniciales $10 | «Ahora, para él…» |
| 43,2–52,6 s | El truco: un lápiz escribe una carta con un corazón; el sobre cae sobre la caja (ahora cerrada) y salen corazones | «Y el truco final: acompáñalo con una carta escrita a mano. No cuesta nada, y es lo que más se guarda.» |
| 52,6–60 s | Cierre Tambor Media: logo, «Regalos que enamoran / por menos de $20», «Guárdalo y síguenos*» | «Guarda este video para tu próxima compra, y síguenos en Tambor Media.» |

Los precios son orientativos.

## Archivos

- `TamborMedia_Regalos-menos-de-20_9x16.mp4` (con subtítulos) y `TamborMedia_Regalos-menos-de-20_Limpia_9x16.mp4`. Volumen −14 LUFS.
- `STORYBOARD.md`, `src/scenes/regalos.js`, `src/config.js`. Logo: `assets/tambor-logo.png`.
- Voz: `lines.json` → `vo/` (Kokoro `ef_dora`, comprobada con Whisper); `timing.json` dice cuándo entra cada frase.
- Subtítulos: `subs.py` genera `subtitulos.ass` / `subtitulos_es.srt` desde `vo/words.json`. Sonido: `mix.py`.

## Regenerar

1. Kit Claude Animation Base con el parche vertical (`../agua-animacion/kit-cambios/core-vertical.patch`); en `studio.html` las fuentes `PoppinsSB` y `PlayfairIt` como `@font-face`, `<img id="brandlogo" src="assets/tambor-logo.png">` y `src/scenes/regalos.js`; en `core.js`, `drawLetters` dibuja `img` (igual que `../tamborcito-que-publicar/`).
2. `node render.mjs --soft-gl --frames --workers=4` (~40 min sin GPU).
3. `python3 subs.py` y `LIB=<lemo-opuscar> python3 mix.py` → `out/mix.wav`.
4. ffmpeg: `-framerate 24 -i out/frames/f%05d.jpg -i out/mix.wav`, filtro `subtitles=subtitulos.ass:fontsdir=fonts`, `loudnorm=I=-14:TP=-1.5`.
