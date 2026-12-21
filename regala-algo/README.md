# REGALA ALGO ESTA NAVIDAD

Plataforma de intercambio gratuito de experiencias humanas. Cada persona regala algo que no se compra (una historia, una foto, una receta, un audio…) y recibe, por sorteo, el regalo de alguien desconocido de otra parte del mundo.

No es una tienda ni una red social: no hay likes, seguidores, chats, feed, anuncios ni pagos.

> Un mundo. Muchos idiomas. Millones de historias. Regalos que no se compran.

## Qué hay en esta versión (MVP)

| Pantalla | Ruta | Qué hace |
|---|---|---|
| Portada | `#/` | Hero, cómo funciona en 3 pasos, 15 categorías, manifiesto, mapa de la comunidad con contador, preguntas frecuentes, pie |
| Registro | `#/registro` | Nombre o seudónimo, correo, contraseña, país, idioma, mayoría de edad y aceptación de términos, privacidad y reglas |
| Entrar | `#/entrar` | Acceso con correo y contraseña |
| Crear mi regalo | `#/crear` | 3 pasos: categoría → contenido (texto, fotos, video ≤ 60 s, audio subido o grabado) → previsualización y consentimiento |
| Mi intercambio | `#/intercambio` | Pantalla de espera «Tu regalo está viajando», estado y fecha del sorteo |
| Descubrir mi regalo | `#/descubrir` | Animación de apertura, mensaje de bienvenida, país (si se autorizó), contenido, idioma detectado, traducción, agradecer, guardar, reportar |
| Mi espacio | `#/panel` | Perfil, regalo enviado, estado, regalo recibido, guardados, idioma, privacidad, borrar cuenta |
| Legales | `#/privacidad` `#/terminos` `#/reglas` `#/sobre` `#/contacto` | **Borradores**: deben revisarse por una persona experta antes del lanzamiento |

Diseño: móvil primero, paleta del proyecto (crema `#F4EFE5`, verde bosque `#234333`, dorado `#C2A16B`, rosa tierra `#D8B7A9`, carbón `#333B36`), Fraunces (titulares, siempre en redonda, sin cursivas) e Inter (texto). Respeta «reducir movimiento».

## Dos modos

**Modo demo (por defecto).** Sin configurar nada, todo se guarda en el navegador (localStorage + IndexedDB) y una barra lo avisa arriba. Sirve para probar el recorrido completo. Lo que es simulado se dice en pantalla:
- No hay moderación: el regalo entra directo en la ronda.
- «Simular el sorteo (demo)» añade **tres participantes de ejemplo** (Lisboa, Osaka, Dakar) y ejecuta el algoritmo real. El regalo que recibes lleva la etiqueta «Regalo de ejemplo · modo demo».
- El contador de la portada muestra «—» y el mapa es ilustrativo. No se inventa ningún número.

**Con Supabase.** Registro real, regalos guardados en el servidor, moderación, sorteo en el servidor, contador y mapa con datos reales.

## Ponerla en marcha de verdad

