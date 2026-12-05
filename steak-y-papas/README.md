# Steak y papas · Reel ASMR

Reel vertical 1080×1920, 30 fps, **26 s**, editado desde los 28 clips originales del iPhone (4K, 60 fps) de la carpeta de Drive «Steak y papas».

Entregas en `entregas/`:
- `SteakYPapas_Reel_Textos_9x16.mp4`: con textos (gancho y cierre).
- `SteakYPapas_Reel_Limpia_9x16.mp4`: sin textos.

Audio a −14,6 LUFS, pico real −1,2 dBTP.

## Estructura

| Tiempo | Parte | Toma | Qué pasa |
|---|---|---|---|
| 0,0–3,0 | HOOK | IMG_5693 | El cuchillo abre el steak en el sartén, sale vapor y se ve el rosado jugoso. Speed ramp de tiempo real a cámara lenta ×2 y push-in. |
| 3,0–4,3 | EXPECTATIVA | IMG_5682 | Papas doradas y brillantes, en cámara lenta. |
| 4,3–6,0 | EXPECTATIVA | IMG_5692 | La costra sellada de los steaks. |
| 6,0–7,7 | EXPERIENCIA | IMG_5668 | El cuchillo corta las papas (ASMR del corte). |
| 7,7–9,0 | EXPERIENCIA | IMG_5669 | Corte del pimiento rojo. |
| 9,0–10,3 | EXPERIENCIA | IMG_5689 | La mantequilla chisporrotea en el hierro. |
| 10,3–11,7 | EXPERIENCIA | IMG_5690 | La carne cae al sartén (chisporroteo fuerte). |
| 11,7–13,3 | EXPERIENCIA | IMG_5674 | Pimientos y cebolla salteándose. |
| 13,3–15,7 | EXPERIENCIA | IMG_5684 | Las papas caen sobre los vegetales, en cámara lenta ×2. |
| 15,7–17,3 | EXPERIENCIA | IMG_5685 | Salteado con la cuchara de madera. |
| 17,3–18,3 | EXPERIENCIA | IMG_5691 | Detalle de la costra. |
| 18,3–20,0 | CLÍMAX | IMG_5694 | Emplatado: las papas junto al steak. |
| 20,0–22,7 | CLÍMAX | IMG_5696 | El plato terminado, push-in lento. |
| 22,7–26,0 | CIERRE | IMG_5695 | Plano final del plato con el texto de cierre. |

Los cortes caen en corcheas de 90 BPM (1/3 s), el tempo de la base musical.

## Criterios

- **Encuadre**: cada toma se recorta sobre el 4K, así el 9:16 queda a 1080×1920 nativo y los push-in no pierden nitidez. Se dejaron fuera del cuadro la bola de nieve y el letrero navideño del fondo.
- **Color**: tonos cálidos y naturales, contraste suave en S, nitidez de textura y una viñeta muy ligera. Sin sobresaturar: la carne y las papas mantienen su color real.
- **Audio**: el protagonista es el sonido original de cada toma (cuchillo, chisporroteo, sartén, cuchara), con filtro de graves, reducción de ruido suave, nivelado entre tomas y microfundidos en cada corte. Bajo el emplatado, que se grabó casi en silencio, suena por debajo el chisporroteo real del mismo sartén (IMG_5692). No hay efectos de sonido añadidos.
- **Música**: base propia (`musica.py`: guitarra de nailon, bombo sordo y shaker a 90 BPM), unos 15 dB por debajo del ASMR. No tiene derechos de terceros. Si prefieres un audio trending, publica la versión limpia y añádelo en Instagram a volumen bajo (10–15 %).
- **Descartes**: la bola de nieve (IMG_5667), las tomas de la perilla de la estufa, las etiquetas de productos (pimentón, mantequilla, la botella), la carne cruda con la mano dentro del bol y las tomas repetidas o movidas.

## Guion de voz en off (pendiente de grabar)

El corte está listo sin voz. Si quieres añadirla, graba estas frases con pausas para que se escuche el ASMR (con notas de voz del teléfono, en un cuarto pequeño o un clóset, con el teléfono a un palmo de la boca):

| Tiempo | Frase |
|---|---|
| 0,3 s | «Mira ese punto…» |
| 3,2 s | «Papas doraditas por fuera, suaves por dentro.» |
| *6,0–11,7 s* | *(pausa: que se escuche el corte y el chisporroteo)* |
| 13,5 s | «Todo al mismo sartén, con la mantequilla.» |
| *15,7–18,3 s* | *(pausa)* |
| 20,2 s | «Y así se sirve.» |
| 23,0 s | «¿Te lo comerías?» |

Cuando llegue el audio: limpiarlo, sincronizarlo, bajar el ASMR solo mientras hablas y añadir subtítulos en la versión con textos.

## Regenerar

```sh
# los 28 .MOV originales en una carpeta (no se suben al repo: ~4 GB)
RAW=/ruta/a/los/MOV python3 build.py
```

Para cambiar tomas, entradas, velocidades o encuadres, edita `edl.json`. Los textos están en `build.py` (función `main`).
