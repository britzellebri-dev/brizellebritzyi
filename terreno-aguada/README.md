# Terreno en Aguada · Bo. Jagüey Chiquito (Tambor Media)

Video vertical 1080×1920, 30 fps, 17,6 s, H.264 + AAC 256 kbps, −14 LUFS. Voz original de Bri.

| Tiempo | Toma | En pantalla |
|---|---|---|
| 0–4,6 s | **Gancho**: Bri en el terreno, punch-ins en «terreno», «Aguada» y «te tengo este» | Etiqueta «TERRENO EN VENTA · AGUADA, PR» + subtítulos palabra por palabra |
| 4,6–4,9 s | Speed ramp de su giro + **whip** al dron (whoosh + caída de bajo, entra la música) | — |
| 4,9–7,4 s | Dron en cámara lenta (reencuadrado para quitar el texto del original) y la calle | «Ubicado en el barrio **Jagüey Chiquito**, en Aguada» |
| 7,4–9,2 s | Paneo del terreno | Tarjeta cinética: «cuenta con» **937 m²** (contador) |
| 9,2–10,7 s | Árbol y lomas, punch-in en el precio (impacto) | «el precio» **$60,000** |
| 10,7–14,2 s | Acceso asfaltado y vista del terreno | «La **escritura** y **registro** del **CRIM** sin ningún tipo de **gravamen**» |
| 14,2–17,6 s | Tarjeta final sobre el terreno desenfocado + logo | Resumen (937 m² · $60,000 · Escritura · CRIM · Sin gravamen) y «Cualquier pregunta, me dejas saber.» |

Se quitaron los fotogramas negros, 4 s de silencio y la toma nublada con texto del borrador.

## Archivos
- `TamborMedia_Terreno-Aguada_9x16.mp4` (con textos) y `TamborMedia_Terreno-Aguada_Limpia_9x16.mp4` (sin textos).
- `edit.py` (imagen: cortes, zooms, color, subtítulos, tarjetas), `mix.py` (voz limpia, música propia con ducking, efectos), `montaje.sh` (unión y loudness).
- Paleta Tambor Media: `#0F0F0F`, `#E8D8B5`, `#F7F5F2`, `#BDBDBD`, `#C8A96A`; tipografía Poppins SemiBold (sin cursivas).

## Regenerar
`SRC=<video original sin subtítulos .mov> sh montaje.sh` (necesita python3 con numpy, Pillow y soundfile, y ffmpeg).
El original no se sube al repo (`src/` está en `.gitignore`).
