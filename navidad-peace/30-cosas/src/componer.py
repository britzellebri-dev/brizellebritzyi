"""«30 cosas antes de los 30»: vídeo 9:16 a partir del GIF (9 poses) escalado con IA.

Entrada: ../keyframes/k0..k8.png (1080×1920, salen de upscale.py).
Salida:  ../30-cosas_9x16.mp4  (30 fps, 7,5 s, loop).
"""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
W, H, FPS = 1080, 1920, 30
# (pose, segundos que se mantiene). Entre poses hay un fundido corto para que el movimiento sea suave.
HOLDS = [(0, 1.0), (1, .22), (2, .22), (3, .3), (4, .7), (5, .7), (6, 1.0), (7, .8), (8, 2.2)]
XF = .12                                   # fundido entre poses (s)
DUR = sum(h for _, h in HOLDS) + .36       # + fundido final de vuelta a la pose 0
N = int(round(DUR * FPS))
KEYS = [np.asarray(Image.open(os.path.join(ROOT, 'keyframes', f'k{i}.png')).convert('RGB')).astype(np.float32) for i in range(9)]
TAU = 2 * np.pi
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(min(max(x, 0), 1))
def back_out(x, s=2.2):
    x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def base_frame(t):
    acc = 0
    for j, (k, h) in enumerate(HOLDS):
        if t < acc + h:
            nxt = HOLDS[j + 1][0] if j + 1 < len(HOLDS) else None
            into = t - acc
            if nxt is not None and into > h - XF:
                a = ease((into - (h - XF)) / XF); return KEYS[k] * (1 - a) + KEYS[nxt] * a
            return KEYS[k]
        acc += h
    a = ease((t - acc) / .36); return KEYS[8] * (1 - a) + KEYS[0] * a

# ---------- brillos que titilan en los márgenes (el GIF ya trae los suyos) ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(3)
def star(r):
    g = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); d = np.hypot(g[0], g[1]) / r
    ray = np.exp(-np.abs(g[0]) / 1.6) * np.exp(-np.abs(g[1]) / r * 2.4) + np.exp(-np.abs(g[1]) / 1.6) * np.exp(-np.abs(g[0]) / r * 2.4)
    return np.clip(np.exp(-d * d * 7) + ray, 0, 1.4)
STAR = star(40)
TW = [(x, y, rng.integers(1, 4), rng.uniform(0, TAU)) for x, y in
      [(rng.choice([rng.uniform(20, 190), rng.uniform(890, 1060)]), rng.uniform(80, 1850)) for _ in range(22)]]
def add(img, spr, x, y, a, col=(255, 250, 225)):
    r = spr.shape[0] // 2; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(x - r, 0), max(y - r, 0), min(x + r + 1, W), min(y + r + 1, H)
    if x0 < x1 and y0 < y1:
        img[y0:y1, x0:x1] += spr[y0 - (y - r):y1 - (y - r), x0 - (x - r):x1 - (x - r), None] * np.array(col, np.float32) * a

# ---------- texto ----------
F_BIG = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'Fredoka.ttf'), 150)
F_SCR = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'Pacifico.ttf'), 96)
INK = (92, 46, 20)

def glyph(ch, font, fill_grad, stroke=10):
    """Una letra como RGBA: relleno degradado dorado, contorno marrón y sombra suave."""
    l, t, r, b = font.getbbox(ch, stroke_width=stroke); w, h = r - l + 40, b - t + 40
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).text((20 - l, 20 - t), ch, font=font, fill=255)
    ms = Image.new('L', (w, h)); ImageDraw.Draw(ms).text((20 - l, 20 - t), ch, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    grad = np.zeros((h, w, 3), np.float32); v = np.linspace(0, 1, h)[:, None]
    for c in range(3): grad[..., c] = np.interp(v, [0, .45, .55, 1], [fill_grad[0][c], fill_grad[1][c], fill_grad[2][c], fill_grad[3][c]])
    out = np.zeros((h, w, 4), np.float32)
    sh = np.asarray(ms.filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255
    out[..., 3] = np.clip(sh * .55, 0, 1)                     # sombra
    so = np.asarray(ms).astype(np.float32)[..., None] / 255
    out[..., :3] = out[..., :3] * (1 - so) + np.array(INK, np.float32) * so; out[..., 3] = np.maximum(out[..., 3], so[..., 0])
    fo = np.asarray(m).astype(np.float32)[..., None] / 255
    out[..., :3] = out[..., :3] * (1 - fo) + grad * fo
    out[..., :3] /= 255
    return out, -l + 20, -t + 20, font.getlength(ch)

GOLD = [(255, 246, 200), (255, 214, 92), (232, 160, 32), (255, 224, 140)]
WHITE = [(255, 255, 255), (255, 250, 236), (255, 236, 196), (255, 248, 226)]
def line(text, font, grad, stroke):
    gl = [glyph(c, font, grad, stroke) if c != ' ' else None for c in text]
    total = sum(font.getlength(c) for c in text) + stroke * 2; return gl, total
L1, W1 = line('30 cosas', F_BIG, GOLD, 12)
F_NUM = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'Fredoka.ttf'), 104)
T2 = 'antes de los 30'
FONT2 = [F_NUM if c.isdigit() else F_SCR for c in T2]
L2 = [None if c == ' ' else glyph(c, f, GOLD if c.isdigit() else WHITE, 8 if c.isdigit() else 6) for c, f in zip(T2, FONT2)]
W2 = sum(f.getlength(c) for c, f in zip(T2, FONT2)) + 12
Y1, Y2 = 1260, 1440                                         # línea de base (sobre el pantalón)

