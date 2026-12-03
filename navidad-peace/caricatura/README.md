# Navidad · PEACE ✌️ (caricatura pintada a mano)

Versión dibujada desde cero con Claude Animation Base, vertical 1080×1920, 7 s en loop: selfie, ✌️, guiño y sonrisa, cabello y cabeza al ritmo, la mano vuelve al bolsillo.

Estado: `prueba-personaje.jpg` es la imagen de prueba, pendiente de aprobación antes del render final.

## Regenerar

1. Clona el kit (`git clone https://github.com/JohnHeibel/ClaudeAnimationBase`, `npm install`).
2. Aplica `kit-cambios/core-vertical.patch`, copia `src/` encima y en `studio.html` cambia `src/scenes/demo.js` por `src/scenes/navidad.js`.
3. `node render.mjs --clip --soft-gl --out=out/navidad.mp4`
