# Navidad · PEACE ✌️

Animación vertical 9:16 (1080×1920, 30 fps, 7 s, loop perfecto) hecha a partir de la ilustración original, sin redibujarla.

- **Personaje**: la propia imagen se mueve con deformaciones suaves: inclinación y leve asentimiento de cabeza, cabello que se mece, celular que se mueve en la mano y respiración. Cara, cuerpo, ropa, tenis y celular no se redibujan.
- **Fondo**: destellos que titilan, partículas doradas que suben lento, guirnalda de luces navideñas de colores, bokeh en los bordes, brillo en los copos de nieve y un barrido de luz sobre las líneas verticales.

Pendiente: el guiño y el signo de PEACE necesitan dibujo nuevo (o un modelo de imagen a vídeo); con código solo se puede mover lo que ya existe en la ilustración.

## Regenerar

```bash
cd src && python3 animar.py   # escribe ../Navidad-peace_9x16.mp4 (~2,5 min)
```

Requiere Python 3 con numpy y Pillow, y ffmpeg.
