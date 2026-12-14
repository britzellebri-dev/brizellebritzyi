"""La Frutera — reel de cierre de año (20 localidades).

Diseño en unidades de 720×1280. Se dibuja a escala S y se reduce (antialias).
  python3 render.py video   -> out/frames/f%04d.jpg (720x1280, 30 fps, 22 s)
  python3 render.py cover   -> entregas/LaFrutera_CierreAno_Cover_1080x1920.jpg
  python3 render.py still T -> out/still_T.png (revisión)
"""
import json, math, os, random, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 720, 1280, 30, 22.0

# Paleta
BG_DARK = (8, 46, 30)
BG_MID = (16, 78, 50)
RED = (200, 22, 42)
RED_DK = (150, 12, 28)
GOLD = (232, 185, 74)
GOLD_LT = (250, 220, 140)
CREAM = (255, 244, 220)
MAP_FILL = (160, 214, 96)
MAP_DK = (120, 176, 70)
CARD_GREEN = (200, 236, 160)
TXT_GREEN = (18, 72, 42)

F_XB = os.path.join(HERE, "fonts/Poppins-ExtraBold.ttf")
F_B = os.path.join(HERE, "fonts/Poppins-Bold.ttf")
F_IT = os.path.join(HERE, "fonts/PlayfairDisplay-Italic.ttf")

# Localidades en orden (nombre, lon, lat, foto o None)
LOCS = [
    ("Lajas", -67.075, 18.035, "lajas"),
    ("San Germán", -67.035, 18.085, None),
    ("Mayagüez Alturas", -67.125, 18.225, None),
    ("Mayagüez Mall", -67.155, 18.180, None),
    ("San Sebastián", -66.990, 18.337, "san-sebastian"),
    ("Aguadilla", -67.150, 18.430, "aguadilla"),
    ("Isabela", -67.020, 18.495, None),
    ("Hatillo", -66.790, 18.470, "hatillo"),
    ("Yauco", -66.850, 18.035, None),
    ("Ponce Baramaya", -66.640, 18.030, "ponce-baramaya"),
    ("Ponce Walmart (Ponce 14)", -66.575, 18.010, "ponce-14"),
    ("Santa Isabel", -66.400, 17.975, "santa-isabel"),
    ("Toa Baja", -66.250, 18.440, "toa-baja"),
    ("Bayamón", -66.165, 18.385, "bayamon"),
    ("Guaynabo", -66.110, 18.365, "guaynabo"),
    ("Santurce", -66.060, 18.440, "santurce"),
    ("Caguas", -66.040, 18.230, "caguas"),
    ("Plaza Carolina", -65.965, 18.390, "plaza-carolina"),
    ("Carolina Escorial", -65.995, 18.420, "carolina-escorial"),
    ("Canóvanas", -65.900, 18.375, "canovanas"),
]

T_PINS = 3.4
PIN_STEP = 0.5
FALL = 0.28
def pin_time(i):
    return T_PINS + PIN_STEP * i

# ---------------- utilidades ----------------
_fonts = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, int(size))
    return _fonts[k]

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_back(x):
    x = clamp(x); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def fade(t, a, b, fin=0.35, fout=0.35):
    """Opacidad de un elemento visible entre a y b."""
    if t < a or t > b: return 0.0
    return clamp((t - a) / fin) * clamp((b - t) / fout) if fout > 0 else clamp((t - a) / fin)

def alpha_paste(base, img, xy, alpha=1.0):
    if alpha <= 0.003: return
    if alpha < 0.999:
        a = img.getchannel("A").point(lambda v: int(v * alpha))
        img = img.copy(); img.putalpha(a)
    base.alpha_composite(img, (int(round(xy[0])), int(round(xy[1]))))

# ---------------- mapa ----------------
GEO = json.load(open(os.path.join(HERE, "pr.json")))
LON0, LON1, LAT0, LAT1 = -67.30, -65.20, 17.86, 18.54
KX = math.cos(math.radians(18.2))
MAP_X0, MAP_W = 14, 692
MAP_SC = MAP_W / ((LON1 - LON0) * KX)
MAP_H = (LAT1 - LAT0) * MAP_SC
MAP_Y0 = 292

