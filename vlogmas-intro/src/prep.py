"""Recorta las ilustraciones originales (fondo fuera) sin cambiar su color ni su trazo.

Uso:  python3 src/prep.py      (desde vlogmas-intro/)
Lee assets/original/*, escribe assets/cut/*.png y assets/paper.jpg
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

O = "assets/original/"
C = "assets/cut/"


def load(name):
    return np.asarray(Image.open(O + name).convert("RGB")).astype(np.float32)


def bg_mask(rgb, thr, border_bg=True):
    """Fondo = píxeles parecidos al color de las esquinas y conectados con el borde."""
    h, w, _ = rgb.shape
    corners = np.concatenate([rgb[:8, :8].reshape(-1, 3), rgb[:8, -8:].reshape(-1, 3),
                              rgb[-8:, :8].reshape(-1, 3), rgb[-8:, -8:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    d = np.sqrt(((rgb - bg) ** 2).sum(-1))
    near = d < thr
    if not border_bg:
        return near, d
    lab, n = ndi.label(near)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    edge = edge[edge > 0]
    return np.isin(lab, edge), d


def keep_largest(mask, open_r=0):
    m = mask
    if open_r:
        st = ndi.generate_binary_structure(2, 1)
        m = ndi.binary_opening(mask, st, iterations=open_r)
    lab, n = ndi.label(m)
    if n == 0:
        return mask
    sizes = ndi.sum(m, lab, range(1, n + 1))
    big = lab == (np.argmax(sizes) + 1)
    if open_r:  # recupera el borde fino perdido al abrir, solo dentro de la máscara original
        big = ndi.binary_dilation(big, iterations=open_r + 1) & mask
    return big


def save(rgb, fg, name, feather=1.2, crop=True):
    fg = ndi.binary_fill_holes(fg) if False else fg
    a = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(feather))
    a = np.asarray(a).astype(np.float32) / 255
    a = np.clip((a - 0.15) / 0.7, 0, 1)  # borde suave pero sin halo
    out = np.dstack([rgb, a * 255]).astype(np.uint8)
    if crop:
        ys, xs = np.where(a > 0.02)
        out = out[max(ys.min() - 4, 0):ys.max() + 5, max(xs.min() - 4, 0):xs.max() + 5]
    Image.fromarray(out, "RGBA").save(C + name)
    print(name, out.shape[1], "x", out.shape[0])


def sub(rgb, x0, y0, x1, y1):
    return rgb[y0:y1, x0:x1].copy()


# 1) Mi muñequita: ya viene con transparencia; solo se recorta el margen.
im = Image.open(O + "britzy.png").convert("RGBA")
im.crop(im.getbbox()).save(C + "britzy.png")
print("britzy.png", im.getbbox())

# 2) Árbol de Navidad en espiral
r = load("arbol.jpg")
bg, _ = bg_mask(r, 28)
save(r, ~bg, "arbol.png")

# 3) Esferas: cada una por separado, sin los hilos (se dibujan en la animación para que se balanceen)
r = load("esferas.jpg")
paper = np.array([246, 228, 196], np.float32)
fg = np.sqrt(((r - paper) ** 2).sum(-1)) > 42
fg = ndi.binary_fill_holes(ndi.binary_closing(fg, iterations=2))
HH, WW = fg.shape
gy, gx = np.mgrid[0:HH, 0:WW]
shape = {  # cada esfera: círculo exacto + su tapita dorada (para separarla de sus vecinas)
    "esfera-roja.png": ((gx - 565) ** 2 + (gy - 503) ** 2 < 198 ** 2) | ((gx > 518) & (gx < 616) & (gy > 190) & (gy < 340) & fg),
    "esfera-verde.png": ((gx - 807) ** 2 + (gy - 817) ** 2 < 173 ** 2) | ((gx > 762) & (gx < 856) & (gy > 528) & (gy < 680) & fg),
    "esfera-rosa.png": np.ones_like(fg),
}
for name, (x0, y0, x1, y1) in {
    "esfera-roja.png": (350, 190, 780, 710),
    "esfera-verde.png": (625, 530, 995, 1000),
    "esfera-rosa.png": (465, 885, 770, 1430),
}.items():
    if name == "esfera-rosa.png":
        rr = sub(r, x0, y0, x1, y1)
        notgreen = ~(rr[..., 1] > rr[..., 0] - 10)  # fuera la puntita de la esfera verde
        m = ndi.binary_fill_holes(keep_largest(sub(fg, x0, y0, x1, y1) & notgreen, open_r=5))
    else:  # esfera = círculo exacto; tapita = lo que no es papel
        m = keep_largest(sub(shape[name], x0, y0, x1, y1))
    save(sub(r, x0, y0, x1, y1), m, name)

# 4) Regalos pastel: la pila completa + el regalo rojo de arriba (tapa y caja por separado)
r = load("regalos-pastel.jpg")
bg, d = bg_mask(r, 22)
fg = ~bg
save(r, keep_largest(fg, open_r=1), "regalos-pastel.png")
x0, y0, x1, y1 = 262, 200, 492, 434
rr = sub(r, x0, y0, x1, y1)
notgreen = ~((rr[..., 1] > rr[..., 0] - 8) & (rr[..., 0] < 200) & (rr[..., 2] < rr[..., 1] + 30))
m = keep_largest(sub(fg, x0, y0, x1, y1) & notgreen, open_r=2)
m = ndi.binary_closing(m, iterations=2) & sub(fg, x0, y0, x1, y1)
m[-6:] = False
save(rr, m, "regalo-rojo.png", crop=False)

# 5) Campana dorada con lazo rojo: se separa de las rayas por color (rojo y dorado)
r = load("campana-lazo.jpg")
x0, y0, x1, y1 = 140, 55, 600, 850
rr = sub(r, x0, y0, x1, y1)
R, G, B = rr[..., 0], rr[..., 1], rr[..., 2]
red = (R > G + 45) & (R > B + 35)
gold = (R > B + 55) & (G > B + 20) & (R < 235) & (R - G < 90)
dark = (R + G + B < 160)  # ranuras de la campana
m = red | gold
m = ndi.binary_closing(m, iterations=3)
m = m | (ndi.binary_fill_holes(m) & dark)
m = ndi.binary_fill_holes(m)
m = keep_largest(m, open_r=2)
save(rr, m, "campana-lazo.png", feather=1.0)

# 6) Taza de chocolate, lazo de cuadros y carrito
r = load("taza.jpg")
bg, _ = bg_mask(r, 26)
save(r, keep_largest(~bg, open_r=1), "taza.png")

r = load("lazo-cuadros.jpg")
bg, _ = bg_mask(r, 22)
save(r, keep_largest(~bg, open_r=1), "lazo-cuadros.png")

r = load("carrito.jpg")
bg, d = bg_mask(r, 22)
fg = ~bg
# la sombra del suelo (gris rosado, desaturada) se quita; la animación pinta su propia sombra
lum = r.mean(-1)
sat = r.max(-1) - r.min(-1)
h = r.shape[0]
yy = np.arange(h)[:, None] * np.ones((1, r.shape[1]))
col = r[:, 370]
body_bottom = max(i for i in range(h) if (col[i].max() - col[i].min()) > 40)
shadow = ((yy > 520) & (lum > 120) & (sat < 45)) | ((yy > body_bottom) & (lum > 175))
fg = fg & ~shadow
save(r, keep_largest(fg, open_r=2), "carrito.png")

# 7) Papel crema de fondo (textura de acuarela, generada; mismo tono que las ilustraciones)
rng = np.random.default_rng(7)
W, H = 1080, 1920
base = np.array([246, 238, 222], np.float32)


def noise(scale):
    n = rng.standard_normal((H // scale + 2, W // scale + 2)).astype(np.float32)
    n = np.asarray(Image.fromarray(n).resize((W, H), Image.BICUBIC))
    return n


tex = 3.2 * noise(180) + 2.0 * noise(40) + 1.6 * noise(8) + 2.2 * rng.standard_normal((H, W))
fib = np.asarray(Image.fromarray(((rng.random((H, W)) > 0.9993) * 255).astype(np.uint8))
                 .filter(ImageFilter.GaussianBlur(0.6)).resize((W, H))).astype(np.float32) / 255
yv, xv = np.mgrid[0:H, 0:W]
vig = ((xv - W / 2) / (W * 0.75)) ** 2 + ((yv - H / 2) / (H * 0.75)) ** 2
paper = base[None, None] + tex[..., None] * np.array([1, 1, 1.1]) - fib[..., None] * 18
paper -= (vig[..., None] * np.array([26, 30, 38]))
Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8)).save("assets/paper.jpg", quality=92)
print("paper.jpg")

# 8) El regalo cerrado de la escena 1, separado en tapa y caja para poder abrirlo
from PIL import ImageDraw
g = Image.open(C + "regalo-rojo.png").convert("RGBA")
g = g.crop((10, 0, g.width, 214))  # fuera restos del regalo vecino
w, h = g.size
line = [(0, 121), (50, 124), (90, 130), (140, 136), (175, 131), (w, 124)]
lid_m = Image.new("L", (w, h), 0)
ImageDraw.Draw(lid_m).polygon([(0, 0), (w, 0)] + line[::-1], fill=255)
lid_m = lid_m.filter(ImageFilter.GaussianBlur(0.6))
a = np.asarray(g.split()[3]).astype(np.float32)
lm = np.asarray(lid_m).astype(np.float32) / 255
arr = np.asarray(g).copy()
lid = arr.copy(); lid[..., 3] = (a * lm).astype(np.uint8)
body = arr.copy(); body[..., 3] = (a * (1 - lm)).astype(np.uint8)
Image.fromarray(lid, "RGBA").save(C + "regalo-tapa.png")
Image.fromarray(body, "RGBA").save(C + "regalo-caja.png")
print("regalo tapa/caja", w, h)
