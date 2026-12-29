# Saludo de Briti: primera prueba animada

Video vertical 1080×1920, 24 fps, 9 s. Parte de `laminas/poses/01_saludando.png`, con la mano de la referencia oficial y el Claro del Portal de fondo. Rostro, colores y accesorios salen de esas imágenes.

| Segundo | Frase | Acción |
|---|---|---|
| 0,0 | — | Entra de un salto |
| 0,9 | ¡Hola, hola, destellitos! | Saluda con la mano |
| 3,1 | Soy Briti… | Inclina la cabeza |
| 4,7 | ¿Listos para descubrir? | Se encienden las estrellas |
| 6,9 | (pausa para que el niño conteste) | Aparece el logo |

`briti_saludo_prueba-sin-voz.mp4` no lleva voz: falta la grabación. Con ella:

    sh ../herramientas/voz_briti.sh toma.wav briti.wav 3
    python3 animar_saludo.py briti.wav

La boca sigue el volumen de la grabación. Los rótulos y gestos mantienen los tiempos de la tabla, así que conviene grabar con esas pausas o ajustar `GUION` en el script.

Requiere ffmpeg y `pip install opencv-python-headless scipy pillow numpy`. Tipografía: Baloo 2 (licencia SIL OFL). Música original generada por el script.

# Briti y la estrella traviesa

`briti_estrella_sin-voz.mp4`: video vertical de 17 s para captar la atención, sin saludo. Una estrella se posa en la nariz de Briti, la persigue, la atrapa y descubre su luz.

- `estrella_original.mp4`: animación generada con IA en Canva (480×854, 15 s) a partir de las láminas oficiales.
- `montar_estrella.py`: la amplía a 1080×1920 y añade textos, logo y volumen. Con voz: `python3 montar_estrella.py voz.wav`.

| Segundo | Frase para grabar |
|---|---|
| 0,2 | ¿Qué hay en mi nariz? |
| 3,2 | ¡Ven aquí, estrellita! |
| 10,3 | ¡Te atrapé! |
