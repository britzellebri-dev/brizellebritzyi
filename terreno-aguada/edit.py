"""Terreno en Aguada · edición vertical 9:16 con identidad Tambor Media.

  SRC=<video original .mov> python3 edit.py [--limpia]  ->  out/picture.mp4 (o out/picture_limpia.mp4)

Toda la imagen se arma aquí, fotograma a fotograma (30 fps, 1080x1920): selección y reorden de tomas, punch-ins,
speed ramp + whip al dron, cámara lenta con fundido de fotogramas, corrección de color suave, subtítulos palabra
por palabra, tarjetas cinéticas (937 m² / $60,000) y tarjeta final. El sonido se arma en mix.py.
"""
import os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('SRC', os.path.join(HERE, 'src', 'original.mov'))
LIMPIA = '--limpia' in sys.argv
W, H, FPS = 1080, 1920, 30
DUR = 17.6
FONT = os.path.join(HERE, 'fonts', 'Poppins-SemiBold.ttf')
LOGO = os.path.join(HERE, 'assets', 'tambor-logo.png')

# Tambor Media
NEGRO = (15, 15, 15); BEIGE = (232, 216, 181); BLANCO = (247, 245, 242); GRIS = (189, 189, 189); DORADO = (200, 169, 106)

# ---------------------------------------------------------------- tomas (T = tiempo del video final, s = tiempo del original)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x

def th_zoom(t):           # punch-ins sobre la frase del gancho (centro en la franja de subtítulos)
    if t < .74: return lerp(1.0, 1.03, t / .74)
    if t < 2.92: return lerp(1.13, 1.16, (t - .74) / 2.18)
    if t < 3.96: return lerp(1.03, 1.05, (t - 2.92) / 1.04)
    return lerp(1.15, 1.17, (t - 3.96) / .9)

SHOTS = [  # T0, T1, s0, s1, zoom(T local 0..1) , centro (cx, cy) del zoom, blend
    dict(n='presentadora', T0=0.00, T1=4.62, s0=0.00, s1=4.62, z=lambda u, T: th_zoom(T), c=(540, 1240)),
    dict(n='ramp', T0=4.62, T1=4.86, s0=4.62, s1=5.10, z=lambda u, T: 1.17 + .05 * u, c=(540, 1240), blur=2),
    dict(n='dron', T0=4.86, T1=6.86, s0=6.17, s1=7.13, z=lambda u, T: lerp(1.25, 1.34, ease(u)), c=(540, 0)),
    dict(n='calle', T0=6.86, T1=7.43, s0=7.20, s1=7.77, z=lambda u, T: lerp(1.04, 1.08, u), c=(540, 960)),
    dict(n='terreno-paneo', T0=7.43, T1=9.17, s0=13.02, s1=14.62, z=lambda u, T: lerp(1.02, 1.07, u), c=(540, 960)),
    dict(n='terreno-arbol', T0=9.17, T1=10.65, s0=16.72, s1=18.20,
         z=lambda u, T: lerp(1.0, 1.02, u) if T < 9.45 else lerp(1.12, 1.16, (T - 9.45) / 1.2), c=(540, 1000)),
    dict(n='acceso', T0=10.65, T1=12.45, s0=9.10, s1=10.90, z=lambda u, T: lerp(1.03, 1.09, u), c=(540, 960)),
    dict(n='terreno-vista', T0=12.45, T1=14.15, s0=11.27, s1=12.95, z=lambda u, T: lerp(1.08, 1.02, u), c=(540, 900)),
    dict(n='cierre', T0=14.15, T1=DUR, s0=15.27, s1=16.60, z=lambda u, T: lerp(1.10, 1.22, ease(u)), c=(540, 960)),
]

def decode(s0, s1):
    n0 = int(math.floor(s0 * FPS)) - 1; n1 = int(math.ceil(s1 * FPS)) + 2; n0 = max(0, n0)
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{n0 / FPS:.4f}', '-i', SRC, '-frames:v', str(n1 - n0),
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return n0, fr

def frame_at(shot, s):
    n0, fr = shot['frames']; x = s * FPS - n0; i = int(math.floor(x)); f = x - i
    i = min(max(i, 0), len(fr) - 1); j = min(i + 1, len(fr) - 1)
    if shot.get('blur'):       # speed ramp: mezcla de fotogramas = desenfoque de movimiento
        return np.mean([fr[min(i + k, len(fr) - 1)].astype(np.float32) for k in range(shot['blur'] + 1)], 0).astype(np.uint8)
    if f < .08 or i == j: return fr[i]
    return (fr[i].astype(np.float32) * (1 - f) + fr[j].astype(np.float32) * f).astype(np.uint8)

