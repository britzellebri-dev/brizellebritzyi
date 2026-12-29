# Prompts maestros

Los prompts van en inglés porque los modelos los siguen con más precisión. Cambia solo lo que está entre `[corchetes]`.

**Regla principal:** adjunta siempre `referencia/briti_referencia-oficial.png` y `laminas/01_vistas.png`. El texto refuerza la identidad, pero la imagen es la que la mantiene.

## 1. Bloque de identidad

Va pegado, sin cambios, en todos los prompts.

```text
BRITI, exactly as in the reference images, do not redesign: a chubby plush 3D creature, 2.3 heads tall, violet-purple plush fur, cream face and tummy, huge round eyes with violet iris, large black pupil and one single white highlight, dark lashes, short purple eyebrows, tiny pink nose, swirled hot-pink and violet forehead tuft, two small magenta pigtails with golden-yellow bands, two dark-violet antennae each ending in a yellow star inside a translucent pink bubble, headphones with a pink, yellow and violet block headband, turquoise cushions and pink cups with a raised yellow star, one pair of translucent sparkling violet wings, yellow star medallion with a pink circle and white triangle, violet strap from the left shoulder to the right hip, exactly one turquoise bag with yellow flap and pink button on the character's right hip, one golden-yellow bracelet on each wrist, exactly one bushy violet-magenta tail with a turquoise band, chunky lilac, pink and blue high-top sneakers with a yellow star and white soles.
```

## 2. Prompt maestro de imagen

Para ChatGPT, Gemini, Canva y otros que aceptan imágenes adjuntas.

```text
Use the attached images as the strict character reference.
[BLOQUE DE IDENTIDAD]
SCENE: BRITI is [action, for example: kneeling and looking at a snail through a violet magnifying glass] in [set, for example: a bright magical forest clearing with violet pompom trees].
EXPRESSION: [for example: curious, one eyebrow raised, small closed smile].
CAMERA: [medium shot], at the character's eye level, 60 mm look, BRITI is the clear focus and fills about half of the frame height.
LIGHT: large soft key light from the upper left, gentle warm fill, thin pink-violet rim light, no harsh shadows.
STYLE: feature-film quality 3D animation, soft plush fur, toy-like rounded shapes, calm and uncluttered background for preschool children. No text.
BODY CHECK: exactly two arms, two legs, one tail, one pair of wings, one bag.
[INSTRUCCIONES NEGATIVAS]
Aspect ratio [16:9].
```

## 3. Instrucciones negativas

Para herramientas que aceptan negaciones en el texto (ChatGPT, Gemini, Canva):

```text
Do not change the face shape, eye colour, fur colour, proportions or fur texture. No extra arms, legs, tails, wings, ears or fingers. No second bag. No missing or moved accessories. No sparkles or stars inside the eyes, no crossed or uneven eyes, no human skin or human hands, no pompoms on the antennae, no bare feet, no realistic animal, no flat 2D look, no scary mood, no dark shadows on the face, no text, no watermark.
```

Lista corta para campos de prompt negativo:

```text
extra limbs, extra tail, second bag, extra wings, missing headphones, missing antennae, pompom antennae, bare feet, amber eyes, sparkles in eyes, deformed eyes, asymmetrical pupils, different face, altered proportions, realistic animal, human hands, flat 2D, dark horror lighting, text, watermark, blurry fur
```

## 4. Midjourney

Sube la referencia y usa su enlace. La referencia de personaje (`--oref`) está documentada para la versión 7.

```text
BRITI, chubby plush 3D creature with violet fur, cream face, huge violet eyes, star-in-bubble antennae, pink and turquoise star headphones, sparkling violet wings, turquoise bag, colourful high-top sneakers, [action], [set], soft key light from upper left, feature-film 3D animation, preschool, calm uncluttered background --oref [URL de la referencia] --ow 400 --ar 16:9 --stylize 100 --v 7 --no extra limbs, second bag, extra tail, pompoms, bare feet, text, watermark
```

- Si pierde parecido, sube `--ow` a 500 o 600. Si la pose sale rígida, bájalo a 250.
- En versiones posteriores a la 7, comprueba en su documentación si `--oref` sigue disponible; puede que debas usar su editor de imágenes.

## 5. Prompt maestro de animación

El video parte siempre de una imagen de Briti ya aprobada. La imagen define el aspecto; el texto solo describe el movimiento.

```text
The character [action, for example: raises one paw and waves twice, then tilts her head with a warm smile]. The antennae sway softly with a slight delay, the wings flutter gently twice, the tail follows the body. Her face, colours, proportions and accessories stay exactly the same from the first to the last frame. Smooth, calm, bouncy 3D animation with soft anticipation and settle. The camera is locked at eye level. The lighting stays constant.
```

### Runway

Su documentación de Gen-4 pide describir lo que debe ocurrir y desaconseja las negaciones, que pueden dar el efecto contrario. Escribe todo en positivo:

```text
Locked camera. The character waves her raised paw twice, blinks once and smiles. Antennae sway softly, wings flutter gently, tail follows. She keeps the same face, the same two arms, the same single bag on her hip and the same colours throughout. Constant soft daylight. Calm 3D animated film style.
```

### Otras plataformas (Kling, Veo, Pika, Luma, Seedance)

Usa el prompt maestro. Si tienen campo negativo, añade: `morphing, face change, colour shift, extra limbs, disappearing accessories, flicker, fast camera, text`.

### Ajustes que reducen fallos

- Clips de 4 a 5 segundos con **una sola acción**. Une varios en la edición.
- Si la herramienta permite fotograma final, dale también una imagen aprobada.
- Evita giros completos: anima frente y espalda por separado con la lámina 01.
- No alargues un clip encima de otro más de una vez: el parecido se degrada.
- La voz se graba aparte. Anima la boca después, con la voz final.

## 6. Acciones listas para usar

| Pose | Texto para `[action]` |
|---|---|
| Saludar | `waves twice with one raised paw, then rests it on her medallion` |
| Saltar | `bends her knees, jumps once with both arms up and lands softly` |
| Bailar | `sways her hips side to side in a gentle rhythm, arms swinging` |
| Caminar | `walks forward with short bouncy steps` |
| Sentarse | `sits down softly and swings her feet` |
| Correr | `runs from left to right with light bouncy steps` |
| Señalar | `looks to the side, points with one paw, then looks back at the viewer` |
| Aplaudir | `claps three times softly in front of her chest` |
| Sostener | `holds a glass jar with a glowing star and looks at it with wonder` |
| Mirar a cámara | `looks at the viewer, blinks slowly and smiles` |

## 7. Escenarios vacíos

```text
Empty environment for a preschool 3D animated series, no characters, no text. [Set description]. Clear open space in the centre for a character, rounded shapes, uncluttered, soft light from the upper left, background slightly paler than the foreground. Palette: violet, magenta, turquoise, star yellow, cream. Feature-film quality 3D render, child-height camera. Aspect ratio 16:9.
```

## 8. Flujo recomendado

1. Genera la imagen fija con las dos referencias adjuntas.
2. Pásala por el control de consistencia de la ficha.
3. Corrige con una edición dirigida: «change only…», en vez de repetir desde cero.
4. Anima la imagen aprobada.
5. Revisa primer, medio y último fotograma.
6. Archiva la imagen buena y úsala como referencia en escenas parecidas.
