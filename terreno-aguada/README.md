# Terreno en Aguada · Bo. Jagüey Chiquito

Video vertical **4K (2160×3840)**, 30 fps, 17,6 s, H.264 High 5.1 + AAC 256 kbps, −14 LUFS. Voz original de Bri.

| Tiempo | Toma (clip) | En pantalla |
|---|---|---|
| 0–4,6 s | **Gancho**: Bri a cámara (`8938.mp4`, 720p), punch-ins en «terreno», «Aguada» y «te tengo este» | Etiqueta «TERRENO EN VENTA · AGUADA, PR» + subtítulos |
| 4,6–4,9 s | Speed ramp de su giro + **whip** al dron (whoosh + caída de bajo, entra la música) | — |
| 4,9–7,4 s | Dron (`auth.mp4`, 720p, reencuadrado para quitar su texto) y la calle (`IMG_8621.MOV`, 4K) | «Ubicado en el barrio **Jagüey Chiquito**, en Aguada» |
| 7,4–9,2 s | Terreno y lomas (4K) | «cuenta con» **937 m²** (contador) |
| 9,2–10,7 s | Árbol y lomas en cámara lenta (4K 60 fps), punch-in en el precio | «el precio» **$60,000** |
| 10,7–14,2 s | Acceso asfaltado y vista del terreno (4K) | «La **escritura** y registro del **CRIM** / sin ningún tipo de **gravamen**.» |
| 14,2–17,6 s | Tarjeta final sobre el terreno desenfocado | Información (Bo. Jagüey Chiquito, Aguada · 937 m² · $60,000 · Escritura · CRIM · Sin gravamen) y «Para más información, comunícate al inbox.» |

Subtítulos: estilo minimalista (frase completa, Poppins SemiBold, sombra suave, sin caja), palabras clave en dorado `#C8A96A`.
Sin logo ni menciones de marca. Sin tipografías cursivas.

## Archivos
- `Terreno-Aguada_4K_9x16.mp4` (con textos) y `Terreno-Aguada_Limpia_4K_9x16.mp4` (sin textos).
- `edit.py` (imagen: cortes, zooms, color, subtítulos, cifras, tarjeta final), `mix.py` (voz limpia, música propia con ducking, efectos), `montaje.sh` (unión y loudness).
- Calidad: el recorrido viene en 4K real; la toma a cámara y el dron vienen en 720p y están reescalados con Lanczos + enfoque.

## Regenerar
`CLIPS=<carpeta con los clips de Drive> SRC=<borrador .mov, para la voz> sh montaje.sh` (python3 con numpy, Pillow y soundfile; ffmpeg).
Los clips y el borrador no se suben al repo (`src/` está en `.gitignore`).