def proj(lon, lat):
    return (MAP_X0 + (lon - LON0) * KX * MAP_SC, MAP_Y0 + (LAT1 - lat) * MAP_SC)

def build_map(S):
    w, h = int(W * S), int((MAP_H + 60) * S)
    oy = MAP_Y0 - 20
    polys = []
    for poly in GEO["coordinates"]:
        ring = poly[0]
        pts = [((proj(lo, la)[0]) * S, (proj(lo, la)[1] - oy) * S) for lo, la in ring]
        polys.append(pts)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # sombra (relieve)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for p in polys:
        d.polygon([(x + 6 * S, y + 12 * S) for x, y in p], fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(8 * S)); layer.alpha_composite(sh)
    ex = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(ex)
    for p in polys:
        d.polygon([(x, y + 7 * S) for x, y in p], fill=MAP_DK + (255,))
    layer.alpha_composite(ex)
    d = ImageDraw.Draw(layer)
    for p in polys:
        d.polygon(p, fill=MAP_FILL + (255,))
    # luz suave arriba
    hl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); dh = ImageDraw.Draw(hl)
    for p in polys:
        dh.polygon([(x, y - 3 * S) for x, y in p], fill=(255, 255, 255, 40))
    mask = Image.new("L", (w, h), 0); dm = ImageDraw.Draw(mask)
    for p in polys: dm.polygon(p, fill=255)
    hl.putalpha(Image.composite(hl.getchannel("A"), Image.new("L", (w, h), 0), mask))
    layer.alpha_composite(hl)
    d = ImageDraw.Draw(layer)
    for p in polys:
        d.line(p + [p[0]], fill=GOLD + (255,), width=max(1, int(3.2 * S)), joint="curve")
    return layer, oy

# ---------------- sprites ----------------
def pin_sprite(S, color=RED):
    pw, ph = 30, 42
    s = 4
    im = Image.new("RGBA", (pw * s, ph * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = pw * s / 2 - 2 * s
    cx, cy = pw * s / 2, r + 2 * s
    d.polygon([(cx - r * 0.78, cy + r * 0.62), (cx + r * 0.78, cy + r * 0.62), (cx, ph * s - s)], fill=GOLD + (255,))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD + (255,))
    r2 = r - 2.4 * s
    d.polygon([(cx - r2 * 0.78, cy + r2 * 0.62), (cx + r2 * 0.78, cy + r2 * 0.62), (cx, ph * s - 4.2 * s)], fill=color + (255,))
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=color + (255,))
    d.ellipse([cx - r * 0.38, cy - r * 0.38, cx + r * 0.38, cy + r * 0.38], fill=(255, 255, 255, 255))
    d.ellipse([cx - r2 * 0.7, cy - r2 * 0.8, cx - r2 * 0.25, cy - r2 * 0.35], fill=(255, 255, 255, 70))
    im = im.resize((int(pw * S), int(ph * S)), Image.LANCZOS)
    return im, pw, ph

def glow(S, color, r):
    n = int(r * 2 * S) + 2
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([n * 0.3, n * 0.3, n * 0.7, n * 0.7], fill=color + (200,))
    return im.filter(ImageFilter.GaussianBlur(n * 0.12))

def text_img(txt, fpath, size, S, fill, stroke=0, stroke_fill=None, shadow=True, spacing=0):
    f = font(fpath, size * S)
    bb = f.getbbox(txt, stroke_width=int(stroke * S))
    pad = int(14 * S)
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - bb[0] + 2 * S, pad - bb[1] + 4 * S), txt, font=f, fill=(0, 0, 0, 150),
                                stroke_width=int(stroke * S), stroke_fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * S)))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=fill + (255,),
                            stroke_width=int(stroke * S), stroke_fill=(stroke_fill or fill) + (255,))
    return im, pad

def fit_size(txt, fpath, size, maxw):
    f = font(fpath, size)
    while f.getlength(txt) > maxw and size > 10:
        size -= 1; f = font(fpath, size)
    return size

