"""Animación navideña en loop a partir de la ilustración original (sin redibujar).

Mueve la propia imagen con deformaciones suaves (cabeza, cabello, celular,
respiración) y añade destellos, partículas doradas y luces sobre el fondo.
Salida: 1080x1920, 30 fps, 7 s, loop perfecto.
Uso: python3 animar.py  (escribe ../Navidad-peace_9x16.mp4)
"""
import os, subprocess, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1080, 1920, 30, 7.0
N = int(FPS * DUR)
S = W / 941.0                      # escala original -> salida
P = lambda x, y: (x * S, y * S)    # coordenadas del original a la salida

src = Image.open(os.path.join(HERE, "original.png")).convert("RGB").resize((W, H), Image.LANCZOS)
SRC = np.asarray(src).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
TAU = 2 * np.pi

def blob(cx, cy, rx, ry, soft=1.6):
    """Peso 1 dentro de la elipse, cae suave a 0 hasta rx*soft."""
    cx, cy = P(cx, cy); rx, ry = rx * S, ry * S
    r = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    t = np.clip((soft - r) / (soft - 1), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32)

# Regiones (en coordenadas del original 941x1672)
W_HEAD  = blob(470, 455, 80, 100, 1.45)
W_PHONE = blob(512, 570, 52, 72, 1.5)
W_HAIRL = blob(392, 600, 42, 135, 1.5) * np.clip((yy / S - 470) / 200, 0, 1)
W_HAIRR = blob(548, 520, 26, 80, 1.6) * np.clip((yy / S - 440) / 120, 0, 1)
W_BODY  = blob(460, 700, 150, 120, 1.5)
HEAD_PIV, PHONE_PIV = P(470, 545), P(560, 650)

def rot(px, py, ang, w):
    c, s = np.cos(-ang), np.sin(-ang)
    dx, dy = xx - px, yy - py
    return (px + c * dx - s * dy - xx) * w, (py + s * dx + c * dy - yy) * w

def sample(img, sx, sy):
    sx = np.clip(sx, 0, W - 1.001); sy = np.clip(sy, 0, H - 1.001)
    x0 = sx.astype(np.int32); y0 = sy.astype(np.int32)
    fx = (sx - x0)[..., None]; fy = (sy - y0)[..., None]
    a = img[y0, x0]; b = img[y0, x0 + 1]; c = img[y0 + 1, x0]; d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

# ---------- capas de brillo (solo fondo: se atenúan sobre el personaje) ----------
CHAR = np.clip(blob(470, 560, 105, 200, 1.35) + blob(460, 1050, 150, 330, 1.25), 0, 1)
BGMASK = (1 - CHAR)[..., None]
rng = np.random.default_rng(7)

def glow_sprite(r, core=0.25):
    g = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    d = np.sqrt(g[0] ** 2 + g[1] ** 2) / r
    soft = np.exp(-d * d * 6)
    ray = np.exp(-np.abs(g[0]) / (r * 0.04 + .5)) * np.exp(-np.abs(g[1]) / r * 2.2) \
        + np.exp(-np.abs(g[1]) / (r * 0.04 + .5)) * np.exp(-np.abs(g[0]) / r * 2.2)
    return np.clip(soft + ray * 0.8 + (d < core * 0.3), 0, 1.5)

STAR = glow_sprite(46)
DOT = np.exp(-(np.mgrid[-14:15, -14:15].astype(np.float32) ** 2).sum(0) / 30)
BOKEH = np.exp(-(np.mgrid[-40:41, -40:41].astype(np.float32) ** 2).sum(0) / 500)

def stamp(layer, spr, x, y, col, a):
    r = spr.shape[0] // 2; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(x - r, 0), max(y - r, 0), min(x + r + 1, W), min(y + r + 1, H)
    if x0 >= x1 or y0 >= y1: return
    s = spr[y0 - (y - r):y1 - (y - r), x0 - (x - r):x1 - (x - r)]
    layer[y0:y1, x0:x1] += s[..., None] * np.array(col, np.float32) * a

# destellos que titilan (posiciones fijas en el fondo, ciclos enteros por loop)
twinkles = [(rng.uniform(0, W), rng.uniform(0, H), rng.integers(1, 4), rng.uniform(0, TAU),
             rng.uniform(0.45, 1.0)) for _ in range(34)]
# partículas doradas que suben lento (recorren distancias enteras -> loop)
parts = [(rng.uniform(0, W), rng.uniform(0, H), rng.integers(1, 3) * H / DUR * 0.25,
          rng.uniform(8, 26), rng.integers(1, 3), rng.uniform(0, TAU), rng.uniform(.35, .9))
         for _ in range(70)]
