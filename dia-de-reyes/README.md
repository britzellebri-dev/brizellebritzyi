# Buzón de Reyes

Página web para recibir regalos de Reyes. Cada persona crea su buzón y lo comparte por WhatsApp. Sus amigos dejan regalos con una imagen, un texto y, si quieren, un donativo. En la portada se ven el **contador de regalos recibidos** y una cuenta atrás. Nadie puede abrir los regalos hasta el **6 de enero de 2027**.

Colores y tipografía de Tambor Media (sin logo ni menciones en la página): Poppins y Playfair Display Italic, oro `#C8A96A`, tinta `#0F0F0F`, crema `#F7F5F2`, beige `#E8D8B5` y el rojo `#D7261B` como acento.

## Cómo funciona

| Enlace | Quién lo usa | Qué ve |
|---|---|---|
| `index.html` | Cualquiera | Portada para crear su buzón |
| `?b=ID` (público) | Amigos y familia, por WhatsApp | Contador, cuenta atrás, regalos cerrados y el botón «Dejar un regalo» |
| `?b=ID#k=LLAVE` (privado) | Solo quien recibe | Lo mismo y, a partir del 6 de enero, puede abrir cada regalo |

- Antes del 6 de enero, al tocar un regalo este se agita y no se abre.
- El 6 de enero se abre con una animación y muestra la imagen, el mensaje, quién lo envía y, si lo hay, el donativo (importe, causa y botón «Ver donativo»).
- Las fotos se reducen en el móvil antes de enviarse (unos 300 KB como máximo).

## Ponerla en marcha para compartir de verdad

Sin configurar, la página funciona en **modo demo**: los regalos se guardan solo en el navegador donde se crean. Así se puede probar, pero no compartir.

1. Crea un proyecto gratuito en [Supabase](https://supabase.com).
2. En *SQL Editor*, pega `supabase.sql` y ejecútalo.
3. En *Project Settings → API*, copia la *Project URL* y la clave *anon public* en `config.js`.
4. Publica la carpeta en cualquier hosting estático (Netlify, Vercel, GitHub Pages…).
5. En `index.html`, cambia `og:image` por la dirección completa, p. ej. `https://tu-dominio/assets/og.jpg`, para que WhatsApp muestre la vista previa.

El cierre hasta el 6 de enero también se aplica **en el servidor**. Las tablas no se pueden leer directamente: solo a través de funciones que dan el número de regalos y que devuelven el contenido únicamente con la llave privada y a partir de `fecha_apertura()`. Si cambias la fecha, cámbiala en `config.js` y en `supabase.sql`.

## Probar en local

```sh
python3 -m http.server 8765    # dentro de esta carpeta
```

Abre http://localhost:8765. En modo demo, añade `&fecha=2027-01-06` al enlace privado para simular el Día de Reyes y abrir los regalos.

## Archivos

- `index.html`, `styles.css`, `app.js`: la página
- `config.js`: Supabase y fecha de apertura
- `supabase.sql`: base de datos y funciones
- `assets/og.jpg`: imagen de vista previa para WhatsApp (1200×630)
- `fonts/`: Poppins y Playfair Display
