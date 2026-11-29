# Tambor Media · Crea contenido que atraiga clientes (HyperFrames)

Motion graphics vertical 1080×1920, 30 fps, **30 s**, sin voz, con música instrumental original y efectos de sonido sincronizados. −15,6 LUFS integrados, pico −1,4 dBTP.
Basado en la grabación de pantalla de la carpeta de Drive (Reel «Cómo crear contenido para atraer más clientes · Capítulo 1»); los textos salen de lo que se dice y se muestra en ese vídeo (transcrito con Whisper), sin datos añadidos.

| Tiempo | Escena | Qué se anima |
|---|---|---|
| 0–2,5 s | **Hook** · «Crea contenido que atraiga *clientes.*» | Un imán aparece y atrae a cinco personas, que se vuelven doradas |
| 2,5–8,5 s | **Regla 01** · «No valen: fotos, flyers ni vídeos de 7 segundos» → «Habla *a cámara.* Así generas confianza» | Tres tarjetas caen, se tachan y se desploman; entra un visor de cámara con REC parpadeando y ondas de voz (las del logo) |
| 8,5–11 s | «Tu audiencia = *tus clientes* potenciales» | Una fila de personas, el signo = y su copia en dorado |
| 11–17,5 s | **Regla 02** · «La estructura de un *vídeo*» | Barra HOOK · BODY · CTA con cabezal de reproducción; después el BODY cambia de forma: Lineal, Lista (1·2·3) y Comparación (A·B) |
| 17,5–21 s | **Regla 03 · El hook** · «Se queda… *o lo salta.*» | Cronómetro de 3 s, «Triggers psicológicos» y tres comprobaciones: ¿qué va a obtener?, ¿le genera curiosidad?, ¿es para él o ella? |
| 21–25,5 s | **Por último** · «No publiques *por publicar.*» → «Tus redes son tu *negocio online.*» → «Cada contenido, un *imán de clientes.*» | Publicaciones caen desordenadas en una caja «AL AZAR», salen y se ordenan en un escaparate con toldo; un imán atrae clientes |
| 25,5–30 s | **Cierre** · logo Tambor Media, «Publica pensando en lo que verá *tu cliente.*», «¿Dudas? Escríbenos en comentarios.» | Golpe de tambor: el logo late tres veces y salen ondas |

**Identidad:** crema `#F6F1E8`, tinta `#171513`, dorado del logo `#B08D4E` (y `#8C6D35` para texto dorado, para que tenga contraste), arena `#E7D5B6`; Poppins SemiBold + Playfair Display Italic (como en los otros vídeos de Tambor Media); anillos concéntricos del tambor de fondo en todas las escenas.

## Archivos
- `TamborMedia_Contenido-que-atrae-clientes_9x16.mp4`: el vídeo final.
- `tools/gen.py`: genera `index.html` y `compositions/*.html` (escenas, tiempos y efectos de sonido). Si editas una escena a mano en Studio, no lo vuelvas a ejecutar.
- `tools/music.py` → `assets/music.wav`: música original hecha con código (120 BPM, La menor, Am–F–C–G). Los cortes de escena caen en tiempos del compás.
- `assets/sfx/`: efectos del paquete de HyperFrames (créditos en `assets/sfx/CREDITS.md`). `assets/tambor-logo.png`, `assets/fonts/`.

## Regenerar
```bash
python3 tools/music.py assets/music.wav
python3 tools/gen.py
npx hyperframes check
npx hyperframes render -q delivery -o raw.mp4
ffmpeg -i raw.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -movflags +faststart TamborMedia_Contenido-que-atrae-clientes_9x16.mp4
```

## Notas de revisión
- `check`: 0 errores de lint. Avisos que quedan: el texto del cierre roza el borde derecho que TikTok reserva (va centrado bajo el logo; en Reels está dentro) y «un imán de clientes» se ve ~1 s, poco más de lo justo. El runtime marca «tu cliente.» como tapado en el cierre: es un falso positivo, se ve en el render.
- El audio se comprobó midiéndolo (sonoridad y picos), no escuchándolo.
