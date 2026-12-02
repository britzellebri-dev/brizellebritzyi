# Survival Bistro Bar · Food Cinematic Reel (v2, ffmpeg)

Versión 2, hecha según el brief «Food Cinematic Reel | ASMR gastronómico». Vertical 1080×1920, 30 fps, 27,3 s, −14 LUFS. Script: `build2.py`; música: `music2.py`.

- `entregas/Survival_FoodReel_Textos_9x16.mp4`: cierre «SURVIVAL BISTRO BAR · *Una experiencia que se disfruta*».
- `entregas/Survival_FoodReel_Limpia_9x16.mp4`: sin textos.

| Tramo | Tomas | Sonido |
|---|---|---|
| 0–2,8 s · gancho | Freidora en cámara lenta (IMG_9195) → tostones cayendo al bowl (IMG_9197) | propio |
| 2,8–7,8 s · preparación y fuego | Tostones salteados (IMG_9199), tortillas (IMG_9205), chef con la sartén (IMG_4235), sartenes al fuego (IMG_4241), queso sobre la carne en cámara lenta (IMG_4261) | propio; las sartenes vienen sin sonido y el queso tiene voces, así que esas dos van solo con música |
| 7,8–14,0 s · salsas y detalles | Salsa sobre croquetas (copy_739B…), crema de ajo sobre el lomo (IMG_9254), hielo (IMG_6753), batida de chocolate en cámara lenta (IMG_6754), cóctel en capas (IMG_4185) | propio en la barra; las dos salsas van solo con música (una viene muda y la otra tiene voces) |
| 14,0–19,4 s · emplatado | Ensalada con guantes (IMG_9235), emplatado desde la sartén (IMG_4256), pargo con ensalada (IMG_9232), cuchillo cortando (IMG_6811) | propio, salvo la sartén (voces) |
| 19,4–27,3 s · hero y cierre | Waffle con pollo en cámara lenta (IMG_4305), plato frente al logo (IMG_4314), letrero neón (IMG_6826) | propio en el waffle; el resto, música |

Regla de sonido de esta versión: **cada toma lleva solo su sonido original**. Nada se presta de otra toma. `auditoria-audio.json` tiene el análisis de los 161 clips (nivel y voces detectadas con Whisper), que se usó para decidir qué tomas tenían ASMR limpio. Cadena de audio por toma: filtro de graves, reducción de ruido suave, EQ (−2 dB a 250 Hz, +3 dB a 4,5 kHz para el crujiente), compresión 3:1 y nivelado. La música (piano en arpegios, pad y pulso suave, sintetizados sin licencias) baja automáticamente cuando suena la comida.

---

# Versión 1 · Un día en la cocina (ffmpeg)

Reel vertical 1080×1920, 30 fps, 22,8 s, en el estilo del video de referencia: cortes rápidos de ~1 s, la cocina en plena faena (comandas → freidora → parrilla → emplatado → barra → servicio), gradación oscura y cálida, sonidos reales de la cocina al frente y música suave debajo. Cierra con el letrero neón de Survival.

Entregas en `entregas/` (−14 LUFS, pico −1,5 dB):
- `Survival_Cocina_Textos_9x16.mp4`: con el gancho «Un día en la cocina *de Survival*» y el cierre «*Te esperamos* · SURVIVAL BISTRO BAR».
- `Survival_Cocina_Limpia_9x16.mp4`: el mismo corte sin textos.

## Tomas

| # | Pantalla | Clip | Qué se ve | Sonido |
|---|---|---|---|---|
| 1 | 0,0–1,2 | IMG_9194 | Comanda en la ventana de la cocina | original |
| 2 | 1,2–1,8 | IMG_4270 | Tickets colgados | ambiente de cocina (IMG_9194) |
| 3 | 1,8–3,0 | IMG_9195 | Freidora, cámara lenta | original (fritura) |
| 4 | 3,0–4,2 | IMG_9197 | Tostones al bowl | original |
| 5 | 4,2–5,4 | IMG_4245 | Parrilla | fritura (IMG_9195) |
| 6 | 5,4–6,0 | IMG_4241 | Sartenes al fuego | fritura (IMG_9195) |
| 7 | 6,0–7,2 | IMG_4261 | Queso sobre la carne | fritura (IMG_9195) |
| 8 | 7,2–7,8 | IMG_9205 | Tortillas en la plancha | original |
| 9 | 7,8–9,0 | IMG_4256 | Emplatado desde la sartén | fritura (IMG_9195) |
| 10 | 9,0–10,2 | copy_739B9617… | Salsa sobre las croquetas | ambiente de cocina |
| 11 | 10,2–11,4 | IMG_9254 | Salsa sobre el pollo | cocina (IMG_9199) |
| 12 | 11,4–12,6 | IMG_4268 | Sopa | ambiente de cocina |
| 13 | 12,6–13,8 | IMG_6753 | Hielo en la barra | original |
| 14 | 13,8–15,0 | IMG_6754 | Batida de chocolate, cámara lenta | original |
| 15 | 15,0–16,2 | IMG_4186 | Cóctel en capas | hielo y vertido (IMG_4183) |
| 16 | 16,2–17,4 | IMG_4299 | Servicio a la mesa | ambiente de cocina |
| 17 | 17,4–19,2 | IMG_4314 | Plato frente al logo | original |
| 18 | 19,2–22,8 | IMG_6826 | Letrero neón, cierre | solo música |

Cuando el clip original tenía voces (el cocinero explicando, clientes hablando) o venía mudo, se usó sonido real de otro clip de la misma sesión sin voces (freidora, cocina, hielo), siempre acorde con lo que se ve.

## Música

`music.py` sintetiza un beat oscuro y cálido (100 BPM, La menor), sin licencias de por medio, mezclado unos 14 dB por debajo del ASMR. Al subirlo a Instagram o TikTok se puede añadir encima un audio trending a volumen bajo (1–5 %) desde la app, para tener el alcance del sonido en tendencia.

## Voz en off de Bri (pendiente)

Este corte va sin voz. Guion opcional, con pausas para que se oiga la cocina:

| Tiempo | Frase |
|---|---|
| 0,0–1,8 | «Entra una orden en Survival…» |
| 1,8–6,0 | *(pausa: freidora y parrilla)* |
| 6,0–9,0 | «Aquí todo se hace al momento.» |
| 9,0–12,6 | *(pausa: salsas y sopa)* |
| 12,6–16,2 | «Y en la barra, lo dulce y lo frío.» |
| 16,2–19,2 | «Directo a tu mesa.» |
| 19,2–22,8 | «Te esperamos en Survival Bistro Bar.» |

## Regenerar

Los clips originales (4K HEVC del iPhone) están en la carpeta de Drive del cliente; `build.py` los lee desde `../raw/` y las fuentes Poppins y Playfair Display desde `../fonts/`. Luego: `python3 build.py`.
