# Mofongo con la voz de Bri

Fuente: `copy_FF81D39D-2277-4C3B-A35F-AEC9A2ABB658.mov` (Drive «Receta de mofongo»). Es la edición de Bri con su voz, de 61,3 s. Se respetan su corte y su voz, y encima van los efectos de la carpeta de Drive «Claude / Efectos de videos» con la letra y los colores de Tambor Media.

| Tiempo | Efecto |
|---|---|
| 0–4,4 s | Gancho «¿Se te antoja un **mofongo**? 🤤», escrito letra a letra con sonido de teclas |
| 4,6–9 s | **Notas de iPhone**: «No soy chef ni nada… aprendí mientras trabajaba de mesera ✨», con teclas |
| 9–21 s | **Planner**: nota «Ingredientes · pa'l mofongo». Cada ingrediente se marca justo cuando Bri lo dice, se resalta y se tacha |
| 22–57 s | Pasos con **Resaltador** dorado detrás de la palabra clave (majar, de abajo hacia arriba, servir, a la criolla, caldito) |
| 57–61,3 s | «Súper blandito, rico y delicioso 🤤» y «¡Buen provecho! 🇵🇷 · Sígueme para más recetas boricuas*» |
| Todo el video | Subtítulos palabra por palabra (la palabra que se dice va en dorado), sacados de `transcripcion.json` (Whisper) |

**Audio.** Va la voz limpia al frente (filtro de graves, reducción de ruido y compresor). Debajo suena la música de plena de `../mofongo-receta/musica.py`, que baja sola cuando Bri habla. Los efectos salen de la carpeta «Efectos de sonido» (teclas, whoosh, pop, riser, cámara, ding). La mezcla va a −14 LUFS.

```
python3 render_voz.py <video_con_voz.mov> <carpeta_trabajo> <carpeta_efectos_sonido>
```

Sale `entregas/Bri_Mofongo_Voz_9x16.mp4` (1080×1920, 30 fps, 61,3 s). Los textos usan `../mofongo-receta/textos.js`.