def paste(img, g, cx, cy, sc, alpha):
    arr, ox, oy, _ = g; h, w = arr.shape[:2]
    if sc != 1:
        im = Image.fromarray((arr * 255).astype(np.uint8), 'RGBA').resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BICUBIC)
        arr = np.asarray(im).astype(np.float32) / 255; h, w = arr.shape[:2]
    x, y = int(cx - w / 2), int(cy - h / 2)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1: return
    a = arr[y0 - y:y1 - y, x0 - x:x1 - x]; al = a[..., 3:] * alpha
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + a[..., :3] * 255 * al

def text_layer(img, t):
    fade = 1 - ease((t - (DUR - .35)) / .3)                 # se va justo antes del loop
    bob = 6 * np.sin(TAU * t / DUR * 2)
    # línea 1: cada letra salta con rebote, una tras otra
    x = W / 2 - W1 / 2 + 12
    for i, g in enumerate(L1):
        ch = '30 cosas'[i]; adv = F_BIG.getlength(ch)
        if g is not None:
            t0 = .35 + i * .07; k = back_out((t - t0) / .32)
            if k > 0:
                arr, ox, oy, _ = g; h, w = arr.shape[:2]
                cx = x + w / 2 - ox; cy = Y1 - 120 + h / 2 - oy + bob + (1 - min(k, 1)) * 60
                wig = 1 + .06 * np.sin(TAU * (t - t0) * 1.5 + i) * (t > 2.5)
                paste(img, g, cx, cy, max(.05, k) * wig, min(1, k * 2) * fade)
        x += adv
    # línea 2: aparece de izquierda a derecha, como escrita a mano
    rev = ease((t - 1.15) / .9)
    x = W / 2 - W2 / 2 + 6
    for i, g in enumerate(L2):
        ch, f = T2[i], FONT2[i]; adv = f.getlength(ch)
        if g is not None:
            k = np.clip((rev * len(L2) - i) / 1.5, 0, 1)
            if k > 0:
                arr, ox, oy, _ = g; h, w = arr.shape[:2]
                base = Y2 - 90 + F_SCR.getmetrics()[0] - f.getmetrics()[0] + (12 if f is F_NUM else 0)
                paste(img, g, x + w / 2 - ox, base + h / 2 - oy + bob * .7 - (1 - k) * 20, .8 + .2 * k, k * fade)
        x += adv
    # destellos sobre las letras cuando terminan de aparecer y un brillo que recorre el texto
    for sx, sy, t0 in [(W / 2 - W1 / 2 + 20, Y1 - 120, 1.0), (W / 2 + W1 / 2 - 10, Y1 - 30, 1.2), (W / 2 + W2 / 2 - 6, Y2 - 70, 2.1)]:
        k = np.clip(1 - abs(t - t0 - .25) / .25, 0, 1); add(img, STAR, sx, sy, 1.4 * k * fade)
    sw = (t - 2.4) % 2.6
    if t > 2.4 and sw < .8:
        cx = W / 2 - W1 / 2 + (W1 + 200) * sw / .8 - 100
        band = np.exp(-((xx[1100:1560] - cx - (yy[1100:1560] - 1330) * .35) / 40) ** 2)[..., None]
        reg = img[1100:1560]; lum = reg.mean(2, keepdims=True)
        img[1100:1560] = reg + band * 90 * np.clip((lum - 150) / 80, 0, 1) * fade   # solo brilla donde hay letra clara

def frame(i):
    t = i / FPS
    img = base_frame(t).copy()
    # zoom muy suave de respiración (vuelve al inicio en el loop)
    z = 1 + .012 * (.5 - .5 * np.cos(TAU * t / DUR))
    if z > 1.0005:
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); w2, h2 = int(W * z), int(H * z)
        im = im.resize((w2, h2), Image.BICUBIC).crop(((w2 - W) // 2, (h2 - H) // 3, (w2 - W) // 2 + W, (h2 - H) // 3 + H))
        img = np.asarray(im).astype(np.float32)
    for x, y, n, ph in TW:
        add(img, STAR, x, y, max(0, np.sin(TAU * n * t / DUR + ph)) ** 3 * .9)
    text_layer(img, t)
    return np.clip(img, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    out = os.path.join(ROOT, '30-cosas_9x16.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(frame(i).tobytes())
        if i % 45 == 0: print(f'{i}/{N}', flush=True)
    ff.stdin.close(); ff.wait(); print('listo:', out, f'{DUR:.2f} s')
