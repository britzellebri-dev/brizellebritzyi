"""Arma el mofongo 9:16 a partir del original y edicion.json.
Uso: python3 render.py <original.mov> [carpeta_trabajo]
Salen en entregas/: Bri_Mofongo_Textos_9x16.mp4 y Bri_Mofongo_Limpia_9x16.mp4
"""
import json, os, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
work = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, '.trabajo')
os.makedirs(work, exist_ok=True)
cfg = json.load(open(os.path.join(D, 'edicion.json')))
FPS = 30


def run(cmd):
    print(' '.join(cmd[:6]), '...')
    subprocess.run(cmd, check=True)


# 1) proxy 1080x1920 60 fps con fotogramas clave frecuentes (cortes exactos)
proxy = os.path.join(work, 'proxy60.mp4')
if not os.path.exists(proxy):
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf', 'scale=1080:1920:flags=lanczos',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-g', '30', '-pix_fmt', 'yuv420p', proxy])

# corrección de color cálida y natural: algo de contraste, saturación moderada, medios tonos tibios
GRADE = ('eq=contrast=1.06:saturation=1.10:gamma=1.02,'
         'colorbalance=rs=0.015:bs=-0.025:rm=0.02:gm=0.005:bm=-0.025:rh=0.01:bh=-0.01,'
         'unsharp=5:5:0.35')

# 2) cada toma a 30 fps con su velocidad, zoom suave y color
parts = []
for i, t in enumerate(cfg['tomas']):
    o = os.path.join(work, f'p{i:02d}.mp4')
    parts.append(o)
    srcdur = t['dur'] * t['vel'] + 0.2
    D_ = t['dur']
    z = f"({t['z0']}+({t['z1']}-{t['z0']})*min(t/{D_},1))"
    vf = (f"setpts=(PTS-STARTPTS)/{t['vel']},fps={FPS},{GRADE},"
          f"scale=w='2*trunc(1080*{z}/2)':h='2*trunc(1920*{z}/2)':eval=frame:flags=bicubic,"
          f"crop=1080:1920:(iw-1080)/2:(ih-1920)*{t['cy']},setsar=1,"
          f"trim=duration={D_}")
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t['src']), '-t', f'{srcdur:.3f}', '-i', proxy, '-vf', vf,
         '-frames:v', str(round(D_ * FPS)), '-c:v', 'libx264', '-preset', 'medium', '-crf', '12',
         '-pix_fmt', 'yuv420p', o])

lst = os.path.join(work, 'lista.txt')
open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
total = sum(round(t['dur'] * FPS) for t in cfg['tomas']) / FPS

# 3) audio: música + chisporroteo suave bajo la toma de la sartén (lo único que se ve sonar)
mus = os.path.join(work, 'musica.wav')
run([sys.executable, os.path.join(D, 'musica.py'), f'{total}', mus])
t_pollo = 0.0
for t in cfg['tomas']:
    if t['id'] == 'pollo':
        break
    t_pollo += round(t['dur'] * FPS) / FPS
pollo_dur = next(t['dur'] for t in cfg['tomas'] if t['id'] == 'pollo')
audio = os.path.join(work, 'audio.wav')
af = (f"anoisesrc=d={pollo_dur + 0.4}:c=pink:r=48000:a=0.5,highpass=f=2500,lowpass=f=9000,"
      f"volume='0.35+0.65*gt(random(0),0.97)':eval=frame,"
      f"afade=t=in:d=0.25,afade=t=out:st={pollo_dur - 0.1}:d=0.4,adelay={int((t_pollo - 0.1) * 1000)}|{int((t_pollo - 0.1) * 1000)},"
      f"aformat=channel_layouts=stereo,volume=0.35[siz];"
      f"[0:a]volume=1.0[m];[m][siz]amix=inputs=2:normalize=0:duration=first,"
      f"afade=t=in:d=0.15,atrim=0:{total},loudnorm=I=-16:TP=-1.5:LRA=11")
run(['ffmpeg', '-v', 'error', '-y', '-i', mus, '-filter_complex', af.replace('anoisesrc', 'anoisesrc', 1),
     '-ar', '48000', audio])

# 4) versión limpia
os.makedirs(os.path.join(D, 'entregas'), exist_ok=True)
limpia = os.path.join(D, 'entregas', 'Bri_Mofongo_Limpia_9x16.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', audio,
     '-vf', f'fade=t=in:d=0.2,fade=t=out:st={total - 0.4}:d=0.4',
     '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
     '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', limpia])

# 5) versión con textos: cada PNG entra y sale con un fundido corto
inputs = ['-loop', '1', '-t', f'{total}', '-i', os.path.join(D, 'textos', 'sombra.png')]
chain = [f"[0:v][1:v]overlay[s]"]
prev = 's'
for i, tx in enumerate(cfg['textos']):
    png = os.path.join(D, 'textos', f't{i:02d}.png')
    inputs += ['-loop', '1', '-t', f"{total}", '-i', png]
    a, b = tx['desde'], tx['hasta']
    fin = 0.18 if a > 0 else 0.0
    chain.append(f"[{i + 2}:v]format=rgba,fade=t=in:st={a}:d={fin or 0.01}:alpha=1,"
                 f"fade=t=out:st={b - 0.15}:d=0.15:alpha=1[x{i}]")
    chain.append(f"[{prev}][x{i}]overlay=enable='between(t,{a},{b})'[v{i}]")
    prev = f'v{i}'
textos = os.path.join(D, 'entregas', 'Bri_Mofongo_Textos_9x16.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-i', limpia] + inputs +
    ['-filter_complex', ';'.join(chain), '-map', f'[{prev}]', '-map', '0:a',
     '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
     '-c:a', 'copy', '-movflags', '+faststart', textos])
print('Listo:', textos, limpia, f'{total:.1f} s')
