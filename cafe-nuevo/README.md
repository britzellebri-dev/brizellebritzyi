# Café nuevo · Pa'Llevar Coffee Shop, Aguada (Reel 20 s) — v3 (hook más fuerte)

Reel vertical 1080×1920, 30 fps, exactamente 20 s, ~−15 LUFS. Material: carpeta de Drive «Cafe nuevo» (10 videos de iPhone en 4K a 60 fps y 3 fotos HEIC) y la carpeta «Claude» (estilos de «Efectos de videos» y sonidos de «Efectos de sonido»).

Entregas en `entregas/`:
- `PaLlevar_CafeNuevo_Textos_9x16.mp4`: con textos, tarjeta de Notas, resaltador y stickers.
- `PaLlevar_CafeNuevo_Limpia_9x16.mp4`: sin textos (conserva las Polaroids, que son parte de la imagen).

Las dos llevan voz, música y efectos de sonido.

## Guion visual

| Tiempo | Toma | Voz | En pantalla / efecto |
|---|---|---|---|
| 0–2,5 s | Taza en la mano (IMG_7581): arranca con destello + whoosh y un *punch-in* (zoom de 1,38× que entra de golpe y sigue acercándose lento), en cámara lenta | «Si vas al gym en Aguada… guarda este café.» | **HOOK** en dos golpes con rebote y pop: *si vas al gym en Aguada…* → **guarda este café ☕** (aparece justo cuando la voz dice «guarda») |
| 2,5–5 s | Camino (acelerado) · SERVI CARRO · ventanilla | «Mi nuevo spot favorito… y tiene servicarro.» | *mi nuevo spot favorito* / **con servicarro 🚗** · destello + whoosh |
| 5–7,5 s | Máquinas de espresso + bebida · **Polaroid** del menú NUEVO | «Hay lattes, iced lattes nuevos, y frappés.» | *lattes, iced lattes* / **y frappés ☕** · Polaroid «iced lattes nuevos» + cámara |
| 7,5–9 s | Tablero FROZEN COFFEE & BATIDAS (IMG_7573) | «Pero si vienes después del gym, pide la batida de proteína.» | *¿después del gym?* / **batida de proteína** con **resaltador** en «proteína» + sticker 💪 (pop) · destello + whoosh |
| 9–12,5 s | Foto de la Batida Proteína (IMG_7579) | «Escoge tu sabor, y ponle avena o guineo.» | **Notas de iPhone** escribiéndose (sonido de teclado): Batida Proteína · 16 oz · $6 / vainilla · chocolate · choco coco / cappuccino · coco · peanut butter / cookies & cream / + avena · guineo · almond butter / leches: oat · almond · coco |
| 12,5–14 s | **Polaroid** del cartel Power Cookies (IMG_7577) | — | «power cookies» + sticker **100% veganas · gluten free** (pop) |
| 14–17 s | «Recién horneados» · Pa' Picar · Coco Parrandero | «Y cositas recién horneadas pa' picar.» | *recién horneados* / **pa' picar 🤤** · destello + whoosh |
| 17–20 s | Salida junto al letrero SALIDA | «Definitivamente, vuelvo.» | ***Definitivamente, vuelvo. 🤎*** · 📍 PA'LLEVAR COFFEE SHOP · AGUADA · ding |

Todo lo del menú sale de los carteles que se ven en las fotos: el tablero FROZEN COFFEE & BATIDAS (Batida Proteína 16 oz, precio $6.00, sabores, «Añade» y «Leches alterna»), el menú NUEVO y el cartel de Power Cookies. Que está en Aguada lo indicó Bri. El ángulo «después del gym» también es de Bri.

## Por qué este hook
Le habla directo a un público concreto (quien va al gym en Aguada), crea curiosidad (¿qué tiene este café?) y pide guardar el video, lo que favorece el alcance. Todo lo que promete se cumple en el video: la batida de proteína, el servicarro y Aguada.

## Efectos de video (estilos de la carpeta «Efectos de videos»)
De los 10 estilos del video de referencia se usan los que encajan con un café: **Polaroid Drop** (las dos fotos caen como Polaroid sobre un fondo beige), **Notas de iPhone** (la tarjeta se escribe sola con cursor), **Resaltador** (barra dorada que crece detrás de «proteína») y **Sticker Pop** (💪 y la etiqueta de las galletas aparecen con rebote). Los estilos se recrearon con código; no se copió nada del video de referencia. Además se mantienen los destellos cálidos en los cambios de sección, los acercamientos suaves, la cámara lenta, el color cálido, la viñeta y el grano.

## Audio
- **Voz IA**: Kokoro, voz `ef_dora`, en español (`vo/lines.json` → `vo/*.wav`). Bri la pidió para este video, aunque su guía dice que normalmente va su propia voz. Algunas palabras van escritas como se pronuncian («áis látes», «yim») para que la voz las diga bien. Para cambiarla por la voz de Bri, graba las mismas frases y reemplaza los `vo/*.wav`.
- **Efectos de sonido** sacados de los videos de la carpeta «Efectos de sonido»: whoosh, cámara de iPhone, pop y ding (del video «Efectos de sonido que debes conocer») y Mac Typing (del video «Efectos de Sonido parte 1»). Los de skincare (slime, squish) no se usaron porque no corresponden a nada de lo que se ve. Esos videos vienen de TikTok e Instagram, así que los recortes no se suben al repositorio. Para regenerarlos, ver abajo.
- **Música**: lo-fi original generado con código, a 120 bpm, más bajo mientras habla la voz. Para usar un audio trending, ponlo bajito en la app.
- **Ambiente original** de los clips, filtrado y bajito. Los clips no traen sonidos de preparación de café.

## Cómo regenerar
```
python3 render_video.py RAW_DIR WORK_DIR   # RAW_DIR: los .MOV y las fotos pasadas a IMG_7577/7578/7579.jpg
python3 render_audio.py RAW_DIR WORK_DIR   # necesita WORK_DIR/sfx/{whoosh,camera,pop,ding,typing}.wav
```
Recortes de efectos (archivos de la carpeta «Efectos de sonido», audio a 48 kHz):
- `SnapReels…AQNEfglg….mp4`: whoosh 0,00–1,00 s · camera 3,62–4,05 s · pop 4,97–5,32 s · ding 5,93–6,90 s
- `SnapReels…AQMDcCZU….mp4`: typing 4,55–5,50 s, con un filtro que elimina el tono de 2 kHz de fondo

Tomas, tiempos, textos y la tarjeta de Notas están en `edl.py`. Los videos originales no se suben al repositorio.

Créditos: Poppins, Playfair Display e Inter (OFL); voz Kokoro (Apache 2.0).
