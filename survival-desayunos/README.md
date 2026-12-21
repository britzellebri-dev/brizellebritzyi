# Survival Bistro Bar · 4 Reels de desayuno

Cliente: Survival Bistro Bar (Puerto Rico) · Agencia: Tambor Media
Formato: 9:16, 1080×1920, 30 fps (las tomas lentas salen de los originales a 60 fps), audio a −14 LUFS.

Todo el material sale del Drive «Survival fotos y videos», del lote de desayuno (IMG_43xx e IMG_67xx–68xx) y de las tomas de ambiente IMG_4166 e IMG_4314.
Solo aparecen platos que salen en ese material:

| Plato o bebida | Tomas |
|---|---|
| Sándwich de pancakes con huevo, jamón, tocineta y queso, con papitas salteadas con pimientos | IMG_6799, 6807, 6809, 6811, 6812 |
| Waffle con pollo empanado, tocineta y queso, con papitas y ensalada | IMG_4304, 4305, 4310, 4313, 4314 |
| Waffle con queso derretido y tocineta | IMG_6775, 6781, 6782 |
| Latte con arte | IMG_4315, 4316, 6751 |
| Frappé de café con sirope de chocolate y crema | IMG_6754, 6757, 6767 |

El trago anaranjado (estilo mimosa o *sunrise*) sale en cámara pero no se nombra en pantalla, porque no hay forma de confirmar qué lleva.

## Entregas

| Reel | Duración | Con textos | Limpia | Portada |
|---|---|---|---|---|
| 1 · El desayuno que te cambia la mañana | 17 s | `entregas/SurvivalBistro_Desayuno-R1_Textos_9x16.mp4` | `…R1_Limpia_9x16.mp4` | `portadas/SurvivalBistro_Desayuno-R1_Portada.jpg` |
| 2 · POV: encontraste tu nuevo spot de desayuno | 20 s | `…R2_Textos_9x16.mp4` | `…R2_Limpia_9x16.mp4` | `…R2_Portada.jpg` |
| 3 · Esto debería ser ilegal de lo bueno que se ve | 17 s | `…R3_Textos_9x16.mp4` | `…R3_Limpia_9x16.mp4` | `…R3_Portada.jpg` |
| 4 · ¿Con quién compartirías este desayuno? | 17 s | `…R4_Textos_9x16.mp4` | `…R4_Limpia_9x16.mp4` | `…R4_Portada.jpg` |

**Pendientes antes de publicar:**

- **Falta la voz de Bri.** Los videos salen solo con el sonido original (ASMR de cubiertos, café, ambiente y el diálogo real con la mesera). El guion de voz de cada Reel está abajo. Cuando Bri lo grabe, se limpia, se sincroniza con *ducking* del ASMR y se subtitula.
- **Falta la música.** No se puede incluir música de tendencia con licencia dentro del archivo. Se añade en Instagram al publicar; las propuestas están en cada Reel. Ponla al 10–15 % para que el ASMR siga mandando.

Para cambiar tomas o textos, edita `reels.json` y ejecuta:

```sh
RAW=/carpeta/con/los/MOV python3 build.py        # o: python3 build.py 2  (solo el Reel 2)
```

Los MOV originales no están en el repo porque pesan 5 GB. Están en el Drive.

---

## Lo que dice la investigación (y cómo se aplicó)

