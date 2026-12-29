"""Monta «Briti y la estrella traviesa» con la voz de Briti: amplía a 1080x1920, coloca cada frase,
baja la música debajo de la voz y añade textos y logo.   Uso: python3 montar_estrella.py"""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
A = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp()
VOZ = f'{A}/voz/briti_presentacion.wav'
# (inicio y fin en la grabación, segundo del video donde entra, texto)
FRASES = [(1.00, 2.98, 0.95, '¡Hola, hola, destellitos!'), (3.42, 4.90, 3.95, 'Soy Briti…'), (5.56, 7.40, 12.85, '¿Listos para descubrir?')]
DUR, LOGO = 17.2, 14.85
f = ImageFont.truetype(f'{A}/fuentes/Baloo2-ExtraBold.ttf', 88)
for i, (*_, t) in enumerate(FRASES):
    im = Image.new('RGBA', (1080, 200)); ImageDraw.Draw(im).text((540, 100), t, font=f, anchor='mm', fill='white', stroke_width=12, stroke_fill=(88, 13, 145)); im.save(f'{T}/{i}.png')
l = Image.open(f'{A}/../laminas/logo-briti.png').convert('RGBA'); l.resize((430, int(430*l.height/l.width)), Image.LANCZOS).save(f'{T}/logo.png')
ent = ['-i', f'{A}/estrella_original.mp4']
for n in ['0', '1', '2', 'logo']: ent += ['-loop', '1', '-framerate', '24', '-t', str(DUR), '-i', f'{T}/{n}.png']
ent += ['-i', VOZ]
g = f'[0:v]scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=5:5:0.5,fps=24,tpad=stop_mode=clone:stop_duration=3,trim=0:{DUR},setsar=1[v0];'
for i, (c0, c1, a, _) in enumerate(FRASES):
    b = a+c1-c0+.1
    g += f"[{i+1}:v]fade=in:st={a}:d=0.12:alpha=1,fade=out:st={b-.15:.2f}:d=0.15:alpha=1[t{i}];[v{i}][t{i}]overlay=0:'1600+26*exp(-9*max(t-{a},0))*cos(16*(t-{a}))':enable='between(t,{a},{b:.2f})'[v{i+1}];"
g += f"[4:v]fade=in:st={LOGO}:d=0.2:alpha=1[lg];[v3][lg]overlay=(W-w)/2:'1535+60*exp(-6*max(t-{LOGO},0))*cos(12*(t-{LOGO}))':enable='gte(t,{LOGO})'[v];"
g += '[5:a]loudnorm=I=-16:TP=-2,aresample=48000,aformat=channel_layouts=stereo,asplit=3'+''.join(f'[p{i}]' for i in range(3))+';'
for i, (c0, c1, a, _) in enumerate(FRASES):
    g += f'[p{i}]atrim={c0}:{c1},asetpts=PTS-STARTPTS,afade=in:d=0.04,afade=out:st={c1-c0-.08:.2f}:d=0.08,adelay={int(a*1000)}:all=1[q{i}];'
g += f'[q0][q1][q2]amix=3:normalize=0,apad,atrim=0:{DUR},asplit[z][k];'
g += f'[0:a]aresample=48000,volume=6dB,afade=out:st=14.2:d=0.85,apad,atrim=0:{DUR}[m];[m][k]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400[mb];'
g += '[mb][z]amix=2:normalize=0,loudnorm=I=-15:TP=-1.5[a]'
sal = f'{A}/briti_estrella_con-voz.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-filter_complex', g, '-map', '[v]', '-map', '[a]', '-t', str(DUR), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', sal], check=True); print(sal)