def put_text(base, S, txt, fpath, size, cy, fill, alpha=1.0, stroke=0, stroke_fill=None, scale=1.0, maxw=640):
    size = fit_size(txt, fpath, size, maxw)
    im, pad = text_img(txt, fpath, size * scale, S, fill, stroke, stroke_fill)
    alpha_paste(base, im, (W * S / 2 - im.width / 2, cy * S - im.height / 2), alpha)

# ---------------- tarjetas ----------------
CARD_W, CARD_H = 384, 480
CARD_X, CARD_Y = (W - CARD_W) / 2, 578

def build_card(S, i):
    name, _, _, foto = LOCS[i]
    bw = 6
    w, h = int((CARD_W + 2 * bw) * S), int((CARD_H + 2 * bw) * S)
    card = Image.new("RGBA", (w + int(40 * S), h + int(40 * S)), (0, 0, 0, 0))
    ox = oy = int(20 * S)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([ox + 4 * S, oy + 12 * S, ox + w + 4 * S, oy + h + 12 * S], radius=int(22 * S), fill=(0, 0, 0, 170))
    card.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * S)))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([ox, oy, ox + w, oy + h], radius=int(22 * S), fill=GOLD + (255,))
    iw, ih = int(CARD_W * S), int(CARD_H * S)
    if foto:
        src = Image.open(os.path.join(HERE, "fotos", foto + ".jpg")).convert("RGB")
        # relleno difuminado + foto completa (contain)
        sc = max(iw / src.width, ih / src.height)
        bg = src.resize((int(src.width * sc) + 1, int(src.height * sc) + 1), Image.LANCZOS)
        bg = bg.crop(((bg.width - iw) // 2, (bg.height - ih) // 2, (bg.width - iw) // 2 + iw, (bg.height - ih) // 2 + ih))
        bg = bg.filter(ImageFilter.GaussianBlur(18 * S)).point(lambda v: int(v * 0.55))
        sc = min(iw / src.width, ih / src.height)
        fg = src.resize((int(src.width * sc), int(src.height * sc)), Image.LANCZOS)
        bg.paste(fg, ((iw - fg.width) // 2, (ih - fg.height) // 2))
        inner = bg.convert("RGBA")
    else:
        inner = Image.new("RGBA", (iw, ih), CARD_GREEN + (255,))
        di = ImageDraw.Draw(inner)
        pin, _, _ = pin_sprite(S * 2.6)
        inner.alpha_composite(pin, (int(iw / 2 - pin.width / 2), int(ih * 0.13)))
        words = name.split(" ")
        lines = [name] if len(words) == 1 else [" ".join(words[:-1]), words[-1]] if len(name) > 11 else [name]
        y = ih * 0.52
        for ln in lines:
            sz = fit_size(ln, F_XB, 58, CARD_W - 50)
            f = font(F_XB, sz * S)
            di.text((iw / 2, y), ln, font=f, fill=TXT_GREEN + (255,), anchor="mm")
            y += sz * 1.15 * S
        f = font(F_B, 24 * S)
        di.text((iw / 2, ih * 0.88), "¡Te esperamos!", font=f, fill=TXT_GREEN + (210,), anchor="mm")
    m = Image.new("L", (iw, ih), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, iw - 1, ih - 1], radius=int(17 * S), fill=255)
    inner.putalpha(m)
    card.alpha_composite(inner, (ox + int(bw * S), oy + int(bw * S)))
    return card, ox

def build_badge(S, n):
    r = 36
    s = int((r * 2 + 16) * S)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s / 2
    sh = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([c - r * S + 2 * S, c - r * S + 5 * S, c + r * S + 2 * S, c + r * S + 5 * S], fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * S)))
    d.ellipse([c - r * S, c - r * S, c + r * S, c + r * S], fill=GOLD + (255,))
    rr = r - 4
    d.ellipse([c - rr * S, c - rr * S, c + rr * S, c + rr * S], fill=RED + (255,))
    d.text((c, c + 1 * S), str(n), font=font(F_XB, (34 if n < 10 else 30) * S), fill=(255, 255, 255, 255), anchor="mm")
    return im

# ---------------- escena fija ----------------
def build_static(S):
    w, h = int(W * S), int(H * S)
    bg = Image.new("RGBA", (w, h), BG_DARK + (255,))
    rad = Image.radial_gradient("L").resize((w * 2, h * 2))
    rad = rad.crop((w // 2, h // 2 - int(80 * S), w // 2 + w, h // 2 + h - int(80 * S)))
    mid = Image.new("RGBA", (w, h), BG_MID + (255,))
    bg = Image.composite(bg, mid, rad)
    # textura suave: patrón de estrellitas tenues
    rnd = random.Random(7); d = ImageDraw.Draw(bg)
    for _ in range(70):
        x, y = rnd.uniform(0, w), rnd.uniform(200 * S, h - 100 * S); r = rnd.uniform(1, 2.2) * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 200, 40))
    # franja superior
    d.rectangle([0, 0, w, 150 * S], fill=RED + (255,))
    d.rectangle([0, 143 * S, w, 150 * S], fill=GOLD + (255,))
    d.rectangle([0, 150 * S, w, 153 * S], fill=RED_DK + (255,))
    put_text(bg, S, "LA FRUTERA", F_XB, 64, 62, (255, 255, 255))
    put_text(bg, S, "Despidiendo el año · 20 localidades", F_B, 26, 116, GOLD_LT)
    # franja inferior
    d = ImageDraw.Draw(bg)
    d.rectangle([0, (H - 76) * S, w, h], fill=RED + (255,))
    d.rectangle([0, (H - 76) * S, w, (H - 70) * S], fill=GOLD + (255,))
    put_text(bg, S, "@lafruterapr", F_XB, 34, H - 36, (255, 255, 255))
    return bg

# Lucecitas
LIGHT_COLS = [(255, 70, 70), (255, 205, 70), (90, 220, 110), (80, 170, 255), (255, 255, 235)]
def wire_y(x):
    # cable con 3 curvas colgando bajo la franja
    seg = W / 3
    u = (x % seg) / seg
    return 158 + 34 * math.sin(math.pi * u)

def draw_lights(base, S, t, glows):
    d = ImageDraw.Draw(base)
    pts = [(x * S, wire_y(x) * S) for x in range(0, W + 1, 4)]
    d.line(pts, fill=(30, 30, 24, 255), width=max(1, int(2.2 * S)))
    n = 22
    for k in range(n):
        x = (k + 0.5) * W / n
        y = wire_y(x) + 6
        col = LIGHT_COLS[k % len(LIGHT_COLS)]
        tw = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 3.2 + k * 1.7)) if (k + int(t * 2)) % 3 else 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 5 + k))
        g = glows[k % len(LIGHT_COLS)]
        alpha_paste(base, g, (x * S - g.width / 2, (y + 6) * S - g.height / 2), tw)
        d.rectangle([(x - 3) * S, (y - 4) * S, (x + 3) * S, (y + 2) * S], fill=(70, 70, 60, 255))
        bc = tuple(int(c * (0.6 + 0.4 * tw)) for c in col)
        d.ellipse([(x - 5.5) * S, (y) * S, (x + 5.5) * S, (y + 15) * S], fill=bc + (255,))
        d.ellipse([(x - 3) * S, (y + 2.5) * S, (x - 0.5) * S, (y + 7) * S], fill=(255, 255, 255, int(150 * tw)))

