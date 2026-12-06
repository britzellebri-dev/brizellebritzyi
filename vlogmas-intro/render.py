"""Intro "Vlogmas del día con Bri" — 1080x1920, 30 fps, 8 s.

Estetica de cuento vintage con recortes de papel: sombras suaves bajo cada
recorte, paralaje por capas (patron de fondo lento, elementos medios, adornos en
primer plano rapidos), paneo horizontal continuo y push-in de camara, y los
personajes animados "en dos" (12 fps escalonado) como stop-motion.

Uso:  python3 render.py            -> out/vlogmas_del_dia_con_bri.mp4
      python3 render.py --still 4.5 -> out/still.png (un cuadro para revisar)
"""
import math
import os
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 8.0
NF = int(FPS * DUR)
A = "assets"
CREAM = (246, 239, 226)
BURGUNDY = (107, 16, 32)
GOLD = (201, 160, 74)
RED = (178, 32, 42)

# ---------------------------------------------------------------- utilidades


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, t0, t1):
    return clamp((t - t0) / (t1 - t0))


def ease(x):  # ease in-out
    return x * x * (3 - 2 * x)


def ease_out(x):
    return 1 - (1 - x) ** 3


def back_out(x, s=2.2):  # sobrepasa y vuelve: "pop" de papel
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def step(t, fps=12):  # tiempo escalonado tipo stop-motion
    return math.floor(t * fps) / fps


def jitter(t, amp=2.0, seed=0, fps=12):
    """Pequeno temblor de stop-motion: cambia 12 veces por segundo."""
    k = math.floor(t * fps) + seed * 101
    r = np.random.default_rng(k)
    return r.uniform(-amp, amp), r.uniform(-amp, amp), r.uniform(-amp * 0.5, amp * 0.5)


