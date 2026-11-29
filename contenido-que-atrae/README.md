# Tambor Media · Crea contenido que atraiga clientes (HyperFrames)

Motion graphics vertical 1080×1920, 30 fps, **30 s**, con **voz en off en español** (Kokoro, voz `ef_dora`, comprobada con Whisper), música instrumental original y efectos de sonido sincronizados. −14,9 LUFS integrados, pico −1,2 dBTP.
Basado en la grabación de pantalla de la carpeta de Drive (Reel «Cómo crear contenido para atraer más clientes · Capítulo 1»); los textos salen de lo que se dice y se muestra en ese vídeo (transcrito con Whisper), sin datos añadidos.

## Voz (una frase por escena)
| Entra | Frase |
|---|---|
| 0,15 s | ¿Quieres crear contenido que atraiga clientes? |
| 2,7 s | Regla uno: no valen fotos, flyers ni vídeos de siete segundos. Habla a cámara: así generas confianza. |
| 8,75 s | Tu audiencia son tus clientes potenciales. |
| 11,4 s | Todo vídeo tiene hook, body y call to action. Y el body puede ser lineal, una lista o una comparación. |
| 17,5 s | En los primeros segundos deciden si se quedan, o lo saltan. |
| 20,9 s | No publiques por publicar. Tus redes son tu negocio online, y cada contenido, un imán de clientes. |
| 26,9 s | Publica pensando en lo que verá tu cliente. |

En `assets/vo/lines.json` algunas palabras en inglés van escritas como se pronuncian («fláyers», «juk», «col tu ákshon») para que la voz en español las diga bien.

## Escenas
Escenas: hook 0–2,6 s · regla 01 2,6–8,7 · audiencia 8,7–11,3 · estructura 11,3–17,4 · el hook 17,4–20,8 · por último 20,8–26 · cierre 26–30.

| Escena y texto en pantalla | Qué se anima |
|---|---|
| **Hook** · «Crea contenido que atraiga *clientes.*» | Un imán aparece y atrae a cinco personas, que se vuelven doradas |
| **Regla 01** · «No valen: fotos, flyers ni vídeos de 7 segundos» → «Habla *a cámara.* Así generas confianza» | Tres tarjetas caen, se tachan y se desploman; entra un visor de cámara con REC parpadeando y ondas de voz (las del logo) |
| **Audiencia** · «Tu audiencia = *tus clientes* potenciales» | Una fila de personas, el signo = y su copia en dorado |
| **Regla 02** · «La estructura de un *vídeo*» | Barra HOOK · BODY · CTA con cabezal de reproducción; después el BODY cambia de forma: Lineal, Lista (1·2·3) y Comparación (A·B) |
| **Regla 03 · El hook** · «Se queda… *o lo salta.*» | Cronómetro de 3 s, «Triggers psicológicos» y tres comprobaciones: ¿qué va a obtener?, ¿le genera curiosidad?, ¿es para él o ella? |
| **Por último** · «No publiques *por publicar.*» → «Tus redes son tu *negocio online.*» → «Cada contenido, un *imán de clientes.*» | Publicaciones caen desordenadas en una caja «AL AZAR», salen y se ordenan en un escaparate con toldo; un imán atrae clientes |
| **Cierre** · logo Tambor Media, «Publica pensando en lo que verá *tu cliente.*», «¿Dudas? Escríbenos en comentarios.» | Golpe de tambor: el logo late tres veces y salen ondas |

**Identidad:** crema `#F6F1E8`, tinta `#171513`, dorado del logo `#B08D4E` (y `#8C6D35` para texto dorado, para que tenga contraste), arena `#E7D5B6`; Poppins SemiBold + Playfair Display Italic (como en los otros vídeos de Tambor Media); anillos concéntricos del tambor de fondo en todas las escenas.

## Archivos
- `TamborMedia_Contenido-que-atrae-clientes_9x16.mp4`: el vídeo final.
- `tools/gen.py`: genera `index.html` y `compositions/*.html` (escenas, tiempos y efectos de sonido). Si editas una escena a mano en Studio, no lo vuelvas a ejecutar.
- `tools/tts.py` + `assets/vo/lines.json` → `assets/vo/v1…v7.wav`: la voz (modelos de Kokoro v1.0 de github.com/thewh1teagle/kokoro-onnx, no incluidos). El momento en que entra cada frase está en `at`.
- `tools/music.py` → `assets/music.wav`: música original hecha con código (120 BPM, La menor, Am–F–C–G).
- `assets/sfx/`: efectos del paquete de HyperFrames (créditos en `assets/sfx/CREDITS.md`). `assets/tambor-logo.png`, `assets/fonts/`.

## Regenerar
```bash
python3 -I tools/tts.py <carpeta-con-kokoro-v1.0.onnx-y-voices-v1.0.bin>
python3 tools/music.py assets/music.wav
python3 tools/gen.py
npx hyperframes check
npx hyperframes render -q delivery -o raw.mp4
ffmpeg -i raw.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 192k -movflags +faststart TamborMedia_Contenido-que-atrae-clientes_9x16.mp4
```

## Notas de revisión
- `check`: 0 errores de lint. Avisos que quedan: el texto del cierre roza el borde derecho que TikTok reserva (va centrado bajo el logo; en Reels está dentro) 
- El audio se comprobó midiéndolo (sonoridad y picos) y transcribiendo la mezcla final con Whisper (la voz se entiende sobre la música y cada frase cae en su escena), no escuchándolo.