# Bolitas de Navidad
def ball(S, r, col):
    s = int((r * 2 + 8) * S)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    d.ellipse([c - r * S, c - r * S, c + r * S, c + r * S], fill=col + (255,))
    dark = tuple(int(v * 0.6) for v in col)
    sh = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([c - r * S * 0.4, c - r * S * 0.2, c + r * S * 1.3, c + r * S * 1.3], fill=dark + (200,))
    sh = sh.filter(ImageFilter.GaussianBlur(r * S * 0.35))
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([c - r * S, c - r * S, c + r * S, c + r * S], fill=255)
    sh.putalpha(Image.composite(sh.getchannel("A"), Image.new("L", (s, s), 0), m))
    im.alpha_composite(sh)
    hl = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([c - r * S * 0.62, c - r * S * 0.66, c - r * S * 0.12, c - r * S * 0.2], fill=(255, 255, 255, 170))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(r * S * 0.08)))
    # tapita
    d.rectangle([c - r * S * 0.28, c - r * S - 6 * S, c + r * S * 0.28, c - r * S + 2 * S], fill=GOLD_LT + (255,))
    return im

ORN = [  # x, largo de hilo, radio, color, fase
    (34, 92, 25, RED, 0.0), (82, 52, 17, GOLD, 1.3), (122, 26, 12, RED, 2.1),
    (W - 34, 92, 25, RED, 0.7), (W - 82, 52, 17, GOLD, 2.4), (W - 122, 26, 12, RED, 1.0),
]
BOT_ORN = [(40, H - 106, 24, RED), (84, H - 98, 16, GOLD), (W - 40, H - 106, 24, RED), (W - 84, H - 98, 16, GOLD)]

