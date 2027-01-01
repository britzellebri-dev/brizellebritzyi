# Kcocino

Aplicación web que organiza desayuno, almuerzo y cena para 7, 15 o 30 días solo con lo que hay en casa, sin comprar nada. Tiene la sección Mi cocina (la despensa), generador de menús, calendario semanal y mensual, 188 recetas de siete países (95 puertorriqueñas), selector de cocina por país o mixta, seis modos especiales, favoritas e historial. Cada persona puede añadir sus recetas, ingredientes y platos que le gustan, o vetar los que no.

## Probarla

```bash
cd menu-facil
npm install      # solo hace falta para la IA; la app no tiene paso de compilación
npm start        # http://localhost:4173
npm test
```

Todo funciona sin IA: los menús los arma un motor local (`public/js/gen.js`).

## Activar la IA (opcional)

Agrega dos funciones: crear recetas nuevas y armar el menú a partir de una petición escrita.

- **En tu computadora:** define la variable `ANTHROPIC_API_KEY` y ejecuta `npm start`. La clave se crea en https://platform.claude.com.
- **Sin IA, en un minuto:** comprime el contenido de `public` y súbelo a cualquier hosting estático con HTTPS (por ejemplo, Netlify Drop). La app ofrece instalarse en el teléfono.
- **En Netlify:** importa el repositorio, pon `menu-facil` como *base directory* y añade `ANTHROPIC_API_KEY` en las variables de entorno. La clave se queda en el servidor.
- `ANTHROPIC_MODEL` cambia el modelo.

La función `/api/ia` no tiene usuarios. En Netlify acepta 10 peticiones por minuto de cada dirección. Antes de abrir la app al público con una clave activa, pon un tope de gasto en la consola de Anthropic. Si no hay clave, la app lo dice y usa el motor local. El modelo predeterminado exige retención de datos de 30 días.

## Activar el registro con teléfono (opcional)

Con `public/js/config.js` vacío, la app funciona sin cuentas. Con los dos datos puestos, pide número y código antes de entrar. No aplica dentro de claude.ai.

1. Crea un proyecto en https://supabase.com. En *SQL Editor*, ejecuta `supabase/instalar.sql`.
2. En *Authentication > Sign In / Providers > Phone*, activa el proveedor y conecta el servicio de mensajes (Twilio, por ejemplo).
3. Copia la *Project URL* y la *Publishable key* a `public/js/config.js`. La *Secret key* no va en la app.
4. Para probar sin gastar mensajes usa *Test Phone Numbers and OTPs*. Quítalos antes de abrir la app al público.

Los mensajes cuestan dinero y hay quien abusa de estos formularios. Antes de abrirla: limita los países a los que Twilio puede enviar, baja el límite de mensajes por hora en Supabase y pon un tope de gasto. La app solo acepta números +1, pero eso no protege el servidor.

## Dónde está cada cosa

| Archivo | Qué hace |
|---|---|
| `public/js/ingredientes.js` | Catálogo, sustitutos, ingredientes omisibles, paquetes y dietas |
| `public/js/recetas.js` | Recetas con cantidades para 4 y pasos |
| `public/js/gen.js` | Generador, alternativas y revisión contra la despensa |
| `public/js/ia-prompts.js` | Peticiones a la IA y validación de sus respuestas |
| `public/js/estado.js` | Guardado en el dispositivo o en la cuenta de claude.ai |
| `public/js/cuenta.js`, `supabase/instalar.sql` | Registro con teléfono, sesión y base de datos |
| `public/js/ui.js`, `public/js/app.js` | Componentes y pantallas |
| `netlify/functions/ia.mjs` | Llamada a la API de Claude |

## La regla de la despensa

Un plato entra al menú solo si todos sus ingredientes principales están marcados y alcanzan. La app da por hecho agua, sal y aceite (`SUPUESTOS`). Si falta algo, prueba un sustituto que esté marcado (`SUST`); si es un condimento o vegetal prescindible (`OMISIBLES`, y `LIBRE` o `CLAVE` por receta), lo omite y la receta lo indica. Una comida sin opciones queda vacía y la app pregunta por otros ingredientes que quizás ya estén en casa.

## Añadir un país

Agrega su código a `PAISES` en `ingredientes.js` y ponlo como etiqueta en sus recetas de `recetas.js`. Para una semana sin mucha repetición hacen falta unos 4 desayunos y 10 platos de almuerzo y cena.

## Lo que añade cada persona

Los ingredientes propios se guardan en `misIng` y `registrar()` los suma al catálogo. Las recetas propias van en `misRecetas` con `mia: 1`; se rigen por la misma regla de la despensa y no dependen del país escogido. Las fotos propias (`fotos`) se reducen a 640 × 480 y se quedan en el dispositivo.

## Plato completo

Cada almuerzo y cena lleva proteína, acompañante y vegetal o vianda. `complementos.js` dice qué partes trae cada plato (`lleva`) y tiene las recetas que completan las demás. `completar()` en `gen.js` las escoge solo con lo que hay en casa, después de repartir los platos principales; van en `con` dentro de cada comida del menú. El desayuno no lleva complementos.

## Marca

El nombre visible está en `index.html`, `manifest.json` y `app.js`; el logo, en `logo.webp` y los `icono-*.png`. La carpeta, las claves guardadas y el formato de las copias conservan el nombre interno `menu-facil` para no perder los datos de nadie.

## Límites

- El modo “Tengo poco dinero” ordena los platos con costos de referencia de `ingredientes.js`; la app no los muestra.
- Los datos se guardan en el navegador de cada dispositivo. No hay cuentas; Preferencias permite copiar y restaurar todo.
- Las fotos vienen de Flickr con licencia libre (`public/js/creditos.js` y la pantalla Créditos). Algunas son de referencia y la receta lo indica.
- Las fuentes, Marcellus y Figtree, usan la licencia OFL incluida en `public/fonts/`.
