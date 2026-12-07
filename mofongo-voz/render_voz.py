"""Mofongo con la voz de Bri: respeta su corte y su voz, y le pone encima los efectos de la carpeta
«Efectos de videos» (Planner, Notas de iPhone, Resaltador, subtítulos) con el estilo de Tambor Media.
Uso: python3 render_voz.py <video_con_voz.mov> <carpeta_trabajo> <carpeta_efectos_sonido>
  <carpeta_efectos_sonido> = los clips de Drive «Efectos de sonido» (ver ../mofongo-receta/sfx_carpeta.py)
Sale entregas/Bri_Mofongo_Voz_9x16.mp4
"""
import json, os, re, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(D, '..', 'mofongo-receta')  # textos.js, musica.py y fuentes compartidos
src, work, efx = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(work, exist_ok=True)
cfg = json.load(open(os.path.join(D, 'edicion.json')))
tr = json.load(open(os.path.join(D, 'transcripcion.json')))['palabras']
FPS = 30


def run(cmd):
    print(' '.join(cmd[:6]), '...')
    subprocess.run(cmd, check=True)


total = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                             capture_output=True, text=True).stdout)
total = int(total * FPS) / FPS

# 1) subtítulos: grupos de hasta 3 palabras / 20 letras, se corta en la puntuación
subs, g = [], []
def cerrar(sig_t):
    if g:
        subs.append({'desde': g[0]['t'], 'hasta': round(min(g[-1]['f'] + 0.35, sig_t), 3),
                     'palabras': [{'w': x['w'], 't': x['t']} for x in g]})
        g.clear()
for i, w in enumerate(tr):
    limpio = re.sub(r'[.,]$', '', w['w'])
    if g and (len(g) == 3 or len(' '.join(x['w'] for x in g)) + len(limpio) > 20 or w['t'] - g[-1]['f'] > 0.6):
        cerrar(w['t'])
    g.append({'w': limpio, 't': w['t'], 'f': w['f']})
    if w['w'][-1] in '.,':
        cerrar(tr[i + 1]['t'] if i + 1 < len(tr) else total)
cerrar(total)

tlp = os.path.join(work, 'linea_tiempo.json')
json.dump({'total': total, 'fps': FPS, 'textos': cfg['textos'], 'subs': subs, 'cortes': cfg['cortes']},
          open(tlp, 'w'), ensure_ascii=False)

# 2) video: 1080x1920 30 fps con el mismo color cálido del primer mofongo
GRADE = ('eq=contrast=1.06:saturation=1.10:gamma=1.02,'
         'colorbalance=rs=0.015:bs=-0.025:rm=0.02:gm=0.005:bm=-0.025:rh=0.01:bh=-0.01,unsharp=5:5:0.35')
base = os.path.join(work, 'base.mp4')
if not os.path.exists(base):
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf',
         f'scale=1080:1920:flags=lanczos,fps={FPS},{GRADE},fade=t=in:d=0.2,fade=t=out:st={total - 0.4}:d=0.4',
         '-frames:v', str(round(total * FPS)), '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', base])

# 3) textos y efectos
frames = os.path.join(work, 'texto_frames')
subprocess.run(['rm', '-rf', frames]); os.makedirs(frames)
run(['node', os.path.join(R, 'textos.js'), tlp, frames])
ui, mus, voz = (os.path.join(work, n) for n in ('fx_ui.wav', 'musica.wav', 'voz.wav'))
run([sys.executable, os.path.join(D, 'sfx_voz.py'), tlp, os.path.join(frames, 'teclas.json'), ui, efx])
run([sys.executable, os.path.join(R, 'musica.py'), f'{total}', mus])

# 4) voz limpia al frente; la música baja sola cuando Bri habla (sidechain); −14 LUFS
run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-af',
     'highpass=f=80,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=3:attack=8:release=120:makeup=4dB,aresample=48000', '-ac', '2', voz])
mezcla = os.path.join(work, 'audio.wav')
fc = ('[1:a]volume=0.22[m];[0:a]asplit=2[v][vsc];[m][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];'
      '[2:a]volume=0.4[u];[v][md][u]amix=inputs=3:normalize=0:duration=first,'
      f'atrim=0:{total},afade=t=out:st={total - 0.6}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000')
run(['ffmpeg', '-v', 'error', '-y', '-i', voz, '-i', mus, '-i', ui, '-filter_complex', fc, mezcla])

os.makedirs(os.path.join(D, 'entregas'), exist_ok=True)
out = os.path.join(D, 'entregas', 'Bri_Mofongo_Voz_9x16.mp4')
run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-framerate', str(FPS), '-i', os.path.join(frames, 'f%05d.png'),
     '-i', mezcla, '-filter_complex', '[0:v][1:v]overlay=format=auto[v]', '-map', '[v]', '-map', '2:a',
     '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
     '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out])
print('Listo:', out, f'{total:.2f} s')
