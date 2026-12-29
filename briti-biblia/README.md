# Briti: biblia de personaje

Material de producción de Briti, personaje infantil 3D. Lema: «¡Descubre, juega y aprende!».

| Ruta | Contenido |
|---|---|
| `Briti_Biblia-de-personaje.pdf` | La biblia completa para compartir o imprimir |
| `referencia/briti_referencia-oficial.png` | **Diseño oficial.** Si algo no coincide, manda esta imagen |
| `referencia/version-anterior/` | Diseño anterior, solo como archivo |
| `laminas/` | Vistas, expresiones, poses, accesorios, escenarios y logo |
| `laminas/expresiones/`, `laminas/poses/` | Las 10 expresiones y las 10 poses en archivos sueltos |
| `guias/` | Ficha y consistencia, paleta, voz, mundo y prompts |
| `herramientas/voz_briti.sh` | Convierte una grabación en la voz de Briti |
| `animacion/` | Videos de Briti: la estrella traviesa y la prueba del saludo |
| `web/` | La biblia como página |

## Empezar

1. Copia el prompt de `guias/05_prompts.md` y adjunta la referencia oficial y `laminas/01_vistas.png`.
2. Revisa el resultado con el control de consistencia de `guias/01_ficha-de-personaje.md`.
3. Anima solo imágenes aprobadas.

Voz: `sh herramientas/voz_briti.sh toma.wav briti.wav 3` (necesita ffmpeg con rubberband).

Tras editar una guía, reconstruye la página: `pip install markdown && python3 herramientas/construir_web.py`. El PDF no se actualiza solo: imprime la página como PDF desde el navegador.