1. Crea un proyecto en [Supabase](https://supabase.com).
2. En *SQL Editor*, pega `supabase/schema.sql` y ejecútalo. Crea tablas, permisos (RLS), funciones, el bucket privado `gifts` y la ronda «Navidad 2026» (sorteo el 24/12/2026 a las 20:00 UTC).
3. En *Project Settings → API*, copia la *Project URL* y la clave *anon public* en `js/config.js`.
4. Para que el sorteo sea automático: activa `pg_cron` (*Database → Extensions*) y ejecuta el bloque comentado `cron.schedule(...)` del final del SQL. Sin eso, ejecútalo a mano: `select public.close_round('navidad-2026');`.
5. Nombra al menos una persona moderadora: `update profiles set role = 'moderator' where id = '…';`. Hoy modera desde el SQL Editor con `moderation_queue()` y `moderate_gift(id, true|false)`; **no hay todavía pantalla de moderación**.
6. Traducción (opcional): crea una clave de [DeepL API](https://www.deepl.com/pro-api), y luego `supabase secrets set DEEPL_API_KEY=…` y `supabase functions deploy translate`. Pon la URL de la función en `TRANSLATE_URL` de `js/config.js`.
7. Publica la carpeta en cualquier hosting estático (Netlify, Vercel, GitHub Pages…). Activa la confirmación de correo en *Authentication* si la quieres; la web ya lo contempla.

## Cómo funciona el intercambio

- Solo participa quien tiene un regalo **aprobado** en la ronda (regalar antes de recibir). Uno por persona y ronda.
- Al cerrar la ronda se forma **un único ciclo aleatorio** A→B→C→…→A: nadie recibe el suyo, cada regalo va a una persona, cada persona recibe uno, y no hay intercambios mutuos A↔B.
- Con menos de `min_participants` (3), nadie recibe y los regalos quedan como «pasa a la siguiente ronda»; entran solos en el siguiente sorteo.
- El estado nunca dice «recibido» si no hay una asignación real en la base de datos.
- La lógica está dos veces, idéntica: `js/exchange.js` (demo y tests) y `close_round()` en SQL (servidor). El cliente no puede ejecutar el sorteo.

## Privacidad y seguridad

- A quien recibe solo le llega el nombre o seudónimo, el contenido y, si se autorizó, el país. Nunca el correo ni el id.
- Las tablas no se leen directamente: lo que ve un destinatario sale de funciones que devuelven solo lo necesario. Los archivos están en un bucket privado y se sirven con enlaces firmados de 1 hora, solo a su autor, a su destinatario y a moderación.
- Al escribir el regalo, la web avisa si detecta un correo, un teléfono o algo que parece una dirección, y no deja continuar hasta quitarlo.
- Las fotos se reducen y se vuelven a codificar en el dispositivo, lo que elimina los metadatos (incluida la ubicación GPS).
- Límites: 4 fotos, 1 video de hasta 60 s, 1 audio de hasta 3 min, 60 MB por archivo (también en el bucket); títulos 80, descripción 280, texto 4.000 caracteres.
- Reportar oculta el regalo a quien reporta; con 3 reportes vuelve a «no aprobado».
- Solo mayores de edad en el piloto: se comprueba en el formulario y en el servidor (el registro sin la casilla se rechaza).

## Idiomas

Interfaz en español e inglés completa. Portugués, francés, italiano, alemán, japonés y chino cubren la parte pública (portada, menú, categorías, registro); el resto cae a inglés. **Conviene que hablantes nativos revisen estos textos antes del lanzamiento.**

El idioma de cada regalo se detecta en el navegador (`js/langdetect.js`, sin servicios externos). La traducción solo existe si hay una API conectada; si no, se muestra el original con un aviso. El original se conserva siempre y se puede volver a él.

## Qué falta para producción

- Probar contra un proyecto real de Supabase: el SQL se ha probado en PostgreSQL 16 con una imitación de `auth` y `storage` (ver Pruebas), y el adaptador `js/data.js` de Supabase no se ha ejecutado todavía.
- Pantalla de moderación (hoy, desde el SQL Editor).
- Moderación automática de imágenes, video y audio (p. ej. un servicio de detección de contenido) y de texto.
- Textos legales revisados por una persona experta, responsable del tratamiento y correo de contacto (marcados como `[Pendiente]`).
- Revisión nativa de las traducciones de la interfaz y completar los 6 idiomas parciales.
- Fotografías humanas reales para la portada (hoy, ilustración propia) y una imagen `assets/og.png` para compartir.
- Evitar repetir parejas entre rondas en el servidor (el algoritmo JS ya lo hace; el SQL no).
- Correos transaccionales (aviso de «tu regalo ha llegado»).

## Probar en local

```sh
cd regala-algo
python3 -m http.server 8765
```

Abre http://localhost:8765 (hace falta un servidor: los módulos JS no cargan desde `file://`).

## Pruebas

```sh
node tests/exchange.test.mjs        # sorteo (3 a 60 participantes) y detección de los 8 idiomas
```

Base de datos (necesita PostgreSQL local): crea una base vacía, carga `tests/supabase-stub.sql` (imita lo mínimo de Supabase), luego `supabase/schema.sql` y después `tests/supabase-scenario.sql`. Comprueba: menores rechazados, rol protegido, nadie ve regalos ajenos, solo el servidor sortea, moderación, sorteo válido sin mutuos, el destinatario no ve el correo ni el país oculto, puede ver el archivo recibido, agradecer, guardar, reportar, y el paso a la siguiente ronda.

## Archivos

- `index.html`, `styles.css`: la página
- `js/app.js`: rutas y pantallas
- `js/data.js`: capa de datos (demo y Supabase con la misma interfaz)
- `js/exchange.js`: algoritmo del sorteo
- `js/langdetect.js`, `js/translate.js`: idioma y traducción
- `js/i18n.js`: textos en 8 idiomas
- `js/config.js`: Supabase, traducción, ronda demo y límites
- `js/mapdots.js`: mapa de puntos generado con Natural Earth (dominio público)
- `supabase/schema.sql`: base de datos, permisos, funciones, storage
- `supabase/functions/translate/`: Edge Function con DeepL
- `fonts/`: Fraunces e Inter (SIL Open Font License)
