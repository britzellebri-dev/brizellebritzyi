# Frida's · Reel «bizcocho y café» (15 s)

Reel vertical 1080×1920, 30 fps, **15,000 s exactos**, −14 LUFS, hecho con ffmpeg a partir de los clips del iPhone (4K 60 fps) de la carpeta de Drive **«Videos de Frida Collab»**.

Entregas en `entregas/`:
- `Fridas_Reel-Bizcocho-Cafe_Textos_9x16.mp4`: con subtítulos dinámicos y cierre «FRIDA. Otro lugar brutal por descubrir.»
- `Fridas_Reel-Bizcocho-Cafe_Limpia_9x16.mp4`: sin textos, para reutilizar.

## Corte

| Tiempo | Sección | Toma (clip @ segundo) | Texto en pantalla |
|---|---|---|---|
| 0–1,5 s | GANCHO | IMG_5449 @15,1: la cuchara entra al bizcocho, el café frío al lado (cámara lenta, zoom hacia dentro) | «Espérate…» |
| 1,5–3 s | GANCHO | IMG_5449 @7,15: el bocado sube con el cafecito detrás (cámara lenta) | «¿Tú has visto qué **BRUTAL** / se ve este **bizcocho** con ese **cafecito**?» |
| 3–6 s | EXPERIENCIA | IMG_5460: fachada con el mural · se abre la puerta · salón con el cerezo · pared de Frida's | «Y eso es solamente **el comienzo**» |
| 6–10 s | ANTOJO | IMG_5450 café sobre el posavasos (lenta) · IMG_5449 cuchara en el bizcocho (lenta) · IMG_5441 Coffee Bar · IMG_5469 el café de Frida's | «Frida es de esos lugares / que tienes que **descubrir**, / **disfrutar** / y **repetir**.» |
| 10–13 s | VIBE | IMG_5450 brindis hacia la ventana · IMG_5441 camisas y gorras · IMG_5460 el salón | «¡Qué **experiencia**!» |
| 13–15 s | CIERRE | IMG_5450 @7: el café en alto con las montañas (lenta) | «FRIDA.» / *Otro lugar brutal por descubrir.* |

Sonido: el sonido original de cada toma va al frente (cuchara, ambiente), con un beat suave a 120 bpm que entra a los 3 s (los cortes caen en la rejilla) y efectos muy discretos solo en los cambios de sección.
Color: contraste y calidez suaves, nitidez ligera y una viñeta leve, sin tocar el color real de la comida.
Textos: Poppins SemiBold blanca con las palabras clave en rosa, en el tercio superior para no tapar la comida; Playfair Display Italic en el cierre.

## Voz en off (pendiente)

Siguiendo la guía de edición, la voz no es sintética: la graba Bri (o la persona boricua que elija). Cuando llegue, se guarda como `vo/voz.wav` y se vuelve a ejecutar el script: la voz va al frente, el ASMR y la música bajan solos mientras habla.

Guion con tiempos (los subtítulos ya están sincronizados con estos tiempos):

| Empieza en | Frase | Nota |
|---|---|---|
| 0,15 s | «Espérate…» | Con sorpresa, bajito, como si acabaras de verlo |
| 1,1 s | «¿Tú has visto qué brutal se ve este bizcocho con ese cafecito?» | Rápido y con emoción; «brutal» con fuerza |
| 3,15 s | «Y eso es solamente el comienzo.» | Pausa de 1 s después: se escucha el ambiente |
| 6,1 s | «Frida es de esos lugares que tienes que descubrir, disfrutar… y repetir.» | Las tres palabras marcadas, una por toma |
| 10,8 s | «¡Qué experiencia!» | Sonriendo; después silencio hasta el final |

Grábalo de corrido en notas de voz (cuarto pequeño o clóset, teléfono a un palmo), dura unos 11 s. Si la primera palabra no empieza justo a los 0,15 s, ajusta con `VO_OFFSET`.

## Regenerar

```sh
RAW=<carpeta con IMG_5441/5449/5450/5460/5469.MOV> python3 build.py
```

- `build.py`: la lista de tomas (EDL), el color, la mezcla de sonido y las entregas. Para cambiar una toma, edita su fila en `EDL`.
- `subtitulos.ass`: los textos y sus animaciones. Fuentes en `fonts/` (OFL).
- Los clips originales no se suben al repositorio (pesan 400 MB); están en Drive.