def draw_ornaments(base, S, t, balls):
    d = ImageDraw.Draw(base)
    for k, (x, L, r, col, ph) in enumerate(ORN):
        ang = 0.07 * math.sin(t * 1.6 + ph)
        y0 = 150
        bx, by = x + math.sin(ang) * L, y0 + math.cos(ang) * L
        d.line([(x * S, y0 * S), (bx * S, by * S)], fill=GOLD + (255,), width=max(1, int(2 * S)))
        b = balls[k]
        alpha_paste(base, b, (bx * S - b.width / 2, (by + r + 4) * S - b.height / 2 - 4 * S))
    for k, (x, y, r, col) in enumerate(BOT_ORN):
        b = balls[6 + k]
        alpha_paste(base, b, (x * S - b.width / 2, y * S - b.height / 2))

# Nieve
rnd = random.Random(42)
FLAKES = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.2, 3.6), rnd.uniform(28, 70),
           rnd.uniform(0, 6.28), rnd.uniform(0.35, 0.9)) for _ in range(140)]
def draw_snow(base, S, t):
    d = ImageDraw.Draw(base)
    for x0, y0, r, v, ph, a in FLAKES:
        y = (y0 + v * t) % (H + 20) - 10
        x = x0 + 14 * math.sin(t * 0.9 + ph)
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(255, 255, 255, int(255 * a)))

# Destellos de celebración
SPARK = [(random.Random(i).uniform(0, 6.28), random.Random(i + 99).uniform(60, 330), random.Random(i + 7).choice([GOLD_LT, CREAM, (255, 90, 90), GOLD]))
         for i in range(46)]
T_DONE = pin_time(19) + FALL
def draw_sparks(base, S, t):
    u = (t - T_DONE) / 1.4
    if u < 0 or u > 1: return
    d = ImageDraw.Draw(base)
    cx, cy = W / 2, MAP_Y0 + MAP_H / 2
    for ang, dist, col in SPARK:
        rr = dist * ease_out(u)
        x, y = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.55 + 40 * u * u
        s = 4.5 * (1 - u)
        a = int(255 * (1 - u))
        d.polygon([((x) * S, (y - s * 2) * S), ((x + s * 0.6) * S, y * S), (x * S, (y + s * 2) * S), ((x - s * 0.6) * S, y * S)], fill=col + (a,))
        d.polygon([((x - s * 2) * S, y * S), (x * S, (y - s * 0.6) * S), ((x + s * 2) * S, y * S), (x * S, (y + s * 0.6) * S)], fill=col + (a,))

