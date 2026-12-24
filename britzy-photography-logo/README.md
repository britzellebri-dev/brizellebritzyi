# BRITZY PHOTOGRAPHY · logo

Tres conceptos de isotipo, cada uno con su logo completo.

| Carpeta | Concepto |
|---|---|
| `1-camera-b` | Cámara minimalista; el diafragma del lente se abre con forma de B |
| `2-b-body` | Una B extendida cuyo contorno es la cámara |
| `3-double-aperture` | Una B abstracta cuyos dos ojos son dos diafragmas |

En `svg/` (vector, textos ya en contornos) y `png/`:

- `logo-negro-metalico`, `logo-negro-plano`, `logo-marfil`: logo completo con fondo
- `logo-mono-blanco`, `logo-mono-negro`: una tinta, fondo transparente
- `isotipo-*`: solo el símbolo, fondo transparente
- `isotipo-mini-*` (solo SVG, conceptos 1 y 3): corte simplificado para menos de 40 px

Colores: negro `#0B0A09`, champagne `#CDB38B`, marfil `#F4EFE6`, beige `#D9C7AC`, bronce para texto sobre marfil `#8A6F47`.
Tipografía: Jost 500 y 400 (licencia SIL OFL, uso comercial permitido).

Regenerar: `cd src && npm i && npm run build` (requiere Playwright).