# luces navideñas: guirnalda curva arriba + bokeh de colores en los bordes
LCOL = [(255, 70, 60), (60, 210, 110), (255, 225, 120), (90, 160, 255), (255, 150, 210)]
garland = []
for i in range(15):
    u = i / 14
    garland.append((40 + u * (W - 80), 150 + 70 * np.sin(np.pi * u) ** 0.8 + 18 * np.sin(u * 9),
                    LCOL[i % 5], i * 0.9))
bokeh = [(rng.choice([rng.uniform(20, 240), rng.uniform(840, 1060)]), rng.uniform(300, 1800),
          LCOL[rng.integers(0, 5)], rng.uniform(0, TAU)) for _ in range(14)]
FLAKES = [P(95, 88), P(842, 1162)]

def frame(i):
    t = i / N                     # 0..1, loop
    w1, w2, w3 = TAU * t, TAU * 2 * t, TAU * 3 * t
    # --- deformaciones del personaje ---
    head_a = np.radians(1.6 * np.sin(w1) + 0.5 * np.sin(w2 + 0.6))
    dx, dy = rot(*HEAD_PIV, head_a, W_HEAD)
    dy += W_HEAD * (-1.8 * S * np.sin(w2 + 1.0))                       # leve asentimiento
    pa = np.radians(1.8 * np.sin(w2 + 0.4) + 0.8 * np.sin(w3))
    ex, ey = rot(*PHONE_PIV, pa, W_PHONE)
    dx += ex + W_PHONE * (2.2 * S * np.sin(w3 + 1.2)); dy += ey + W_PHONE * (1.6 * S * np.sin(w2))
    lag = (yy / S - 450) / 260
    dx += W_HAIRL * (4.0 * S * np.sin(w1 - lag * 1.8) + 1.2 * S * np.sin(w3 - lag * 3))
    dx += W_HAIRR * (2.6 * S * np.sin(w1 - 0.8 - lag * 2))
    dy += W_BODY * (-2.2 * S * (0.5 - 0.5 * np.cos(w2)))              # respiración
    img = sample(SRC, xx + dx, yy + dy)

    # --- brillos ---
    L = np.zeros((H, W, 3), np.float32)
    for x, y, k, ph, a in twinkles:
        v = max(0.0, np.sin(TAU * k * t + ph)) ** 3
        stamp(L, STAR if a > .75 else DOT, x, y, (255, 250, 225), a * v)
    for x, y, sp, amp, k, ph, a in parts:
        py = (y - sp * t * DUR) % H
        px = x + amp * np.sin(TAU * k * t + ph)
        stamp(L, DOT, px, py, (255, 214, 110), a * (0.6 + 0.4 * np.sin(TAU * 2 * t + ph)))
    # luces de color: mezcla (no suma) para que no se pierdan en el amarillo
    C = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W, 1), np.float32)
    def cstamp(spr, x, y, col, a):
        stamp(C, spr, x, y, col, a); stamp(A, spr, x, y, (1,), a)
    for x, y, col, ph in garland:
        v = 0.55 + 0.45 * np.sin(TAU * 2 * t + ph)
        cstamp(BOKEH, x, y, col, 0.45 * v); cstamp(DOT, x, y, col, 0.95 * v)
        stamp(L, DOT, x, y, (255, 255, 240), 0.5 * v)
    for x, y, col, ph in bokeh:
        cstamp(BOKEH, x, y, col, 0.28 * (0.5 + 0.5 * np.sin(w1 + ph)))
    for x, y in FLAKES:
        stamp(L, BOKEH, x, y, (255, 255, 255), 0.55 * (0.5 + 0.5 * np.sin(w2)))
    # barrido de luz suave sobre las líneas verticales
    sweep = np.exp(-((xx - (t * 1.6 - 0.3) * W) / 140) ** 2) * 0.10
    A = np.clip(A, 0, 1) * BGMASK
    img = img * (1 - A) + C / np.maximum(np.clip(A / BGMASK.clip(1e-3), 1e-3, None), 1e-3) * A
    out = img + (L * BGMASK) + (sweep[..., None] * 255 * BGMASK * (t * 1.6 - 0.3 < 1.4))
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    out = os.path.join(HERE, "..", "Navidad-peace_9x16.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                           "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(frame(i).tobytes())
        if i % 30 == 0: print(f"frame {i}/{N}", flush=True)
    ff.stdin.close(); ff.wait()
    print("listo:", out)