# ---------------- escena completa ----------------
class Scene:
    def __init__(self, S):
        self.S = S
        self.static = build_static(S)
        self.map, self.map_oy = build_map(S)
        self.pin, self.pw, self.ph = pin_sprite(S)
        self.glows = [glow(S, c, 14) for c in LIGHT_COLS]
        self.balls = [ball(S, r, c) for (_, _, r, c, _) in ORN] + [ball(S, r, c) for (_, _, r, c) in BOT_ORN]
        self.cards = [build_card(S, i) for i in range(20)]
        self.badges = [build_badge(S, n + 1) for n in range(20)]
        self.pinpos = [proj(lo, la) for _, lo, la, _ in LOCS]

    def draw_pins(self, base, t):
        S = self.S
        d = ImageDraw.Draw(base)
        for i, (x, y) in enumerate(self.pinpos):
            t0 = pin_time(i)
            if t < t0: continue
            u = (t - t0)
            if u < FALL:
                k = ease_out(u / FALL) if False else (u / FALL) ** 2
                dy = -110 * (1 - k); sq = 1.0
            else:
                v = u - FALL
                dy = -9 * math.exp(-v * 10) * abs(math.sin(v * 18)) if v < 0.5 else 0
                sq = 1.0
            # pulso final
            pul = 1.0
            if t > 13.9 and t < 16.5:
                pul = 1 + 0.08 * max(0, math.sin((t - 13.9) * 6 - i * 0.35))
            # sombra
            if u >= FALL * 0.4:
                sa = int(110 * clamp(u / FALL))
                d.ellipse([(x - 7) * S, (y - 2.5) * S, (x + 7) * S, (y + 2.5) * S], fill=(20, 50, 20, sa))
            # onda dorada al caer
            if FALL <= u < FALL + 0.45:
                q = (u - FALL) / 0.45
                rr = 6 + 26 * ease_out(q)
                d.ellipse([(x - rr) * S, (y - rr * 0.45) * S, (x + rr) * S, (y + rr * 0.45) * S],
                          outline=GOLD_LT + (int(230 * (1 - q)),), width=max(1, int(2.4 * S)))
            p = self.pin
            if pul != 1.0:
                p = p.resize((int(p.width * pul), int(p.height * pul)), Image.BILINEAR)
            alpha_paste(base, p, (x * S - p.width / 2, (y + dy) * S - p.height + 1 * S), clamp(u / 0.15))

    def draw_card(self, base, t):
        S = self.S
        if t < T_PINS or t > 14.2: return
        i = min(19, int((t - T_PINS) / PIN_STEP))
        u = t - pin_time(i)
        out = clamp((14.2 - t) / 0.3)
        sc = 0.9 + 0.1 * ease_back(u / 0.22)
        a = clamp(u / 0.1) * out
        card, ox = self.cards[i]
        c = card if sc >= 0.999 else card.resize((int(card.width * sc), int(card.height * sc)), Image.BILINEAR)
        cx, cy = W / 2, CARD_Y + CARD_H / 2 + 6
        alpha_paste(base, c, (cx * S - c.width / 2, cy * S - c.height / 2), a)
        # numero
        b = self.badges[i]
        bs = 0.6 + 0.4 * ease_back(u / 0.25)
        bb = b.resize((int(b.width * bs), int(b.height * bs)), Image.BILINEAR)
        alpha_paste(base, bb, ((CARD_X + 6) * S - bb.width / 2, (CARD_Y + 8) * S - bb.height / 2), a)
        # nombre
        put_text(base, S, LOCS[i][0], F_XB, 40, CARD_Y + CARD_H + 48, CREAM, alpha=a, maxw=600)

    def draw_texts(self, base, t):
        S = self.S
        # 1: intro
        a = fade(t, 0.15, 3.4, 0.45, 0.3)
        if a:
            k = ease_out((t - 0.15) / 0.6)
            put_text(base, S, "Todo el año", F_XB, 52, 650 + 20 * (1 - k), CREAM, a)
            put_text(base, S, "presentándoles", F_XB, 52, 716 + 20 * (1 - k), CREAM, a)
            put_text(base, S, "nuestras localidades...", F_XB, 46, 780 + 20 * (1 - k), CREAM, a)
            a2 = a * clamp((t - 1.1) / 0.4)
            put_text(base, S, "una a una", F_IT, 74, 890, GOLD, a2, scale=0.85 + 0.15 * ease_back((t - 1.1) / 0.45))
        # 3: ya nos conociste
        a = fade(t, 13.9, 16.5, 0.3, 0.3)
        if a:
            put_text(base, S, "¡YA NOS CONOCISTE!", F_XB, 60, 680, RED, a, stroke=2.6, stroke_fill=CREAM,
                     scale=0.8 + 0.2 * ease_back((t - 13.9) / 0.4))
            a2 = a * clamp((t - 14.25) / 0.3)
            put_text(base, S, "20 localidades", F_XB, 76, 800, CREAM, a2)
            a3 = a * clamp((t - 14.6) / 0.3)
            put_text(base, S, "Un mismo sabor fresco", F_IT, 58, 910, GOLD, a3)
        # 4: vienen más cosas
        a = fade(t, 16.5, 19.5, 0.3, 0.3)
        if a:
            put_text(base, S, "Y esto no termina aquí...", F_B, 44, 690, CREAM, a)
            a2 = a * clamp((t - 17.0) / 0.35)
            sc = 0.75 + 0.25 * ease_back((t - 17.0) / 0.45)
            put_text(base, S, "VIENEN", F_XB, 100, 815, GOLD, a2, scale=sc)
            put_text(base, S, "MÁS COSAS", F_XB, 100, 925, GOLD, a2, scale=sc)
        # 5: cierre
        a = fade(t, 19.5, 22.5, 0.3, 0.3)
        if a:
            put_text(base, S, "¿Cuál es la tuya?", F_XB, 62, 680, CREAM, a)
            a2 = a * clamp((t - 19.85) / 0.3)
            put_text(base, S, "Comenta tu pueblo", F_XB, 56, 775, GOLD, a2)
            a3 = a * clamp((t - 20.3) / 0.35)
            put_text(base, S, "¡Feliz Año Nuevo!", F_IT, 78, 920, GOLD_LT, a3, scale=0.85 + 0.15 * ease_back((t - 20.3) / 0.45))

    def frame(self, t, out_size=(W, H)):
        S = self.S
        base = self.static.copy()
        # mapa (leve zoom al completarse)
        z = 1.0
        if t > 13.9:
            z = 1 + 0.035 * ease_out((t - 13.9) / 0.8)
        mp = self.map
        if z != 1.0:
            mp = mp.resize((int(mp.width * z), int(mp.height * z)), Image.BILINEAR)
            layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
        base.alpha_composite(mp, (int(W * S / 2 - mp.width / 2), int((self.map_oy + MAP_H / 2 + 20) * S - mp.height / 2)))
        self.draw_pins(base, t)
        draw_sparks(base, S, t)
        self.draw_card(base, t)
        self.draw_texts(base, t)
        draw_lights(base, S, t, self.glows)
        draw_ornaments(base, S, t, self.balls)
        draw_snow(base, S, t)
        return base.convert("RGB").resize(out_size, Image.LANCZOS)

_scene = None
def _init(S):
    global _scene; _scene = Scene(S)

def _job(n):
    t = n / FPS
    _scene.frame(t).save(os.path.join(HERE, "out/frames/f%04d.jpg" % n), quality=95)
    return n

if __name__ == "__main__":
    mode = sys.argv[1]
    os.makedirs(os.path.join(HERE, "out/frames"), exist_ok=True)
    if mode == "still":
        sc = Scene(2)
        for a in sys.argv[2:]:
            sc.frame(float(a)).save(os.path.join(HERE, "out/still_%s.png" % a))
    elif mode == "cover":
        os.makedirs(os.path.join(HERE, "entregas"), exist_ok=True)
        sc = Scene(3)
        sc.frame(15.6, (1080, 1920)).save(os.path.join(HERE, "entregas/LaFrutera_CierreAno_Cover_1080x1920.jpg"), quality=95)
    elif mode == "video":
        N = int(DUR * FPS)
        with Pool(4, initializer=_init, initargs=(2,)) as p:
            for k, _ in enumerate(p.imap_unordered(_job, range(N), chunksize=4)):
                if k % 100 == 0: print(k, flush=True)
