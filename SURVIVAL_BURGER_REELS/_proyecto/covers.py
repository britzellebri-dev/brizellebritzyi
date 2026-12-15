import subprocess, os
from PIL import Image
from engine import *
OUT = '/home/user/brizellebritzyi/SURVIVAL_BURGER_REELS'
os.makedirs(f'{OUT}/portadas', exist_ok=True)
C = [  # reel, time in clean version, lines
    (1, 19.5, [('SÚBELE', 'bold', 130, (255, 255, 255), None), ('EL VOLUMEN', 'bold', 130, (255, 255, 255), None)]),
    (2, 2.5, [('Detalle', 'play', 120, SAND, 600), ('por detalle.', 'play', 120, SAND, 600)]),
    (3, 8.5, [('POV:', 'bold', 120, (255, 255, 255), None), ('YA SABES', 'bold', 120, (255, 255, 255), None), ('QUÉ PEDIR', 'bold', 120, (255, 255, 255), None)]),
    (4, 1.0, [('ME TRAJERON', 'bold', 118, (255, 255, 255), None), ('ESTO', 'bold', 170, (255, 255, 255), None)]),
]
for n, t, lines in C:
    src = f'{OUT}/clean/SURVIVAL_BURGER_REEL_0{n}_SIN_TEXTO.mp4'
    fr = f'{S}/work/cov{n}.png'
    run(f'ffmpeg -v error -y -ss {t} -i "{src}" -frames:v 1 "{fr}"')
    txt = text_png(f'{S}/work/covtxt{n}.png', lines, 360, spacing=18)
    im = Image.open(fr).convert('RGBA'); im.alpha_composite(Image.open(txt))
    im.convert('RGB').save(f'{OUT}/portadas/PORTADA_REEL_0{n}.jpg', quality=92)
print('ok')