- **El gancho visual pesa más que el texto.** En un análisis de ~16.900 videos de comida (oct.–nov. 2026), lo que mejor funcionó como primer cuadro fue la toma «estética» del plato, y como gancho, la situación con la que la gente se identifica ([Virlo](https://virlo.ai/tiktok-ideas/food)).
  - Aplicado: ningún Reel abre con logo, fachada ni saludo. Todos abren con comida en movimiento o con un POV.
- **Enseñar el resultado en los primeros 2 segundos** es el tipo de gancho de mejor rendimiento en un muestreo de ~34.600 clips ([Opus](https://www.opus.pro/blog/tiktok-hooks-that-go-viral-2026)).
  - Aplicado: el corte de la yema abre los Reels 1 y 3, y el plato completo abre el 4.
- **El POV de «alguien viviendo la comida» y los primeros planos que se repiten en bucle** (sirope que cae, queso que se estira) son los formatos de restaurante que más llevan gente al local ([Scott Social](https://www.scottsocialmarketing.com/blog/unique-restaurant-social-media-post-examples), [TryOtter](https://www.tryotter.com/blog/toolkit/tik-tok-for-restaurants)).
  - Aplicado: el Reel 2 es el POV completo y el Reel 3 es puro primer plano en cámara lenta.
- **Nombrar el lugar y etiquetar la ubicación** ayuda a llegar a gente que sí puede ir ([BlitzCut](https://blitzcutai.com/blog/restaurant-food-reel-hooks-2026)). Es un consejo de blog, así que tómalo como algo a probar.
  - Aplicado: los captions mencionan Survival y piden activar la ubicación.
- **Hacer varias versiones del gancho** recortando solo los primeros 3 segundos es una prueba barata. Con `reels.json` se puede cambiar la primera toma o el texto y renderizar otra vez.

Las cifras vienen de blogs de herramientas, no de estudios independientes, y ninguna es específica de desayunos. Son guías, no garantías.

**Reglas comunes de edición:**

- Portadas con el título dentro del recorte 3:4 de la cuadrícula del perfil, para que no se corte.

- Cortes cada 1–2,5 s.
- Empuje lento de cámara en casi todas las tomas, para que nada se sienta muerto.
- Cámara lenta solo en el momento rico (yema, sirope, bocado).
- Corrección de color suave y cálida, sin cambiar el color de la comida.
- Textos en Montserrat (la tipografía de la guía de marca) en el tercio de arriba, nunca encima del plato.
- Logo blanco de Survival al cierre, o el letrero de neón real cuando sale en la toma.

---

## REEL 1 · «El desayuno que te cambia la mañana»

**Objetivo:** abrir el apetito.

**Gancho (0–2 s):** la cuchilla entra al sándwich de pancakes y la yema se derrama, en cámara un poco lenta. Texto: «Así se ve un desayuno que te cambia la mañana».

**Secuencia:**

1. Yema (2,9 s).
2. Plato desde arriba (1 s).
3. El bocado sube, con la piscina de fondo.
4. El espresso sale de la máquina.
5. Latte con arte.
6. Sirope de chocolate cayendo en el frappé.
7. Waffle con pollo y tocineta, girando alrededor del plato.
8. Corte del waffle con queso derretido.
9. Cierre: el plato frente al letrero de neón de Survival.

**Momento satisfactorio:** la yema al principio y el corte del waffle con queso al final.

**Cierre (CTA):** «Guárdalo pa' tu próximo desayuno», sobre el letrero real de Survival.

**Portada:** «El desayuno que te cambia la mañana», sobre el plato con la yema corriendo.

**Caption:**
> Hay mañanas que se arreglan con café… y hay mañanas que necesitan ESTO 🍳🥞
> Pancakes con huevo, jamón y tocineta, waffle con pollo, latte con arte y frappé bien frío. Todo en Survival Bistro Bar ☀️
> ¿Tú eres team pancakes o team waffle? Te leemos 👇
> Guárdalo pa' cuando te dé el antojo 📌

**Audio:** algo suave y soleado, tipo *lo-fi* o *bossa/acoustic morning* (en la biblioteca de Instagram: «morning», «lofi breakfast», «sunday morning»). Escoge uno con la flecha ↗ de tendencia el día que se publique y ponlo bajito.

**Por qué funciona:** el primer cuadro ya es la recompensa (yema corriendo). Después se alterna salado, café y dulce para que el que mira vaya escogiendo «el suyo». «Guárdalo» empuja los guardados, que es lo que más le dice al algoritmo que el contenido tiene valor.

**Guion de voz para Bri (~15 s, tono de amiga recomendando):**

| Tiempo | Toma | Bri dice |
|---|---|---|
| 0–3 s | Yema | «Mira eso… así es que se empieza un sábado.» |
| 3–6 s | Pancakes y bocado | «Pancakes, huevo, jamón, tocineta… y las papitas.» |
| 6–10 s | Café y frappé | «Y si eres de café, aquí te lo hacen bien hecho.» |
| 10–14 s | Waffles | «¿O eres más de waffle? Tranquila, también hay.» |
| 14–17 s | Letrero | «Survival Bistro Bar. Guárdalo pa' después.» |

---

## REEL 2 · «POV: encontraste tu nuevo spot de desayuno»

**Objetivo:** que den ganas de ir, vendiendo la experiencia.

**Gancho (0–2 s):** cielo, palmas, bombillas y piscina, con el texto «POV: encontraste tu nuevo spot de desayuno». Ese POV de identificación es el tipo de gancho que mejor funcionó en comida.

**Secuencia:**

1. Llegada (piscina).
2. La mesera se acerca, con el audio real: «Buenos días, ¿le puedo tomar su pedido?» / «¿Qué me recomiendas? Quiero algo bien rico». Va subtitulado.
3. Llega el plato.
4. «¡Buen provecho!» (audio real).
5. Plato desde arriba.
6. Yema.
7. Bocado con las palapas de fondo.
8. Waffle con pollo junto a la piscina.
9. Cierre con la piscina.

**Momento satisfactorio:** el plato que aterriza en la mesa y la yema que se rompe justo después.

**Cierre (CTA):** «Mándaselo a quien te debe un desayuno», más el logo.

**Portada:** «POV: encontraste tu nuevo spot de desayuno», sobre el plato recién servido en la mesa.

**Caption:**
> POV: pediste «algo bien rico» y te trajeron esto 😮‍💨
> Desayuno con vista a la piscina, café bien hecho y un servicio que te hace sentir en casa. Así se empieza el día en Survival Bistro Bar 🌴
> Etiqueta a la persona que te debe este desayuno 👇
> 📍 [ubicación]

**Audio:** algo tropical y relajado, tipo *chill house* o *island vibes* (buscar «vacation», «tropical morning», «good vibes»). Ponlo muy bajito en la parte del diálogo para que se escuche a la mesera.

**Por qué funciona:** cuenta la visita completa en 20 segundos (llegar, pedir, que te sirvan, comer), así que el que mira se imagina ahí. El diálogo real le da autenticidad, sin sonar a anuncio. «Mándaselo a quien te debe un desayuno» convierte el video en una invitación para compartir por DM, que es la señal más fuerte de alcance.

**Guion de voz para Bri (~12 s; deja respirar el diálogo real):**

| Tiempo | Toma | Bri dice |
|---|---|---|
| 0–2 s | Piscina | «Ok, encontré el spot.» |
| 2–7 s | Diálogo | *(no habla; se oye la mesera)* |
| 8–11 s | Plato y yema | «Le dije “algo bien rico” y mira lo que me trajo.» |
| 13–16 s | Bocado y waffle | «Con esa vista… ¿quién se quiere ir?» |
| 17–20 s | Piscina | «Survival Bistro Bar. Ya tú sabes con quién venir.» |

---

## REEL 3 · «Esto debería ser ilegal de lo bueno que se ve»

**Objetivo:** reacciones, comentarios y compartidos.

**Gancho (0–2 s):** macro de la yema en cámara lenta (0,6×), con «Esto debería ser ilegal / de lo bueno que se ve».

**Secuencia:** se arma como un «juicio» con pruebas:

1. Yema.
2. «Prueba #2: queso derretido y tocineta» (waffle cortado en macro).
3. «Prueba #3: el frappé» (sirope de chocolate cayendo en cámara lenta).
4. Bocado en lento: «Sin más preguntas, su señoría».
5. Plato desde arriba.
6. Crema y frappé.
7. Veredicto: el frappé frente a la pared verde, con el logo.

**Momento satisfactorio:** el sirope de chocolate en cámara lenta y la yema. Cada corte cae sobre el sonido real del cuchillo, el vaso o el chorro.

**Cierre (CTA):** «¿Culpable o inocente? Te leemos en los comentarios».

**Portada:** «Esto debería ser ilegal de lo bueno que se ve», sobre el waffle con queso derretido y tocineta.

**Caption:**
> Su señoría, las pruebas hablan solas 🧑‍⚖️🍳
> Yema, queso derretido, tocineta y un frappé que no tiene perdón.
> ¿Culpable o inocente? Comenta tu veredicto 👇
> (Y compártelo con el que siempre dice que está a dieta 😅)

**Audio:** tensión cómica tipo «drama/suspense» o el sonido viral de «juicio» o *court*, si está en tendencia esa semana (buscar «dramatic», «suspense funny», «court»). Si no, un beat lento de R&B. Siempre por debajo del ASMR.

**Por qué funciona:** la exageración graciosa da permiso para reaccionar y deja una pregunta binaria fácil de contestar («culpable o inocente»), así que comentar cuesta poco. El macro en cámara lenta invita a repetir el video, y las repeticiones suben la retención. La broma del que «está a dieta» empuja a compartir.

**Guion de voz para Bri (~12 s, tono de abogada dramática medio en broma):**

| Tiempo | Toma | Bri dice |
|---|---|---|
| 0–4 s | Yema | «Señoras y señores del jurado… miren esto.» |
| 4–6 s | Queso | «Prueba número dos.» |
| 6–9 s | Frappé | «Prueba número tres. Sin comentarios.» |
| 9–12 s | Bocado | «La defensa descansa.» |
| 14–17 s | Frappé | «Survival Bistro Bar. ¿Culpable o inocente?» |

---

## REEL 4 · «¿Con quién compartirías este desayuno?»

**Objetivo:** comentarios y etiquetas.

**Gancho (0–2 s):** plato desde arriba y yema, con «Escoge tu desayuno (y a quién te llevas)».

**Secuencia (menú numerado, cada opción con su mejor ángulo):**

1. Pancakes con huevo, jamón y tocineta.
2. Waffle con pollo, tocineta y queso.
3. Waffle con queso derretido y tocineta (frente al neón y cortado).
4. Latte.
5. Frappé de café.

Cierre: la mesera deja el plato en la mesa y dice «¡Buen provecho!».

**Momento satisfactorio:** el waffle levantado frente al letrero de neón y el corte con queso.

**Cierre (CTA):** «¿Con quién compartirías este desayuno? Etiquétalo».

**Portada:** «¿Con quién compartirías este desayuno?», sobre el sándwich de pancakes con la yema abierta.

**Caption:**
> Escoge con el número 👇
> 1️⃣ Pancakes con huevo, jamón y tocineta
> 2️⃣ Waffle con pollo, tocineta y queso
> 3️⃣ Waffle con queso derretido y tocineta
> 4️⃣ Latte
> 5️⃣ Frappé de café
> Y ahora lo importante: ¿a quién te llevas? Etiquétalo pa' que sepa que este fin de semana te toca 😏
> Survival Bistro Bar ☀️

**Audio:** algo alegre con ritmo marcado para que cada número caiga en el beat (pop latino suave o *afrobeat chill*; buscar «weekend», «brunch», «happy»).

**Por qué funciona:** numerar las opciones convierte el comentario en algo de un segundo («el 2»). La pregunta final da una razón concreta para etiquetar a alguien, y cada etiqueta le enseña el Reel a una persona nueva que muy probablemente va a ir acompañada. Cerrar con el plato servido en la mesa vacía deja la invitación abierta.

**Guion de voz para Bri (~14 s):**

| Tiempo | Toma | Bri dice |
|---|---|---|
| 0–2 s | Plato | «Ok, tienes que escoger uno.» |
| 2–4 s | Opción 1 | «¿El uno…?» |
| 4–7 s | Opción 2 | «¿El dos…?» |
| 7–10 s | Opción 3 | «¿El tres…?» |
| 10–13 s | Opciones 4 y 5 | «¿O vas por el cafecito?» |
| 13–17 s | Plato servido | «Ahora dime con quién vienes. Etiquétalo.» |

---

## Material revisado y descartado

- El lote del 15 de diciembre (IMG_79xx–80xx) es todo almuerzo, cena y cócteles: burger, carne frita, mofongo, nachos y coquito. No tiene desayuno.
- IMG_4387 e IMG_4389 (tabla de desayuno y pila de pancakes) no se usaron, porque no hay cómo confirmar que son de Survival.
- Partes de los clips con conversación de fondo o golpes de micrófono se dejaron en silencio.
