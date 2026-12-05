"""Edita «Steak y papas» desde los originales del iPhone (4K vertical, 60 fps).

    RAW=/ruta/a/los/MOV python3 build.py

Salida en entregas/:
    SteakYPapas_Reel_Textos_9x16.mp4   (con textos)
    SteakYPapas_Reel_Limpia_9x16.mp4   (sin textos)

Qué hace, toma por toma (edl.json):
  - recorta y encuadra sobre el 4K (push-in suave), así el recorte 9:16 sigue a 1080x1920 nativo;
  - cámara lenta real desde 60 fps y speed ramps (rampa de velocidad continua, sin saltos);
  - corrección de color cálida y natural, contraste suave, nitidez de textura;
  - audio original de cada toma (chisporroteo, cuchillo, sartén): limpio, nivelado y con microfundidos;
  - base musical suave por debajo (musica.py) y volumen final a -14 LUFS para Reels.
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('RAW', os.path.join(HERE, 'raw'))
BUILD = os.path.join(HERE, 'build')
OUT = os.path.join(HERE, 'entregas')
SR = 48000
W, H = 1080, 1920
FONT_TITLE = os.path.join(HERE, 'fonts', 'Poppins-SemiBold.ttf')
FONT_ITALIC = os.path.join(HERE, 'fonts', 'PlayfairDisplay-Italic.ttf')
BLANCO, BEIGE = (247, 245, 242), (232, 216, 181)

EDL = json.load(open(os.path.join(HERE, 'edl.json')))
FPS = EDL['fps']
HB = 60 / EDL['bpm'] / 2          # una corchea a 90 BPM = 1/3 s


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"falló: {' '.join(cmd)}\n{r.stderr[-3000:]}")
    return r


# ---------- tiempo: velocidad constante o rampa lineal de velocidad ----------
def profile(s):
    a = s['speed']
    t1, t2, b = s.get('ramp', [0, 0, a])
    return a, t1, t2, b


def out_time(s, t):
    """Tiempo en pantalla para el segundo t del material (integral de dt/velocidad)."""
    a, t1, t2, b = profile(s)
    if a == b:
        return t / a
    k = (b - a) / (t2 - t1)
    if t < t1:
        return t / a
    if t < t2:
        return t1 / a + np.log((a + k * (t - t1)) / a) / k
    return t1 / a + np.log(b / a) / k + (t - t2) / b


def setpts_expr(s):
    a, t1, t2, b = profile(s)
    if a == b:
        return f'(PTS-STARTPTS)/{a}'
    k = (b - a) / (t2 - t1)
    c2 = t1 / a + np.log(b / a) / k
    u = '(T-STARTT)'
    return (f"if(lt({u},{t1}),{u}/{a},if(lt({u},{t2}),{t1 / a}+log(({a}+{k}*({u}-{t1}))/{a})/{k},"
            f"{c2}+({u}-{t2})/{b}))/TB")


def source_len(s, dur):
    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if out_time(s, mid) < dur else (lo, mid)
    return hi


# ---------- vídeo de cada toma ----------
GRADE = ("eq=contrast=1.06:saturation=1.07:gamma={g},"
         "colorbalance=rs=0.015:bs=-0.02:rm=0.03:gm=0.005:bm=-0.035:rh=0.01:bh=-0.015,"
         "curves=all='0/0 0.07/0.05 0.5/0.5 0.93/0.96 1/1',"
         "unsharp=5:5:0.45:5:5:0,vignette=angle=0.32")


def render_video(i, s, dur):
    n = int(round(dur * FPS))
    L = source_len(s, dur) + 0.15
    z0, z1 = s['z']
    cx, cy = s['c']
    e = f"(on/{max(n - 1, 1)})"
    ease = f"({e}*{e}*(3-2*{e}))"
    zoom = f"{z0}+({z1}-{z0})*{ease}"
    x = f"max(0,min(iw-iw/zoom,{cx}*iw-iw/zoom/2))"
    y = f"max(0,min(ih-ih/zoom,{cy}*ih-ih/zoom/2))"
    vf = (f"setpts='{setpts_expr(s)}',fps={FPS},"
          f"zoompan=z='{zoom}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},"
          + GRADE.format(g=s.get('gamma', 1.0)) + ",format=yuv420p")
    out = os.path.join(BUILD, f'v{i:02d}.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s['in']), '-t', f'{L:.3f}',
         '-i', os.path.join(RAW, s['clip'] + '.MOV'), '-an', '-vf', vf, '-frames:v', str(n),
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-r', str(FPS), out])
    return out


# ---------- audio de cada toma ----------
def tempo_chain(sp):
    f = []
    while sp < 0.5:
        f.append('atempo=0.5')
        sp /= 0.5
    f.append(f'atempo={sp:.4f}')
    return ','.join(f)


def read_audio(clip, start, length, speed):
    tmp = os.path.join(BUILD, '_a.wav')
    af = f"aresample={SR},highpass=f=70,afftdn=nr=8:nf=-50,{tempo_chain(speed)}"
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.3f}', '-t', f'{length:.3f}',
         '-i', os.path.join(RAW, clip + '.MOV'), '-vn', '-ac', '2', '-af', af, tmp])
    x, _ = sf.read(tmp, dtype='float32')
    return x if x.ndim == 2 else np.stack([x, x], 1)


def render_audio(s, dur):
    a, t1, t2, b = profile(s)
    n = int(round(dur * SR))
    if a == b:
        x = read_audio(s['clip'], s['in'], source_len(s, dur) + 0.1, a)
    else:
        tm = (t1 + t2) / 2
        p1 = read_audio(s['clip'], s['in'], tm, a)
        p2 = read_audio(s['clip'], s['in'] + tm, source_len(s, dur) - tm + 0.1, b)
        f = int(0.03 * SR)
        r = np.linspace(0, 1, f)[:, None]
        x = np.concatenate([p1[:-f], p1[-f:] * (1 - r) + p2[:f] * r, p2[f:]])
    x = np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]
    return x


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


# ---------- textos ----------
def text_png(path, lines):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # degradado oscuro arriba para que el texto se lea sin tapar la comida
    grad = Image.new('L', (1, 620))
    for yy in range(620):
        grad.putpixel((0, yy), int(150 * (1 - yy / 620) ** 1.6))
    shade = Image.new('RGBA', (W, 620), (10, 8, 6, 255))
    shade.putalpha(grad.resize((W, 620)))
    img.alpha_composite(shade)
    txt = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    for text, font, size, color, y in lines:
        f = ImageFont.truetype(font, size)
        w = d.textlength(text, font=f)
        d.text(((W - w) / 2, y), text, font=f, fill=color + (255,))
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    shadow.putalpha(txt.getchannel('A').point(lambda v: int(v * 0.55)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(shadow, (0, 3))
    img.alpha_composite(txt)
    img.save(path)


def main():
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    tomas = EDL['tomas']
    durs = [s['hb'] * HB for s in tomas]
    starts = np.concatenate([[0], np.cumsum(durs)[:-1]])
    total = float(sum(durs))
    print(f'{len(tomas)} tomas, {total:.2f} s')

    # vídeo
    vids = []
    for i, (s, d) in enumerate(zip(tomas, durs)):
        print(f'  {i + 1:2d}/{len(tomas)} {s["id"]:16s} {s["clip"]} @{s["in"]}s  {d:.2f}s')
        vids.append(render_video(i, s, d))
    lst = os.path.join(BUILD, 'lista.txt')
    open(lst, 'w').write(''.join(f"file '{v}'\n" for v in vids))
    video = os.path.join(BUILD, 'video.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video])

    # audio: ASMR original por toma, nivelado; microfundidos en cada corte
    N = int(round(total * SR))
    asmr = np.zeros((N, 2), np.float32)
    for s, d, t0 in zip(tomas, durs, starts):
        x = render_audio(s, d)
        g = np.clip(-21 + s.get('gain_db', 0) - rms_db(x), -12, 14)
        x = x * 10 ** (g / 20)
        f = int(0.012 * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        i0 = int(round(t0 * SR))
        asmr[i0:i0 + len(x)] += x[: N - i0]
    # fondo de chisporroteo real (de la misma cocción) bajo el emplatado, que está en silencio
    k = [s['id'] for s in tomas].index('emplatado')
    t_bed = starts[k]
    bed = read_audio('IMG_5692', 0.3, 8.3, 1.0)
    bed_len = int((total - t_bed) * SR)
    reps = int(np.ceil(bed_len / len(bed)))
    bed = np.concatenate([bed] * reps)[:bed_len]
    bed *= 10 ** ((-33 - rms_db(bed)) / 20)
    fi, fo = int(0.25 * SR), int(1.5 * SR)
    bed[:fi] *= np.linspace(0, 1, fi)[:, None]
    bed[-fo:] *= np.linspace(1, 0, fo)[:, None]
    asmr[int(t_bed * SR):int(t_bed * SR) + len(bed)] += bed
    # música: base suave muy por debajo del ASMR
    mpath = os.path.join(BUILD, 'musica.wav')
    run([sys.executable, os.path.join(HERE, 'musica.py'), f'{total:.3f}', mpath])
    mus, _ = sf.read(mpath, dtype='float32')
    mus = np.pad(mus, ((0, max(0, N - len(mus))), (0, 0)))[:N]
    mus *= 10 ** ((-36 - rms_db(mus)) / 20)
    end = int(0.4 * SR)
    mix = asmr + mus
    mix[-end:] *= np.linspace(1, 0, end)[:, None]
    mix_path = os.path.join(BUILD, 'mezcla.wav')
    sf.write(mix_path, mix / max(1.0, np.abs(mix).max() / 0.95), SR, subtype='FLOAT')

    # textos (sólo en la versión con textos)
    t_hook = os.path.join(BUILD, 'texto_gancho.png')
    t_end = os.path.join(BUILD, 'texto_cierre.png')
    text_png(t_hook, [('Steak y papas', FONT_TITLE, 96, BLANCO, 240),
                      ('jugoso por dentro, dorado por fuera', FONT_ITALIC, 52, BEIGE, 368)])
    text_png(t_end, [('¿Te lo comerías?', FONT_TITLE, 80, BLANCO, 250),
                     ('Guárdalo para tu próximo antojo', FONT_ITALIC, 50, BEIGE, 360)])
    t_close = starts[-1] + 0.35

    enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
           '-r', str(FPS), '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '256k', '-ar', str(SR), '-movflags', '+faststart']
    base = 'SteakYPapas_Reel'
    limpia = os.path.join(OUT, f'{base}_Limpia_9x16.mp4')
    textos = os.path.join(OUT, f'{base}_Textos_9x16.mp4')
    # volumen para redes: -14 LUFS, pico -1.5 dBTP (dos pasadas)
    m = run(['ffmpeg', '-hide_banner', '-nostats', '-i', mix_path, '-af',
             'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'])
    js = json.loads(m.stderr[m.stderr.rindex('{'):])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:"
          f"linear=true,aresample={SR}")
    run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', mix_path, '-map', '0:v', '-map', '1:a',
         '-af', ln, *enc, '-t', f'{total:.3f}', limpia])
    fc = (f"[2:v]format=rgba,fade=in:st=0.2:d=0.35:alpha=1,fade=out:st=2.75:d=0.35:alpha=1[a];"
          f"[3:v]format=rgba,fade=in:st={t_close:.2f}:d=0.4:alpha=1[b];"
          f"[0:v][a]overlay=0:0:shortest=1[v1];[v1][b]overlay=0:0:shortest=1[v]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', mix_path,
         '-loop', '1', '-t', f'{total:.3f}', '-i', t_hook,
         '-loop', '1', '-t', f'{total:.3f}', '-i', t_end,
         '-filter_complex', fc, '-map', '[v]', '-map', '1:a', '-af', ln, *enc, '-t', f'{total:.3f}', textos])
    print('Listo:', textos, limpia)


if __name__ == '__main__':
    main()
