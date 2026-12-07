# Mofongo · «Así se prepara un buen mofongo» (ffmpeg + Playwright)

Receta vertical 1080×1920, 30 fps, **61,5 s** (más de 1 minuto, para el programa de monetización de TikTok), a partir de un solo video original (iPhone 4K 60 fps, 59,5 s, en Drive). Letra con el estilo de Tambor Media: Poppins SemiBold, palabra clave en dorado `#C8A96A`, Playfair Display Italic de acento y el asterisco dorado.

Entregas en `entregas/`:
- `Bri_Mofongo_Textos_9x16.mp4`: con textos y efectos de sonido.
- `Bri_Mofongo_Limpia_9x16.mp4`: sin textos ni efectos de interfaz (solo música y sonidos de cocina), para reutilizar.

## Estructura

| Tiempo | Tomas | Texto |
|---|---|---|
| 0–3,6 s | La cuchara abre el mofongo (gancho, cámara lenta) | «¿Se te antoja un **mofongo**? 🤤», escrito letra a letra con sonido de teclado |
| 3,6–6 s | El plato terminado | «Así se prepara *un buen mofongo\** » |
| 6–18,9 s | Pilón: mantequilla, ajo, bacon, adobo, pimienta, plátano frito | «Todo empieza en el **pilón**» · nota «Ingredientes · pa'l mofongo» (efecto Planner de la carpeta «Efectos de videos»): cada ingrediente se marca, se resalta y se tacha en su toma |
| 18,9–30,3 s | Majado (con plano lento) | «Se maja de abajo **hacia arriba**» · «Hasta que quede **rico y blandito**» |
| 30,3–33,6 s | Pollo en la sartén | «El pollo, **doradito**» · «…y luego al **caldo criollo**» |
| 33,6–39,3 s | Sale del pilón y se forma en el plato | «Se moldea en el **pilón**» |
| 39,3–49,5 s | Se cubre con el pollo (dos tomas) | «Y se sirve con el pollo en **caldo criollo**» |
| 49,5–61,5 s | Resultado (destello + riser), cuchara en cámara lenta, cierre | «Así se prepara *un buen mofongo\** » · «**Rico y blandito** 🤤» · «¡Buen provecho! 🇵🇷» + «Sígueme para más recetas boricuas*» |

El caldo criollo no aparece en el material: solo se menciona en el texto. No aparecen el corte ni la fritura del plátano.

## Audio

El original no tiene sonido (pista en silencio).
- **Efectos: sacados de la carpeta de Drive «Claude / Efectos de sonido»** (`sfx_carpeta.py`):
  - Interfaz: teclas del gancho («Mac Typing»), whoosh en cada cambio de paso, pop al entrar cada texto, riser + foto de iPhone + impacto cinemático al revelar el plato, ding en el cierre.
  - Cocina, solo lo que se ve: pimienta molida («grind pepper»), majado («mixing w/ fork»), sartén («sizzle» + «bacon frying»), salsa al servir («pouring liquid», muy bajo).
  - Los clips de la carpeta traen un tono grave de fondo; las teclas y los sonidos de cocina llevan un filtro de graves para quitarlo.
  - Los clips no están en el repo: se descargan de Drive y se renombran `cocina.mp4`, `capcut.mp4`, `food_ads.mp4` y `basicos.mp4` (detalle en `sfx_carpeta.py`).
- Música: `musica.py`, instrumental original con sabor a plena (pandero, güiro, bajo, cuatro), 100 BPM, a volumen bajo.
- `sfx.py` es la versión anterior con efectos sintetizados (se usa si no se pasa la carpeta).
- Mezcla a −14 LUFS (aprox.).

## Regenerar

```sh
python3 render.py /ruta/original.mov <carpeta_trabajo> <carpeta_efectos>   # requiere ffmpeg, node + playwright, numpy, scipy
```

Tomas (inicio, duración, velocidad, zoom) y textos en `edicion.json`; los textos se colocan por toma, así que si cambias una duración se mueven solos.

## Guion de voz en off (opcional)

| Tiempo | Frase |
|---|---|
| 0–3,6 s | «¿Se te antoja un mofongo?» |
| 6–18,9 s | «En el pilón: mantequilla, ajo, bacon, adobo, pimienta… y el plátano frito.» |
| 18,9–30,3 s | «Se maja de abajo hacia arriba… hasta que quede rico y blandito.» |
| 30,3–33,6 s | «El pollo, doradito… y luego al caldo criollo.» |
| 33,6–49,5 s | «Lo moldeas en el pilón… y lo sirves con el pollo en caldo criollo.» |
| 49,5–61,5 s | (…) «Así se prepara un buen mofongo. ¡Buen provecho!» |

**Efecto de la lista de ingredientes.** Sale del video de la carpeta de Drive «Efectos de videos» («10 efectos»), efecto *Planner*: una nota de papel con clip que entra desde arriba. Cada ingrediente se marca en su toma con una palomita y un pop. El ingrediente actual lleva un resaltador dorado y el anterior se tacha. La letra a mano es Gochi Hand (`fonts/GochiHand-Regular.woff2`, licencia OFL).