def reframe(img, z, c):
    cx, cy = c; w, h = W / z, H / z
    x0 = cx - cx / z; y0 = cy - cy / z
    x0 = min(max(x0, 0), W - w); y0 = min(max(y0, 0), H - h)
    return Image.fromarray(img).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

# corrección de color: curva S suave + un punto de saturación; respeta tonos de piel y verdes reales
xs = np.arange(256) / 255.
CURVE = np.clip((xs * .88 + .12 * (xs * xs * (3 - 2 * xs))) * 255 + .5, 0, 255).astype(np.uint8)
def grade(im, sat=1.04):
    a = CURVE[np.asarray(im)].astype(np.float32)
    l = a @ np.array([.2126, .7152, .0722], np.float32)
    a = l[..., None] + (a - l[..., None]) * sat
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def whip(img, amount, direction=1):       # desenfoque direccional horizontal para el whip pan
    if amount <= 0: return img
    a = np.asarray(img).astype(np.float32); k = int(8 + 70 * amount); acc = np.zeros_like(a)
    for o in range(0, k, max(1, k // 10)): acc += np.roll(a, direction * o, axis=1)
    acc /= len(range(0, k, max(1, k // 10)))
    return Image.fromarray(acc.astype(np.uint8))

# ---------------------------------------------------------------- tipografía
_fc = {}
def font(sz): sz = int(sz); _fc.setdefault(sz, ImageFont.truetype(FONT, sz)); return _fc[sz]

def rrect(d, box, r, fill): d.rounded_rectangle(box, r, fill=fill)

def word_img(txt, sz, color):
    f = font(sz); b = f.getbbox(txt); w, h = b[2] - b[0] + 4, int(sz * 1.35)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((2 - b[0], int(sz * .12)), txt, font=f, fill=color)
    return im

def paste_scaled(layer, im, cx, cy, s, alpha):
    if alpha <= 0 or s <= 0: return
    w, h = max(1, int(im.width * s)), max(1, int(im.height * s)); im2 = im.resize((w, h), Image.LANCZOS)
    if alpha < 1: a = im2.getchannel('A').point(lambda v: int(v * alpha)); im2.putalpha(a)
    layer.alpha_composite(im2, (int(cx - w / 2), int(cy - h / 2)))

# subtítulos: (inicio, fin, [(palabra, t_palabra, destacada)]) con tiempos ya en el video final
V1, V2, V3, V4 = 0.0, -0.75, -5.55, -5.80   # desplazamiento de cada bloque de voz (T = s + desplazamiento)
def C(t0, t1, words, off):
    return (t0 + off, t1 + off, [(w, ts + off, k) for w, ts, k in words])
CAPS = [
    C(0.00, 0.74, [('Si', 0.00, 0), ('estás', 0.18, 0), ('buscando', 0.28, 0)], V1),
    C(0.74, 1.34, [('un', 0.54, 0), ('terreno', 0.74, 1)], V1),
    C(1.34, 2.92, [('a', 1.34, 0), ('un', 1.64, 0), ('precio', 1.72, 0), ('accesible', 1.98, 1)], V1),
    C(2.92, 3.94, [('y', 2.92, 0), ('en', 3.20, 0), ('Aguada,', 3.38, 1)], V1),
    C(3.94, 5.40, [('te', 3.96, 0), ('tengo', 4.08, 0), ('este.', 4.24, 1)], V1),
    C(5.76, 6.86, [('Ubicado', 5.76, 0), ('en', 6.26, 0), ('el', 6.40, 0), ('barrio', 6.48, 0)], V2),
    C(6.86, 8.14, [('Jagüey', 6.86, 1), ('Chiquito,', 7.26, 1), ('en', 7.64, 0), ('Aguada,', 7.74, 0)], V2),
    C(16.20, 17.54, [('La', 16.20, 0), ('escritura', 16.42, 1), ('y', 16.88, 0), ('registro', 17.00, 1)], V3),
    C(17.54, 18.00, [('del', 17.36, 0), ('CRIM', 17.54, 1)], V3),
    C(18.00, 19.95, [('sin', 18.00, 0), ('ningún', 18.34, 0), ('tipo', 18.62, 0), ('de', 18.84, 0), ('gravamen.', 19.00, 1)], V3),
]
CAP_Y = 1240; CAP_SZ = 56

def draw_caption(layer, T):
    for t0, t1, words in CAPS:
        if not (t0 <= T < t1): continue
        k_in = ease((T - t0) / .12); k_out = 1 - ease((T - (t1 - .08)) / .08)
        imgs = [word_img(w, CAP_SZ, DORADO if k else BLANCO) for w, _, k in words]
        gap = 18; tw = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
        bw = tw + 84; bh = 124
        card = Image.new('RGBA', (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        rrect(d, (0, 0, bw - 1, bh - 1), 34, NEGRO + (210,))
        rrect(d, (bw // 2 - 28, bh - 12, bw // 2 + 28, bh - 7), 3, DORADO + (255,))
        sc = .94 + .06 * k_in
        paste_scaled(layer, card, W / 2, CAP_Y, sc, min(k_in, k_out))
        x = W / 2 - tw / 2
        for (w, ts, k), im in zip(words, imgs):
            p = ease((T - ts) / .13)
            if p > 0:
                s = .72 + .28 * p + (.08 * math.sin(math.pi * p) if k else 0)
                paste_scaled(layer, im, x + im.width / 2, CAP_Y - 4 - 10 * (1 - p), s, p * k_out)
            x += im.width + gap

def panel(layer, cx, cy, w, h, alpha):
    p = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    rrect(d, (0, 0, w - 1, h - 1), 40, NEGRO + (int(222 * alpha),)); layer.alpha_composite(p, (int(cx - w / 2), int(cy - h / 2)))

def kinetic(layer, T):
    # «cuenta con 937 metros» (937 cuenta hacia arriba) · «el precio 60,000» (impacto)
    a0, a1 = 8.18 + V2, 9.17
    if a0 <= T < a1:
        k = ease((T - a0) / .15) * (1 - ease((T - (a1 - .1)) / .1))
        panel(layer, W / 2, 1180, int(700 + 40 * k), 400, k)
        paste_scaled(layer, word_img('cuenta con', 46, BEIGE), W / 2, 1060, 1, k)
        u = ease((T - (8.38 + V2)) / .55); n = int(round(937 * u))
        if T >= 8.38 + V2:
            paste_scaled(layer, word_img(f'{n}', 170, BLANCO), W / 2 - 70, 1205, .9 + .1 * ease((T - (8.38 + V2)) / .15), 1)
        m = ease((T - (9.24 + V2)) / .15)
        if m > 0: paste_scaled(layer, word_img('m²', 110, DORADO), W / 2 + 205, 1210, .8 + .2 * m, m)
        bar = ease((T - (8.38 + V2)) / .6)
        d = ImageDraw.Draw(layer); d.rounded_rectangle((W / 2 - 220, 1318, W / 2 - 220 + 440 * bar, 1326), 4, fill=DORADO + (int(255 * k),))
    b0, b1 = 9.92 + V2, 10.65
    if b0 <= T < b1:
        k = ease((T - b0) / .12) * (1 - ease((T - (b1 - .1)) / .1))
        panel(layer, W / 2, 1180, 820, 400, k)
        paste_scaled(layer, word_img('el precio', 46, BEIGE), W / 2, 1060, 1, k)
        hit = 10.20 + V2
        if T >= hit:
            u = (T - hit) / .22; s = 1.35 - .35 * ease(u) + (.04 * math.sin(min(1, (T - hit) / .35) * math.pi * 2) * (1 - ease(u)))
            paste_scaled(layer, word_img('$60,000', 160, DORADO), W / 2, 1215, s, min(1, u * 3) * k)

def kicker(layer, T):        # gancho: etiqueta superior desde el primer fotograma
    if T >= 4.86: return
    k = ease((T - .0) / .25) * (1 - ease((T - 4.62) / .2))
    txt = 'TERRENO EN VENTA  ·  AGUADA, PR'; f = font(36)
    tw = sum(f.getbbox(c)[2] - f.getbbox(c)[0] + 6 if c != ' ' else 14 for c in txt)
    w, h = tw + 96, 84; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rrect(d, (0, 0, w - 1, h - 1), 42, NEGRO + (215,)); d.ellipse((34, h / 2 - 8, 50, h / 2 + 8), fill=DORADO)
    x = 66
    for c in txt:
        if c == ' ': x += 14; continue
        b = f.getbbox(c); d.text((x - b[0], 18), c, font=f, fill=BEIGE if c not in '·' else DORADO); x += b[2] - b[0] + 6
    paste_scaled(layer, im, W / 2, 150 + 30 * (1 - k), 1, k)

LOGO_IM = Image.open(LOGO).convert('RGBA')
def endcard(layer, T, slate):
    t0 = 14.15
    if T < t0: return
    u = T - t0
    k = ease(u / .35)
    cw, ch = 900, 1060; cx, cy = W / 2, 930
    card = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    rrect(d, (0, 0, cw - 1, ch - 1), 48, BLANCO + (246,))
    def ctext(txt, y, sz, col, t_in=0, sp=0):
        a = ease((u - t_in) / .25)
        if a <= 0: return
        f = font(sz); b = f.getbbox(txt); w = b[2] - b[0] + sp * len(txt)
        x = cw / 2 - w / 2
        if sp:
            for c in txt:
                bb = f.getbbox(c); d.text((x - bb[0], y + 14 * (1 - a)), c, font=f, fill=col + (int(255 * a),)); x += (bb[2] - bb[0] if c != ' ' else sz * .3) + sp
        else:
            d.text((x - b[0], y + 14 * (1 - a)), txt, font=f, fill=col + (int(255 * a),))
    ctext('TERRENO EN VENTA', 70, 40, DORADO, .15, sp=8)
    ctext('Bo. Jagüey Chiquito', 150, 62, NEGRO, .25)
    ctext('Aguada, Puerto Rico', 228, 46, (90, 90, 90), .3)
    a = ease((u - .45) / .3)
    if a > 0:
        d.rounded_rectangle((90, 330, cw - 90, 334), 2, fill=DORADO + (int(255 * a),))
        ctext('937 m²', 372, 100, NEGRO, .45); ctext('$60,000', 500, 100, DORADO, .6)
    chips = ['Escritura', 'CRIM', 'Sin gravamen']
    f = font(34); x = None; ws = [f.getbbox(c)[2] - f.getbbox(c)[0] + 56 for c in chips]; x = cw / 2 - (sum(ws) + 20 * 2) / 2
    for i, (c, w) in enumerate(zip(chips, ws)):
        a = ease((u - .8 - .12 * i) / .2)
        if a > 0:
            d.rounded_rectangle((x, 660, x + w, 730), 35, outline=DORADO + (int(255 * a),), width=3, fill=BEIGE + (int(110 * a),))
            d.text((x + 28 - f.getbbox(c)[0], 676), c, font=f, fill=NEGRO + (int(255 * a),))
        x += w + 20
    # CTA con las palabras de la voz («Cualquier pregunta, me dejas saber»), palabra por palabra
    cta = [('Cualquier', 20.14), ('pregunta,', 20.44), ('me', 20.72), ('dejas', 20.88), ('saber.', 21.04)]
    f = font(42); ws = [f.getbbox(w)[2] - f.getbbox(w)[0] for w, _ in cta]; x = cw / 2 - (sum(ws) + 12 * 4) / 2
    for (w, ts), wd in zip(cta, ws):
        a = ease((T - (ts + V4)) / .14)
        if a > 0: d.text((x - f.getbbox(w)[0], 800 + 12 * (1 - a)), w, font=f, fill=(NEGRO if w not in ('saber.',) else DORADO) + (int(255 * a),))
        x += wd + 12
    a = ease((u - 1.6) / .4)
    if a > 0:
        lg = LOGO_IM.resize((int(891 * .19), int(786 * .19)), Image.LANCZOS)
        lg.putalpha(lg.getchannel('A').point(lambda v: int(v * a)))
        card.alpha_composite(lg, (int(cw / 2 - lg.width / 2), 885))
    s = .92 + .08 * k
    paste_scaled(layer, card, cx, cy + 60 * (1 - k), s, k)

# ---------------------------------------------------------------- render
def main():
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    name = 'picture_limpia.mp4' if LIMPIA else 'picture.mp4'
    for sh in SHOTS: sh['frames'] = decode(sh['s0'], sh['s1'])
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p',
                            os.path.join(out, name)], stdin=subprocess.PIPE)
    nf = int(round(DUR * FPS))
    for fi in range(nf):
        T = fi / FPS
        sh = next(s for s in SHOTS if s['T0'] <= T < s['T1'] or s is SHOTS[-1])
        u = (T - sh['T0']) / (sh['T1'] - sh['T0']); s = lerp(sh['s0'], sh['s1'], u)
        img = reframe(frame_at(sh, s), sh['z'](u, T), sh['c'])
        img = grade(img, 1.05 if sh['n'] != 'presentadora' else 1.03)
        # whip pan presentadora -> dron (sale hacia la derecha, entra desde la izquierda)
        if 4.70 <= T < 4.86: img = whip(img, (T - 4.70) / .16, 1)
        if 4.86 <= T < 5.02: img = whip(img, 1 - (T - 4.86) / .16, 1)
        # tarjeta final: el fondo se desenfoca y oscurece
        if T >= 14.15 and not LIMPIA:
            k = ease((T - 14.15) / .45)
            img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(22)), k)
            img = Image.blend(img, Image.new('RGB', (W, H), NEGRO), .45 * k)
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if not LIMPIA:
            kicker(layer, T); draw_caption(layer, T); kinetic(layer, T)
            endcard(layer, T, LIMPIA)
        img = img.convert('RGBA'); img.alpha_composite(layer)
        enc.stdin.write(img.convert('RGB').tobytes())
        if fi % 60 == 0: print(f'{T:5.2f}s', flush=True)
    enc.stdin.close(); enc.wait(); print('listo', name)

if __name__ == '__main__':
    main()
