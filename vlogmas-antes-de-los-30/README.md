# Vlogmas · Antes de los 30

Campaña de Vlogmas (diciembre 2026): investigación, 10 temas con hooks, calendario y video animado de presentación.

- **Estrategia completa:** [ESTRATEGIA.md](ESTRATEGIA.md)
- **Video:** `Vlogmas_Antes-de-los-30_9x16.mp4`. Vertical 1080 × 1920, 30 fps, sin audio (el sonido se añade en la app).

## Cómo regenerar el video

```bash
node render.js                       # renderiza el MP4 completo
node render.js --stills 3.5,17,97    # capturas PNG de esos segundos en ./stills
```

Para ver la animación en vivo, abre `index.html` en Chrome. Los textos de los temas están en el arreglo `T` y el calendario en `CAL` (los dos en `index.html`). Las fuentes (Playfair Display, DM Sans y Great Vibes, todas con licencia OFL) están en `fonts/`.
