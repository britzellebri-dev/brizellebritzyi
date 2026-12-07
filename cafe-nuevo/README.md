# Café nuevo · Pa'Llevar Coffee Shop, Aguada (Reel 20 s)

Reel vertical 1080×1920, 30 fps, exactamente 20 s, −14 LUFS. Material: carpeta de Drive «Cafe nuevo» (10 videos de iPhone en 4K a 60 fps y 3 fotos HEIC).

Entregas en `entregas/`:
- `PaLlevar_CafeNuevo_Textos_9x16.mp4`: con subtítulos.
- `PaLlevar_CafeNuevo_Limpia_9x16.mp4`: sin textos, para reutilizar.

## Guion visual

| Tiempo | Toma | Texto en pantalla | Efecto |
|---|---|---|---|
| 0–3 s | Taza en la mano dentro del carro (IMG_7581), cámara lenta | *creo que acabo de encontrar* / **mi nuevo spot favorito de café ☕** | acercamiento lento |
| 3–7 s | Camino (IMG_7375, acelerado) · llegada al local · letrero SERVI CARRO (IMG_7378) · ventanilla (IMG_7575) | *está en Aguada y tiene* / **servicarro 🚗** | destello de luz + whoosh, cortes al ritmo |
| 7–13 s | Máquinas de espresso y bebida en la ventanilla (IMG_7576) · menú LATTE (IMG_7573) · foto del menú NUEVO (IMG_7578) · cartel Coco Parrandero (IMG_7574) | *lattes, frappés* / **y batidas ☕** → *y algo nuevo* / **de temporada ✨** | destello + whoosh, obturador en la foto |
| 13–17 s | Ventanilla «Recién horneados» (IMG_7572) · menú Pa' Picar y Refreshers (IMG_7576) · foto de la vitrina con la lista «New» (IMG_7577) | *recién horneados* / **pa' picar 🤤** | destello + whoosh, obturador en la foto |
| 17–20 s | Salida junto al letrero SALIDA bajo el cielo de la tarde (IMG_7580) | ***Definitivamente, vuelvo. 🤎*** · 📍 PA'LLEVAR COFFEE SHOP · AGUADA | campanita suave, fundido a negro |

Todos los textos salen de lo que se ve en los videos: los letreros de SERVI CARRO, LATTE, NUEVO, FROZEN COFFEE & BATIDAS, «Recién horneados» y PA' PICAR, y el nombre Pa'Llevar Coffee Shop que aparece en los letreros. Que está en Aguada lo indicó Bri.

## Audio
- Los clips no tienen voz ni sonidos de preparación de café, solo el ruido del carro y del servicarro, así que no había ASMR para destacar. Ese ambiente original se conserva por debajo, filtrado y bajito.
- Música: un lo-fi acogedor original a 120 bpm, generado con código (`render_audio.py`). No tiene derechos de terceros, y todos los cortes caen en su ritmo. Si prefieres un audio trending, súbelo en Instagram o TikTok con la versión Limpia o encima de esta a volumen bajo.
- Efectos de sonido: whoosh en las 4 transiciones con destello, obturador en las 2 fotos, un «pop» suave al aparecer cada texto y una campanita en la frase final.

## Color y efectos
Color cálido y natural (temperatura más cálida en los clips nublados), contraste suave con negros levantados, viñeta sutil y grano de película. Los acercamientos son lentos y con easing, hay cámara lenta en la taza y en la salida, el camino va acelerado y las transiciones son destellos de luz cálida.

## Voz en off (falta grabarla)
Graba estas frases en notas de voz, en un cuarto pequeño, con el teléfono a un palmo de la boca y en tono de hablarle a una amiga:

| Tiempo | Frase |
|---|---|
| 0,2–2,8 s | «Creo que acabo de encontrar mi nuevo spot favorito de café.» |
| 3,3–5,8 s | «Está en Aguada, y lo mejor: tiene servicarro.» |
| 7,3–10,0 s | «Lattes, frappés, batidas…» |
| 10,6–12,6 s | «y cosas nuevas de temporada.» |
| 13,3–15,5 s | «Y cositas recién horneadas pa' picar.» |
| 17,4–19,5 s | «Definitivamente, vuelvo.» |

Cuando la envíes, se limpia, se sincroniza y se baja la música mientras hablas.

## Cómo regenerar
```
python3 render_video.py RAW_DIR WORK_DIR   # RAW_DIR: los .MOV y las fotos pasadas a IMG_7577/7578/7579.jpg
python3 render_audio.py RAW_DIR WORK_DIR
```
Tomas, tiempos y textos están en `edl.py`. Los videos originales no se suben al repositorio.
