"""Arma el mofongo 9:16 a partir del original y edicion.json.
Uso: python3 render.py <original.mov> [carpeta_trabajo] [carpeta_efectos]
Con carpeta_efectos (los clips de Drive «Efectos de sonido», ver sfx_carpeta.py) usa esos sonidos;
sin ella, usa los efectos sintetizados de sfx.py.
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

# 2) cada toma a 30 fps con su velocidad, zoom suave y color (se guardan en caché por parámetros)
FLASH = {'resultado'}  # destello breve al revelar el plato, junto con el riser
parts, inicio, tomas = [], 0.0, []
for t in cfg['tomas']:
    D_ = t['dur']
    key = f"{t['id']}_{t['src']}_{D_}_{t['vel']}_{t['z0']}_{t['z1']}_{t['cy']}".replace('.', 'p')
    o = os.path.join(work, f'p_{key}.mp4')
    parts.append(o)
    nf = round(D_ * FPS)
    tomas.append(dict(t, inicio=inicio)); inicio += nf / FPS
    if os.path.exists(o):
        continue
    srcdur = D_ * t['vel'] + 0.2
    z = f"({t['z0']}+({t['z1']}-{t['z0']})*min(t/{D_},1))"
    flash = ",eq=brightness='0.22*max(0,1-t/0.3)':eval=frame" if t['id'] in FLASH else ''
    vf = (f"setpts=(PTS-STARTPTS)/{t['vel']},fps={FPS},{GRADE}{flash},"
          f"scale=w='2*trunc(1080*{z}/2)':h='2*trunc(1920*{z}/2)':eval=frame:flags=bicubic,"
          f"crop=1080:1920:(iw-1080)/2:(ih-1920)*{t['cy']},setsar=1,"
          f"trim=duration={D_}")
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t['src']), '-t', f'{srcdur:.3f}', '-i', proxy, '-vf', vf,
         '-frames:v', str(nf), '-c:v', 'libx264', '-preset', 'medium', '-crf', '12',
         '-pix_fmt', 'yuv420p', o])

lst = os.path.join(work, 'lista.txt')
open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
total = inicio
T = {t['id']: t for t in tomas}
fin = {t['id']: t['inicio'] + round(t['dur'] * FPS) / FPS for t in tomas}

# línea de tiempo de los textos
textos = []
for tx in cfg['textos']:
    d = T[tx['de']]['inicio'] + tx.get('+ini', 0.0)
    h = fin[tx['a']] - tx.get('-fin', 0.0)
    x = dict(tx, desde=round(d, 3), hasta=round(h, 3))
    if 'items' in tx:  # lista: cada ingrediente se marca al empezar su toma
        x['items'] = [{'t': round(T[toma]['inicio'] + 0.2, 3), 'texto': txt} for toma, txt in tx['items']]
    textos.append(x)
tlp = os.path.join(work, 'linea_tiempo.json')
json.dump({'total': total, 'fps': FPS, 'tomas': tomas, 'textos': textos}, open(tlp, 'w'), ensure_ascii=False)

# 3) textos (PNG transparentes) y efectos de sonido
frames = os.path.join(work, 'texto_frames')
subprocess.run(['rm', '-rf', frames]); os.makedirs(frames)
run(['node', os.path.join(D, 'textos.js'), tlp, frames])
ui, coc, mus = (os.path.join(work, n) for n in ('fx_ui.wav', 'fx_cocina.wav', 'musica.wav'))
efx = sys.argv[3] if len(sys.argv) > 3 else None
run([sys.executable, os.path.join(D, 'sfx_carpeta.py' if efx else 'sfx.py'), tlp,
     os.path.join(frames, 'teclas.json'), ui, coc] + ([efx] if efx else []))
run([sys.executable, os.path.join(D, 'musica.py'), f'{total}', mus])


def mezcla(salida, con_ui):
    # música baja, sonidos de cocina al frente, efectos de interfaz entre medio; −14 LUFS para redes
    ins = ['-i', mus, '-i', coc] + (['-i', ui] if con_ui else [])
    n = 3 if con_ui else 2
    fc = ('[0:a]volume=0.32[m];[1:a]volume=0.75[c];' + ('[2:a]volume=0.55[u];' if con_ui else '') +
          ''.join(f'[{x}]' for x in (['m', 'c', 'u'] if con_ui else ['m', 'c'])) +
          f'amix=inputs={n}:normalize=0:duration=first,atrim=0:{total},afade=t=out:st={total - 0.6}:d=0.6,'
          'loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000')
    run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, salida])


a_txt, a_lim = os.path.join(work, 'audio_textos.wav'), os.path.join(work, 'audio_limpia.wav')
mezcla(a_txt, True); mezcla(a_lim, False)

# 4) versión limpia (sin textos ni efectos de interfaz)
os.makedirs(os.path.join(D, 'entregas'), exist_ok=True)
base = os.path.join(work, 'base.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
     '-vf', f'fade=t=in:d=0.2,fade=t=out:st={total - 0.4}:d=0.4', '-c:v', 'libx264', '-preset', 'medium',
     '-crf', '12', '-pix_fmt', 'yuv420p', '-r', str(FPS), base])
ENC = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart']
limpia = os.path.join(D, 'entregas', 'Bri_Mofongo_Limpia_9x16.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-i', a_lim, '-map', '0:v', '-map', '1:a'] + ENC + [limpia])

# 5) versión con textos
con = os.path.join(D, 'entregas', 'Bri_Mofongo_Textos_9x16.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-framerate', str(FPS), '-i', os.path.join(frames, 'f%05d.png'),
     '-i', a_txt, '-filter_complex', '[0:v][1:v]overlay=format=auto[v]', '-map', '[v]', '-map', '2:a'] + ENC + [con])
print('Listo:', con, limpia, f'{total:.2f} s')
