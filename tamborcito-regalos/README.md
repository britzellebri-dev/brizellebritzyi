# 10 regalos para hombres que no fallan · Tamborcito (Claude Animation Base)

Reel animado de **Tambor Media**, vertical 1080×1920, 24 fps, 57,5 s, voz en off en español, títulos, subtítulos sincronizados palabra por palabra, música original y efectos de sonido.
Protagonista y presentador: **Tamborcito** (el mismo rig de `../tamborcito-pro/`, sin cambios: cuerpo dorado, parche beige, aros negros y baqueta).

| Tiempo | Escena | Qué pasa | Voz |
|---|---|---|---|
| 0–5,7 s | **Hook** | Le llueven cajas de regalo alrededor; mira a un lado y al otro, suda. Se gira a cámara, salta y le sale una capa: héroe | «¿Todavía no sabes qué regalarle a ese hombre? Tranquila, que Tamborcito llegó a salvarte.» |
| 5,7–10 s | Los 10 | Diez cajas numeradas aparecen una por compás; entra una gaveta polvorienta con un regalo viejo y él la cierra de golpe | «Aquí tienes diez regalos que no se van a quedar cogiendo polvo en una gaveta.» |
| 10–14,7 s | 1 · Audífonos | La caja cae, se abre; los audífonos vuelan a su cabeza y se pone a vacilar con notas | «Uno: audífonos inalámbricos. Pal que anda con música hasta en la fila del banco.» |
| 14,7–17,7 s | 2 · Perfume | El frasco hace *psst*, una nube con brillo le llega y se enamora | «Dos: perfume. Porque oler bien nunca pasa de moda.» |
| 17,7–21 s | 3 · Reloj | El reloj le cae en la mano, lo mira y se pone gafas: cool | «Tres: un reloj. Combina con todo, ¡hasta con chancletas!» |
| 21–25,35 s | 4 · Cartera | La abre orgulloso… y sale volando una polilla | «Cuatro: una cartera buena. La va a usar todos los días, aunque esté vacía.» |
| 25,35–28,35 s | 5 · Tenis | Salta dentro de los tenis y corre en el sitio | «Cinco: tenis cómodos. Porque nunca están de más.» |
| 28,35–31,9 s | 6 · Recortadora | Empieza con la barba desaliñada; la máquina pasa y le queda una barba con estilo | «Seis: recortadora de barba. Pa que el estilo esté siempre al día.» |
| 31,9–35,5 s | 7 · Bocina | La bocina late con el ritmo y él baila; «¡WEPA!» | «Siete: bocina bluetooth. Su música, pa cualquier lado. ¡Wepa!» |
| 35,5–39,15 s | 8 · Power bank | Su celular en 1 % parpadeando y él sudando; conecta el power bank y se llena | «Ocho: un power bank. Porque siempre anda con el uno por ciento.» |
| 39,15–43 s | 9 · Multiuso | La herramienta se despliega y él la levanta como un héroe | «Nueve: herramienta multiuso. Pal que todo lo quiere arreglar él mismo.» |
| 43–46,55 s | 10 · Termo | Sale con vapor; se da un sorbito y se derrite de gusto | «Y diez: un termo. Su cafecito, calientito, todo el día.» |
| 46,55–51 s | **Cierre** | Los 10 regalos aparecen en arco alrededor de él; mueve la baqueta («no es el más caro»), guiña y aprueba; confeti | «¡Y recuerda! El mejor regalo no es el más caro, es el que de verdad va a usar.» |
| 51–57,5 s | Logo | Logo de Tambor Media; Tamborcito saluda con un regalo en la mano | «Guarda este video, y envíaselo a quien todavía no sabe qué regalar.» |

En pantalla, cada regalo lleva su número (en un parche de tambor), el nombre en grande y la frase de recomendación.

## Archivos

- `TamborMedia_10-regalos-para-hombres_9x16.mp4`: el reel final con títulos y subtítulos, listo para Instagram Reels y TikTok. Volumen −14 LUFS.
- `TamborMedia_10-regalos-para-hombres_Limpia_9x16.mp4`: la misma animación con sonido, sin textos (por si quieres poner los textos en la app).
- `subtitulos_es.srt`: subtítulos para subir aparte (TikTok/YouTube).
- `src/scenes/regalos.js` (la animación), `src/config.js` (duración y tamaño), `lines.json` + `tts.py` + `vo/` (la voz), `words.py` (comprobación con Whisper y tiempos de cada palabra), `mix.py` (música y efectos), `subs.py` → `titulos.ass` (títulos y subtítulos), `montaje.sh` (montaje final).

## Regenerar

1. Kit: `git clone https://github.com/JohnHeibel/ClaudeAnimationBase`, `npm install`, aplica `../agua-animacion/kit-cambios/core-vertical.patch`. En `studio.html`: las fuentes de `fonts/` como `@font-face` (`PoppinsSB`, `PlayfairIt`), `<img id="brandlogo" src="assets/tambor-logo.png">` y el script `src/scenes/regalos.js`; en `core.js`, `drawLetters` admite `img` (dibuja el logo). Copia `src/` encima.
2. Imagen: `node render.mjs --soft-gl --frames --workers=4`.
3. Voz: `KOKORO=<carpeta con kokoro-v1.0.onnx y voices-v1.0.bin> python3 tts.py`, luego `python3 words.py`.
4. Sonido: `python3 mix.py`. Textos: `python3 subs.py`. Montaje: `sh montaje.sh`.

Créditos: kit Claude Animation Base (John Heibel, MIT); voz Kokoro (Apache 2.0); Poppins y Playfair Display (OFL, `fonts/OFL-Poppins.txt`); música y efectos sintetizados en `mix.py` (originales, sin derechos de terceros).
