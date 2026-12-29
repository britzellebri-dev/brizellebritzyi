"""Monta «Briti y la estrella traviesa»: amplía a 1080x1920, añade textos, logo y volumen parejo.
  python3 montar_estrella.py [voz.wav]   (la voz empieza en el segundo 0 y la música baja debajo)"""
import os, sys, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp()
TEXTOS = [(.25, 2.8, '¿Qué hay en mi nariz?'), (3.2, 6.6, '¡Ven aquí, estrellita!'), (10.3, 12.2, '¡Te atrapé!')]
f = ImageFont.truetype(f'{A}/fuentes/Baloo2-ExtraBold.ttf', 88)
for i, (_, _, t) in enumerate(TEXTOS):
    im = Image.new('RGBA', (1080, 200)); ImageDraw.Draw(im).text((540, 100), t, font=f, anchor='mm', fill='white', stroke_width=12, stroke_fill=(88, 13, 145)); im.save(f'{T}/{i}.png')
l = Image.open(f'{A}/../laminas/logo-briti.png').convert('RGBA'); l.resize((430, int(430*l.height/l.width)), Image.LANCZOS).save(f'{T}/logo.png')
DUR = 17.0; voz = sys.argv[1] if len(sys.argv) > 1 else None
ent = ['-i', f'{A}/estrella_original.mp4']
for n in ['0', '1', '2', 'logo']: ent += ['-loop', '1', '-framerate', '24', '-t', str(DUR), '-i', f'{T}/{n}.png']
if voz: ent += ['-i', voz]
g = f'[0:v]scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=5:5:0.5,fps=24,tpad=stop_mode=clone:stop_duration=3,trim=0:{DUR},setsar=1[v0];'
for i, (a, b, _) in enumerate(TEXTOS):
    g += f"[{i+1}:v]fade=in:st={a}:d=0.12:alpha=1,fade=out:st={b-.15:.2f}:d=0.15:alpha=1[t{i}];[v{i}][t{i}]overlay=0:'1600+26*exp(-9*max(t-{a},0))*cos(16*(t-{a}))':enable='between(t,{a},{b})'[v{i+1}];"
g += "[4:v]fade=in:st=14.2:d=0.2:alpha=1[lg];[v3][lg]overlay=(W-w)/2:'1535+60*exp(-6*max(t-14.2,0))*cos(12*(t-14.2))':enable='gte(t,14.2)'[v];"
m = f'[0:a]aresample=48000,afade=out:st=14.2:d=0.85,apad,atrim=0:{DUR}'
if voz: g += m+f'[m];[{5}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{DUR},asplit[z][k];[m][k]sidechaincompress=threshold=0.03:ratio=6:release=350[mb];[mb][z]amix=2:normalize=0,loudnorm=I=-16:TP=-1.5[a]'
else: g += m+',loudnorm=I=-16:TP=-1.5[a]'
sal = f'{A}/briti_estrella_'+('con-voz' if voz else 'sin-voz')+'.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-filter_complex', g, '-map', '[v]', '-map', '[a]', '-t', str(DUR), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', sal], check=True); print(sal)
