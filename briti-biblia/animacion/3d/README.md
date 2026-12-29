# Briti en 3D hecha con código

Prueba de estilo «juguete 3D», sin IA de video ni costo por generación. `briti_hola_3d.mp4` dura 7.6 s.

- `briti.js`: el personaje articulado, la cara dibujada y el bosque. Se reutiliza en todos los episodios.
- `hola.html`: la actuación y la cámara de esta escena, según el tiempo.
- `boca.json`: apertura de la boca, medida del volumen de `voz_hola.wav`.
- `render.cjs`: saca los cuadros con Chromium (`playwright`). Necesita `npm i three@0.170`.
- `montar_hola.py`: añade voz, música original y subtítulos.

    node render.cjs hola.html RUTA/node_modules/three imagen.mp4 7.6 810 1440 30
    ffmpeg -i imagen.mp4 -vf scale=1080:1920:flags=lanczos imagen_1080.mp4
    python3 montar_hola.py imagen_1080.mp4 voz_hola.wav briti_hola_3d.mp4