def paper_texture(w, h, seed=1, strength=10):
    r = np.random.default_rng(seed)
    low = Image.fromarray(r.integers(0, 255, (h // 40 + 2, w // 40 + 2), dtype=np.uint8)).resize(
        (w, h), Image.BICUBIC)
    low = (np.asarray(low).astype(np.float32) - 128) / 128
    grain = r.normal(0, 1, (h, w)).astype(np.float32)
    return low * strength * 0.6 + grain * strength * 0.35


def with_shadow(img, off=(10, 14), blur=12, alpha=0.28, pad=40):
    """Recorte de papel: sombra desplazada bajo la figura, en un solo sprite."""
    w, h = img.size
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (60, 30, 20, 0))
    a = img.split()[3].point(lambda v: int(v * alpha))
    sh.paste((60, 30, 20, 255), (pad + off[0], pad + off[1]), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.alpha_composite(out, sh)
    out.alpha_composite(img, (pad, pad))
    return out


def load(name, width=None, height=None, shadow=True, **kw):
    im = Image.open(f"{A}/{name}").convert("RGBA")
    if width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    elif height:
        im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    return with_shadow(im, **kw) if shadow else im


def place(canvas, spr, x, y, scale=1.0, rot=0.0, alpha=1.0, sx=1.0, sy=1.0, anchor=(0.5, 0.5)):
    """Pega un sprite con su punto `anchor` (fraccion del sprite) en (x, y)."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    w, h = spr.size
    nw, nh = max(1, round(w * scale * sx)), max(1, round(h * scale * sy))
    s = spr if (nw, nh) == (w, h) else spr.resize((nw, nh), Image.BICUBIC)
    ax, ay = anchor[0] * nw, anchor[1] * nh
    if abs(rot) > 0.05:
        # rotar alrededor del ancla
        cx, cy = nw / 2, nh / 2
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
        r = math.radians(rot)
        dx, dy = ax - cx, ay - cy
        rx = dx * math.cos(r) + dy * math.sin(r)
        ry = -dx * math.sin(r) + dy * math.cos(r)
        ax, ay = s.width / 2 + rx, s.height / 2 + ry
    if alpha < 1:
        s = s.copy()
        s.putalpha(s.split()[3].point(lambda v: int(v * alpha)))
    canvas.alpha_composite_safe(s, round(x - ax), round(y - ay))


class Canvas:
    def __init__(self, base):
        self.im = base

    def alpha_composite_safe(self, s, x, y):
        # recorta lo que sale del cuadro (alpha_composite no acepta negativos)
        l, t = max(0, -x), max(0, -y)
        r, b = min(s.width, self.im.width - x), min(s.height, self.im.height - y)
        if r <= l or b <= t:
            return
        self.im.alpha_composite(s.crop((l, t, r, b)), (x + l, y + t))


def star_poly(cx, cy, r, rot=0.0, k=0.28):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * k
        a = rot + i * math.pi / 4
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    return pts


# ---------------------------------------------------------------- recursos


def build_gift_box():
    """Caja de regalo dibujada a mano (cuerpo y tapa por separado) para abrirla."""
    rng = np.random.default_rng(7)

    def wobbly_rect(d, box, fill, outline):
        x0, y0, x1, y1 = box
        pts = []
        for i in range(12):
            pts.append((x0 + (x1 - x0) * i / 11 + rng.uniform(-2, 2), y0 + rng.uniform(-3, 3)))
        for i in range(12):
            pts.append((x1 + rng.uniform(-3, 3), y0 + (y1 - y0) * i / 11))
        for i in range(12):
            pts.append((x1 - (x1 - x0) * i / 11, y1 + rng.uniform(-3, 3)))
        for i in range(12):
            pts.append((x0 + rng.uniform(-3, 3), y1 - (y1 - y0) * i / 11))
        d.polygon(pts, fill=fill, outline=outline)
        d.line(pts + [pts[0]], fill=outline, width=5, joint="curve")

    def texturize(im, seed):
        a = np.asarray(im).astype(np.float32)
        tex = paper_texture(im.width, im.height, seed, 14)[..., None]
        a[..., :3] = np.clip(a[..., :3] + tex, 0, 255)
        return Image.fromarray(a.astype(np.uint8))

    body = Image.new("RGBA", (470, 340), (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    wobbly_rect(d, (8, 8, 462, 332), RED + (255,), (92, 20, 24, 255))
    wobbly_rect(d, (205, 10, 265, 330), (214, 172, 92, 255), (140, 100, 40, 255))
    for _ in range(40):  # lunares blancos tipo acuarela
        x, y = rng.uniform(25, 445), rng.uniform(25, 315)
        if 190 < x < 280:
            continue
        r = rng.uniform(4, 8)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 236, 226, 230))
    body = texturize(body, 3)

    lid = Image.new("RGBA", (530, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(lid)
    wobbly_rect(d, (8, 8, 522, 112), (196, 40, 48, 255), (92, 20, 24, 255))
    wobbly_rect(d, (233, 10, 297, 110), (222, 182, 100, 255), (140, 100, 40, 255))
    lid = texturize(lid, 4)
    return with_shadow(body), with_shadow(lid)


def build_title():
    big = ImageFont.truetype("fonts/Gloock-Regular.ttf", 230)
    script = ImageFont.truetype("fonts/GreatVibes.ttf", 165)
    w1 = Image.new("RGBA", (1000, 320), (0, 0, 0, 0))
    d = ImageDraw.Draw(w1)
    d.text((500, 160), "Vlogmas", font=big, anchor="mm", fill=BURGUNDY,
           stroke_width=10, stroke_fill=(252, 247, 238))
    w2 = Image.new("RGBA", (1200, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(w2)
    d.text((600, 150), "del día con Bri", font=script, anchor="mm", fill=(176, 36, 44),
           stroke_width=8, stroke_fill=(252, 247, 238))
    return (with_shadow(w1.crop(w1.getbbox()), off=(6, 10), blur=8, alpha=0.3),
            with_shadow(w2.crop(w2.getbbox()), off=(6, 10), blur=8, alpha=0.3))


def build_label():
    """Etiqueta de papel crema con borde troquelado detras del titulo."""
    w, h = 940, 640
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(120):  # borde ondulado (festoneado)
        a = 2 * math.pi * i / 120
        r = 1 + 0.018 * math.sin(a * 24)
        pts.append((w / 2 + (w / 2 - 14) * r * math.cos(a), h / 2 + (h / 2 - 14) * r * math.sin(a)))
    d.polygon(pts, fill=(251, 246, 236, 255))
    inner = [(w / 2 + (x - w / 2) * 0.93, h / 2 + (y - h / 2) * 0.9) for x, y in pts]
    d.line(inner + [inner[0]], fill=GOLD + (255,), width=3)
    a = np.asarray(im).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] + paper_texture(w, h, 9, 8)[..., None], 0, 255)
    return with_shadow(Image.fromarray(a.astype(np.uint8)))


def build_background():
    tex = paper_texture(W, H, 2, 9)
    cream = np.zeros((H, W, 3), np.float32) + CREAM
    yy, xx = np.mgrid[0:H, 0:W]
    vig = ((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2
    cream = cream * (1 - 0.35 * vig[..., None]) + tex[..., None]
    plain = Image.fromarray(np.clip(cream, 0, 255).astype(np.uint8)).convert("RGBA")

    pat = Image.open(f"{A}/pattern.png").convert("RGB")
    PH = 2200
    pat = pat.resize((round(pat.width * PH / pat.height), PH), Image.LANCZOS)
    p = np.asarray(pat).astype(np.float32)
    p = p * 0.82 + np.array(CREAM, np.float32) * 0.18  # algo mas suave para que respire
    t2 = paper_texture(pat.width, PH, 5, 9)
    yy, xx = np.mgrid[0:PH, 0:pat.width]
    vig = ((xx - pat.width / 2) / pat.width) ** 2 + ((yy - PH / 2) / PH) ** 2
    p = p * (1 - 0.3 * vig[..., None]) + t2[..., None]
    pattern = Image.fromarray(np.clip(p, 0, 255).astype(np.uint8)).convert("RGBA")
    return plain, pattern


R = {}


def init():
    R["plain"], R["pattern"] = build_background()
    R["body"], R["lid"] = build_gift_box()
    R["bow"] = load("bow.png", width=300)
    R["card"] = load("card.png", width=360)
    R["car"] = load("car.png", width=600)
    R["tree"] = load("tree.png", height=980)
    R["gifts"] = load("gifts.png", width=520)
    R["mug"] = load("mug.png", width=250)
    R["doll"] = load("doll.png", height=1250)
    # walk y wave_r vienen de la hoja de personaje (caminando / saludando mirando a camara)
    for p, f in (("walk", "walk2"), ("wave_r", "wave_cam"), ("peace", "peace"), ("kiss", "kiss"),
                 ("wave_l", "wave_l")):
        R["pose_" + p] = load(f"pose_{f}.png", height=DOLL_H)
    R["orn"] = [load(f"orn{i}.png", width=wd) for i, wd in ((0, 250), (1, 220), (2, 170))]
    R["branch"] = load("orn3.png", height=380)
    R["title1"], R["title2"] = build_title()
    R["label"] = build_label()


# ---------------------------------------------------------------- camara

PAN = 420.0


def cam_x(t):
    return PAN * ease(prog(t, 4.2, 6.4))


def zoom(t):
    z = 1 + 0.07 * ease(prog(t, 5.2, 5.9)) - 0.07 * ease(prog(t, 5.9, 6.45))
    z += 0.05 * ease(prog(t, 6.8, 8.0))  # push-in final lento
    return z


# ---------------------------------------------------------------- escenas


def scene_bg(cv, t):
    """Escena 1 revela el patron desde la caja (iris de papel); luego paralaje."""
    pat = R["pattern"]
    px = (W - pat.width) / 2 + 60 - cam_x(t) * 0.35
    py = (H - pat.height) / 2 + 20 * math.sin(t * 0.6)
    reveal = prog(t, 3.72, 4.35)
    if reveal >= 1:
        cv.alpha_composite_safe(pat, round(px), round(py))
        return
    cv.im.alpha_composite(R["plain"])
    if reveal <= 0:
        return
    rr = ease_out(reveal) * 1300
    mask = Image.new("L", (W, H), 0)
    pts = []
    for i in range(90):
        a = 2 * math.pi * i / 90
        r = rr * (1 + 0.04 * math.sin(a * 7 + t * 8)) + (12 if i % 2 else -12)  # borde rasgado
        pts.append((540 + r * math.cos(a), 1300 + r * math.sin(a)))
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    tmp = Canvas(layer)
    tmp.alpha_composite_safe(pat, round(px), round(py))
    sh = mask.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.35))
    shadow = Image.new("RGBA", (W, H), (60, 30, 20, 0))
    shadow.putalpha(sh)
    cv.im.alpha_composite(shadow, (8, 12))
    layer.putalpha(mask)
    cv.im.alpha_composite(layer)


def draw_box(cv, cx, base, scale=1.0, rot=0.0, sq=1.0, open_p=0.0, t=0.0, shake=0.0):
    """Caja (cuerpo + tapa + lazo). open_p>0: la tapa y el lazo salen volando."""
    place(cv, R["body"], cx, base, scale=scale, rot=rot, sx=1 / sq, sy=sq, anchor=(0.5, 1.0))
    body_top = base - (R["body"].height - 80) * sq * scale
    lid_y = body_top + 30 * scale - ease_out(open_p) * 900 + open_p * open_p * 1400
    lid_x = cx - open_p * 820
    place(cv, R["lid"], lid_x, lid_y, scale=scale, rot=open_p * 38 + rot, anchor=(0.5, 1.0))
    bp = clamp(open_p * 1.3)
    bow_y = lid_y - 70 * scale - ease_out(bp) * 700
    bow_x = cx + bp * 760
    place(cv, R["bow"], bow_x, bow_y, rot=-bp * 70 + rot, scale=scale * (0.85 + 0.25 * open_p))
    return body_top


def burst_stars(cv, cx, cy, p, seed=3, n=18, spread=(300, 650), full=False, big=1.0):
    if not 0 < p < 1:
        return
    d = ImageDraw.Draw(cv.im)
    rng = np.random.default_rng(seed)
    for i in range(n):
        a = rng.uniform(-math.pi, math.pi) if full else rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        r = ease_out(p) * rng.uniform(*spread)
        sx, sy = cx + math.cos(a) * r, cy + math.sin(a) * r + p ** 2 * 200
        size = rng.uniform(12, 26) * big * (1 - p * p)
        d.polygon(star_poly(sx, sy, size, p * 6 + i), fill=GOLD if i % 3 else RED)


DOLL_FEET = 1860
BOX_X, BOX_BASE = 540, 1560


DOLL_FEET = 1860
DOLL_H = 1250
K = DOLL_H / 1774  # escala de las ilustraciones (lienzo 887x1774)
BOX_X, BOX_BASE = 540, 1620
STEP = 1 / 3  # un paso cada 1/3 s

# secuencia del personaje (todo al inicio): (pose, inicio, fin)
POSES = [("walk", 0.0, 1.0), ("wave_r", 1.0, 1.5), ("peace", 1.5, 2.0), ("kiss", 2.0, 2.7),
         ("wave_l", 2.7, 3.05), ("walk", 3.05, 3.6)]


def to_screen(x, feet, ix, iy):
    """Punto de la ilustracion (px del lienzo 887x1774) -> pantalla."""
    return x + (ix - 443.5) * K, feet - 40 - (1774 - iy) * K


def heart(d, cx, cy, size, fill=(196, 30, 46), outline=(110, 12, 24)):
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        hx = 16 * math.sin(a) ** 3
        hy = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + hx * size / 16, cy - hy * size / 16))
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=outline, width=max(2, int(size / 7)), joint="curve")


def scene1_doll_gift(cv, t):
    """Gancho: la muñequita camina (pasitos ASMR), saluda, hace la paz, guiña y manda
    un beso con corazon, se despide y se va; luego aparece el regalo y se abre."""
    if t > 4.5:
        return
    ts = step(t)
    pose, p0, p1 = next(((n, a_, b_) for n, a_, b_ in POSES if a_ <= ts < b_), POSES[-1])
    lp = ts - p0  # tiempo local de la pose
    x, bob, rot, sx, sy = 540.0, 0.0, 0.0, 1.0, 1.0
    if pose == "walk":
        if p0 == 0.0:
            x = 150 + (540 - 150) * (1 - (1 - prog(ts, 0.0, 1.0)) ** 1.4)
        else:
            x = 540 + prog(ts, 3.05, 3.55) ** 1.3 * 900
        ph = (lp / STEP) % 1
        bob = -math.sin(ph * math.pi) * 38
        rot = 2.0 if math.floor(lp / STEP) % 2 else -2.0
        if ph < 0.2:  # el pie toca el piso: se aplasta un poquito
            sx, sy = 1.03, 0.965
    elif pose in ("wave_r", "wave_l"):
        k = math.floor(lp * 12)
        rot = (2.2 if k % 2 else -2.2) * (1 if pose == "wave_r" else -1)
        bob = -6 if k % 2 else 0
    elif pose == "peace":
        pop = back_out(prog(lp, 0, 0.2), 3.0)
        sx = sy = 0.94 + 0.06 * pop
        bob = -24 * math.sin(prog(lp, 0, 0.25) * math.pi)
    elif pose == "kiss":
        rot = -3 * ease(prog(lp, 0, 0.15))  # se inclina hacia el beso
        sy = 1 - 0.03 * math.sin(prog(lp, 0.05, 0.25) * math.pi)
    # cambio de pose: "volteo" de papel en 2 cuadros
    if p0 > 0 and lp < 2 / 12:
        sx *= 0.86 if lp < 1 / 12 else 0.95
    feet = DOLL_FEET + bob
    if pose == "walk" and x < 1500:  # polvito de papel en cada pisada
        ph = (lp / STEP) % 1
        if ph < 0.6:
            q = ph / 0.6
            d0 = ImageDraw.Draw(cv.im)
            for fx in (-250, 190):
                for j in range(3):
                    r = (18 + 36 * q) * (1 - 0.2 * j)
                    cx = x + fx + (j - 1) * 48 * (0.6 + q)
                    cy = DOLL_FEET - 30 - q * 30 - j * 6
                    a_ = int(235 * (1 - q))
                    d0.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(252, 248, 240, a_),
                               outline=(190, 170, 150, a_), width=3)
    if x < 1500:
        place(cv, R["pose_" + pose], x, feet, rot=rot, sx=sx, sy=sy, anchor=(0.5, 1.0))
        if p0 > 0 and lp < 0.3 and pose != "walk":  # estrellitas en cada cambio de pose
            burst_stars(cv, x, 1000, prog(lp, 0, 0.3), seed=int(p0 * 10), n=10,
                        spread=(330, 480), full=True, big=1.2)
    d = ImageDraw.Draw(cv.im)
    if pose == "peace":  # destellos junto a los dedos
        hx, hy = to_screen(x, feet, 175, 165)
        for i in range(3):
            tw = 0.5 + 0.5 * math.sin(t * 22 + i * 2)
            a_ = -1.9 + i * 0.6
            d.polygon(star_poly(hx + math.cos(a_) * 90, hy + math.sin(a_) * 90, 16 + 12 * tw, t),
                      fill=GOLD)
    if pose == "kiss":  # corazones que salen volando de la mano
        hx, hy = to_screen(x, feet, 640, 250)
        for i in range(3):
            q = prog(lp, 0.15 + i * 0.15, 0.7 + i * 0.1)
            if 0 < q < 1:
                cx = hx + 40 + ease_out(q) * (260 + i * 30)
                cy = hy - ease_out(q) * (300 + i * 60) + math.sin(q * 12 + i) * 18
                heart(d, cx, cy, (22 + 26 * back_out(clamp(q * 3), 2.0)) * (1 - 0.4 * q))
    # --- regalo: aparece cuando ella se va, cae, se sacude y se abre
    if ts < 3.2:
        return
    jx, jy, jr = jitter(t, 1.5, 1)
    ap = back_out(prog(ts, 3.2, 3.4), 2.4)
    float_y = 1300 + math.sin(ts * 10) * 10
    dp = prog(ts, 3.38, 3.55)
    base = float_y + (BOX_BASE - float_y) * back_out(dp, 1.3)
    sc = (0.55 + 0.45 * ease(dp)) * ap
    shake = math.sin(ts * 60) * 6 * (prog(ts, 3.55, 3.6) - prog(ts, 3.68, 3.72))
    leave = ease(prog(t, 3.95, 4.4))
    op = prog(t, 3.72, 4.45)
    draw_box(cv, BOX_X + jx, base + jy + leave * 1400, scale=sc, rot=shake * 0.5 + jr,
             open_p=op, t=t, shake=shake)
    burst_stars(cv, BOX_X, 1150, prog(t, 3.2, 3.8), seed=5, n=22, spread=(260, 520), full=True,
                big=1.6)
    burst_stars(cv, BOX_X, BOX_BASE - 300, prog(t, 3.72, 4.4))


def scene_ornaments(cv, t, front=True):
    """Adornos colgando (capa de primer plano: paralaje rapido)."""
    inn = back_out(prog(step(t), 4.2, 4.55), 1.4)
    out = ease(prog(t, 6.0, 6.35))
    if inn <= 0 or out >= 1:
        return
    off = -(cam_x(t) - cam_x(5.0)) * 1.5
    d = ImageDraw.Draw(cv.im)
    specs = [(170, 430, 0, 0.0), (330, 640, 1, 1.3), (930, 520, 2, 2.1)]
    for x0, length, i, ph in specs:
        L = length * inn - out * (length + 500)
        sway = math.sin(step(t) * 3.2 + ph) * 6 * inn
        ax = x0 + off
        bx = ax + math.sin(math.radians(sway)) * L
        by = math.cos(math.radians(sway)) * L
        d.line([(ax, -10), (bx, by)], fill=(176, 132, 60), width=3)
        place(cv, R["orn"][i], bx, by - 10, rot=-sway, anchor=(0.5, 0.06))
    place(cv, R["branch"], 1010 + off * 1.1, -60 - out * 400 + (1 - inn) * -300, rot=-8,
          anchor=(0.5, 0.0))


def scene2_card_car(cv, t):
    # la tarjeta vuela de izquierda a derecha, revoloteando
    p = prog(t, 4.3, 5.1)
    if 0 < p < 1:
        ts = step(t)
        x = -260 + ease(p) * (W + 520)
        y = 760 - math.sin(p * math.pi) * 180 + math.sin(ts * 9) * 30
        rot = -12 + math.sin(ts * 7) * 14
        flap = 0.75 + 0.25 * abs(math.cos(ts * 8))  # se "dobla" como papel al volar
        place(cv, R["card"], x, y, rot=rot, sx=flap)
    # el carro entra por la derecha y sale por la izquierda
    p = prog(t, 4.65, 5.45)
    if 0 < p < 1:
        ts = step(t)
        x = W + 360 - ease(p) * (W + 760)
        bump = -abs(math.sin(ts * 14)) * 10
        rot = math.sin(ts * 14) * 1.5
        y = 1430 + bump
        d = ImageDraw.Draw(cv.im)
        # nubecitas de humo de papel detras del carro
        for k in range(3):
            q = (ts * 3 + k / 3) % 1
            r = 14 + q * 26
            cx = x + 300 + q * 120
            d.ellipse((cx - r, y - 40 - r - q * 40, cx + r, y - 40 + r - q * 40),
                      fill=(252, 248, 240), outline=(200, 180, 160), width=3)
        place(cv, R["car"], x, y, rot=rot, anchor=(0.5, 1.0))


def world_off(t):
    return -(cam_x(t) - cam_x(5.6))


def tree_state(t):
    ts = step(t)
    grow = back_out(prog(ts, 5.2, 5.6), 1.8)
    fold = ease(prog(t, 6.1, 6.45))  # se pliega como pop-up de libro
    return grow, fold


GIFT_X, GIFT_Y = 640, 1720


def scene3_tree_gifts(cv, t, layer):
    grow, fold = tree_state(t)
    off = world_off(t)
    if layer == "back" and grow > 0 and fold < 1:
        jx, jy, jr = jitter(t, 1.2, 4)
        sway = math.sin(step(t) * 2.4) * 1.5
        place(cv, R["tree"], 600 + off + jx, 1640, rot=sway + jr, sx=grow, sy=grow * (1 - fold),
              anchor=(0.5, 1.0))
        # taza a un lado
        mg = back_out(prog(step(t), 5.55, 5.75), 2.0)
        place(cv, R["mug"], 255 + off * 1.15, 1660, scale=mg * (1 - fold), rot=-6 + jr,
              anchor=(0.5, 1.0))
    if layer == "gifts":
        g = prog(step(t), 5.45, 5.7)
        if g <= 0:
            return
        pick = 0.0
        fold = tree_state(t)[1]
        if fold >= 1:
            return
        hop = abs(math.sin(step(t) * 9)) * 22 * (1 - prog(t, 5.7, 6.05))
        place(cv, R["gifts"], GIFT_X + off, GIFT_Y - hop - (1 - back_out(g, 2.0)) * 300 - pick * 120,
              scale=0.4 + 0.6 * back_out(g, 2.0), sy=1 - fold, rot=math.sin(step(t) * 9) * 3,
              anchor=(0.5, 1.0))


def scene4_doll(cv, t):
    if t < 5.15 or t > 6.7:
        return
    ts = step(t)
    off = world_off(t)
    # entra caminando, se detiene a recoger, sale hacia la derecha
    walk_in = ease(prog(ts, 5.15, 5.9))
    walk_out = prog(ts, 6.05, 6.6) ** 1.5
    x = -380 + walk_in * (GIFT_X + off + 380 - 80) + walk_out * 900
    walking = (5.15 < ts < 5.9) or ts > 6.05
    ph = math.floor(t * 12)
    bob = -abs(math.sin(ph * math.pi / 3)) * 20 if walking else 0
    rot = (3 if ph % 2 else -3) if walking else 0
    feet = 1875
    place(cv, R["doll"], x, feet + bob, rot=rot, anchor=(0.5, 1.0))
    # regalos en brazos despues de recogerlos
    if ts >= 6.0:
        place(cv, R["gifts"], x + 30, feet - 470 + bob, scale=0.62, rot=rot * 1.4 - 4,
              anchor=(0.5, 0.5))


def scene_title(cv, t):
    p = prog(step(t), 6.3, 6.7)
    if p <= 0:
        return
    float_y = math.sin(t * 2.6) * 12 * prog(t, 6.7, 7.2)
    float_r = math.sin(t * 1.9) * 1.2 * prog(t, 6.7, 7.2)
    cy = 930 + float_y
    place(cv, R["label"], 540, cy + 10, scale=back_out(p, 1.6), rot=float_r * 0.6)
    p1 = back_out(prog(step(t), 6.4, 6.8), 2.4)
    p2 = back_out(prog(step(t), 6.55, 6.95), 2.4)
    place(cv, R["title1"], 540, cy - 75, scale=p1 * 0.95, rot=float_r - 2 * (1 - p1))
    place(cv, R["title2"], 545, cy + 125, scale=p2 * 0.95, rot=float_r * 1.3 - 3)

    # estrellitas que aparecen y titilan alrededor
    d = ImageDraw.Draw(cv.im)
    rng = np.random.default_rng(11)
    for i in range(16):
        a = 2 * math.pi * i / 16 + rng.uniform(-0.2, 0.2)
        rx, ry = rng.uniform(470, 530), rng.uniform(320, 380)
        sx, sy = 540 + math.cos(a) * rx, cy + math.sin(a) * ry
        born = 6.6 + i * 0.05
        if t < born:
            continue
        tw = 0.5 + 0.5 * math.sin(t * rng.uniform(5, 9) + i * 1.7)
        size = rng.uniform(14, 28) * back_out(prog(t, born, born + 0.25), 2.5) * (0.45 + 0.55 * tw)
        d.polygon(star_poly(sx, sy, size, 0.2 * math.sin(t + i)), fill=GOLD if i % 4 else RED)


def step_shake(t):
    """La camara 'siente' cada pisada: pequeño golpe vertical al tocar el piso."""
    for t0, t1 in ((0.0, 1.0), (3.05, 3.6)):
        if t0 <= t < t1 + 0.05:
            ph = ((t - t0) / STEP) % 1
            if ph < 0.15:
                return 7 * (1 - ph / 0.15)
    return 0


def render_frame(i):
    t = i / FPS
    cv = Canvas(Image.new("RGBA", (W, H), CREAM + (255,)))
    scene_bg(cv, t)
    scene3_tree_gifts(cv, t, "back")
    scene2_card_car(cv, t)
    scene3_tree_gifts(cv, t, "gifts")
    scene_title(cv, t)
    scene1_doll_gift(cv, t)
    scene_ornaments(cv, t)
    im = cv.im.convert("RGB")
    z = zoom(t)
    dy = step_shake(t)
    if abs(z - 1) > 1e-3 or dy:
        z = max(z, 1.012) if dy else z  # margen para el temblor
        cw, ch = W / z, H / z
        oy = (H - ch) / 2 - dy
        im = im.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, oy, (W + cw) / 2, oy + ch))
    return im.tobytes()


# ---------------------------------------------------------------- sonido

SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(0)

    def add(sig, at, gain=1.0):
        s = int(at * SR)
        e = min(n, s + len(sig))
        out[s:e] += sig[: e - s] * gain

    def tt(d):
        return np.arange(int(d * SR)) / SR

    def bell(f, d=1.2):
        x = tt(d)
        env = np.exp(-x * 4)
        return env * (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2.76 * x)
                      + 0.25 * np.sin(2 * np.pi * f * 5.4 * x) * np.exp(-x * 10))

    def jingle(d=0.5):  # cascabel: ruido brillante con modulacion rapida
        x = tt(d)
        nz = rng.normal(0, 1, len(x))
        nz = nz - np.convolve(nz, np.ones(4) / 4, "same")
        return nz * np.exp(-x * 9) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * x))

    def whoosh(d=0.6, up=True):
        x = tt(d)
        nz = rng.normal(0, 1, len(x))
        k = 30
        nz = np.convolve(nz, np.ones(k) / k, "same") * 4
        env = np.sin(np.pi * x / d) ** 2
        return nz * env

    def pop(f0=500, d=0.12):
        x = tt(d)
        f = f0 * (1 + 2 * np.exp(-x * 40))
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 30)

    def tap(d=0.06):
        x = tt(d)
        return rng.normal(0, 1, len(x)) * np.exp(-x * 80) * 0.5 + np.sin(2 * np.pi * 120 * x) * np.exp(-x * 50)

    def crunch(d=0.26):
        """Pasito ASMR: crujido granulado cercano (nieve/papel) + golpecito grave."""
        x = tt(d)
        dens = np.exp(-x * 14) * 0.35 + 0.02
        grains = (rng.random(len(x)) < dens) * rng.normal(0, 1, len(x))
        grains = np.convolve(grains, np.array([1, 0.6, 0.2]), "same")
        hiss = rng.normal(0, 1, len(x))
        hiss = hiss - np.convolve(hiss, np.ones(6) / 6, "same")
        body = (grains * 1.2 + hiss * 0.25) * np.exp(-x * 11)
        thump = np.sin(2 * np.pi * 85 * x) * np.exp(-x * 35) * 0.9
        return body + thump

    def mwah(d=0.42):
        """Besito: chasquido de labios + 'mua' tonal que baja."""
        x = tt(d)
        smack = rng.normal(0, 1, len(x)) * np.exp(-x * 120) * 0.8
        f = 520 - 260 * (x / d)
        vox = np.sin(2 * np.pi * np.cumsum(f) / SR)
        vox = (vox + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)) * np.sin(np.pi * np.clip(x / d, 0, 1)) ** 1.5
        return smack + vox * 0.5 * (x > 0.03)

    def flip(d=0.08):  # volteo de papel entre poses
        x = tt(d)
        nz = rng.normal(0, 1, len(x))
        return np.convolve(nz, np.ones(8) / 8, "same") * 3 * np.exp(-x * 45)

    # cajita de musica muy suave de fondo
    notes = [659, 784, 988, 784, 880, 1047, 880, 784, 659, 784, 988, 1175, 1047, 988, 880, 784,
             659, 784, 988, 1319, 1175, 1047]
    for k, f in enumerate(notes):
        add(bell(f, 1.0) * 0.5, 0.2 + k * 0.36, 0.035)
    # entra caminando: pasitos ASMR
    for k in range(4):
        add(crunch(), k * STEP + 0.01, 0.75)  # talon
        add(crunch(0.15), k * STEP + 0.08, 0.4)  # punta
    for at in (1.0, 1.5, 2.0, 2.7):  # cada cambio de pose
        add(flip(), at, 0.35)
    # saluda: "swish swish" + campanitas de hola
    for k in range(4):
        add(whoosh(0.13), 1.04 + k * 0.1, 0.16)
    for k, f in enumerate([1047, 1319]):
        add(bell(f, 0.8), 1.05 + k * 0.12, 0.12)
    # paz: pop + destellos
    add(pop(700, 0.1), 1.5, 0.3)
    for k, f in enumerate([2093, 2637, 3136]):
        add(bell(f, 0.7), 1.55 + k * 0.06, 0.08)
    # guiño ("ting") + besito "mua" + corazones que suben
    add(bell(2637, 0.5), 2.02, 0.12)
    add(mwah(), 2.12, 0.55)
    for k, f in enumerate([1319, 1568, 1976]):
        add(bell(f, 0.6), 2.2 + k * 0.15, 0.08)
    # se despide
    for k in range(3):
        add(whoosh(0.13), 2.73 + k * 0.1, 0.14)
    add(bell(1319, 0.6), 2.75, 0.1)
    add(bell(1047, 0.6), 2.87, 0.1)
    # se va caminando
    for k in range(2):
        add(crunch(), 3.06 + k * STEP, 0.7 - k * 0.15)
        add(crunch(0.15), 3.13 + k * STEP, 0.35 - k * 0.08)
    # aparece el regalo, cae, se sacude y se abre
    for k, f in enumerate([1568, 2093, 2637]):
        add(bell(f, 1.0), 3.2 + k * 0.05, 0.1)
    add(jingle(0.5), 3.22, 0.1)
    add(pop(300), 3.52, 0.35)
    for k in range(3):
        add(jingle(0.2), 3.56 + k * 0.05, 0.07)
    for k in range(6):
        add(jingle(0.5), 3.72 + k * 0.05, 0.12)
    for k, f in enumerate([1319, 1568, 2093]):
        add(bell(f, 1.2), 3.74 + k * 0.07, 0.1)
    add(whoosh(0.8), 4.3, 0.25)  # tarjeta
    add(whoosh(0.8), 4.65, 0.22)  # carro
    for k, f in enumerate([523, 659]):
        x = tt(0.12)
        add(np.sign(np.sin(2 * np.pi * f * x)) * np.exp(-x * 8) * 0.3, 4.95 + k * 0.15, 0.12)
    add(pop(420), 5.2, 0.35)  # arbol
    for k in range(3):
        add(pop(600 + k * 120), 5.45 + k * 0.07, 0.3)  # regalos
    add(pop(700), 5.56, 0.25)  # taza
    add(whoosh(0.5), 6.1, 0.18)  # se pliega
    for k, f in enumerate([1047, 1319, 1568, 2093, 2637]):  # titulo
        add(bell(f, 1.6), 6.35 + k * 0.07, 0.11)
    for k in range(12):
        add(bell(2637 + 400 * (k % 3), 0.6) * 0.5, 6.8 + k * 0.09, 0.05)
    add(jingle(0.8), 6.4, 0.1)

    fade = np.ones(n, np.float32)
    fl = int(0.4 * SR)
    fade[-fl:] = np.linspace(1, 0, fl)
    out *= fade
    out /= max(1e-6, np.abs(out).max()) / 0.85
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- main


def main():
    os.makedirs("out", exist_ok=True)
    init()
    if "--still" in sys.argv:
        for s in sys.argv[sys.argv.index("--still") + 1:]:
            i = round(float(s) * FPS)
            Image.frombytes("RGB", (W, H), render_frame(i)).save(f"out/still_{s}.png")
        return
    synth_audio("out/audio.wav")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "out/audio.wav",
           "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
           "out/vlogmas_del_dia_con_bri.mp4"]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=init) as pool:
        for k, fr in enumerate(pool.imap(render_frame, range(NF), chunksize=4)):
            ff.stdin.write(fr)
            if k % 30 == 0:
                print("frame", k, flush=True)
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
