"""Separa a Britzy en piezas para animarla sin redibujarla:
cuerpo (con los antebrazos quitados y el hueco rellenado), antebrazo izq./der. y pierna izq./der.

Uso:  python3 src/rig.py   (después de prep.py) → assets/cut/rig-*.png + assets/cut/rig.json
Coordenadas en píxeles de assets/cut/britzy.png (808×1774).
"""
import json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

C = "assets/cut/"
im = np.asarray(Image.open(C + "britzy.png").convert("RGBA")).copy()
H, W = im.shape[:2]


def poly_mask(pts):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.asarray(m) > 127


# antebrazos: del codo a la mano en el bolsillo (la parte de arriba es redonda = articulación)
ELBOW_L, ELBOW_R = (222, 640), (650, 640)
FORE_L = [(181, 640), (186, 720), (205, 795), (228, 836), (292, 782), (281, 755), (268, 700), (264, 640)]
FORE_R = [(606, 640), (591, 720), (576, 790), (600, 815), (623, 855), (664, 770), (693, 700), (705, 640)]


def forearm(pts, elbow):
    m = poly_mask(pts)
    cap = Image.new("L", (W, H), 0)
    ImageDraw.Draw(cap).ellipse([elbow[0] - 43, elbow[1] - 40, elbow[0] + 43, elbow[1] + 40], fill=255)
    m = (m | (np.asarray(cap) > 127)) & (im[..., 3] > 0)
    return m


mL, mR = forearm(FORE_L, ELBOW_L), forearm(FORE_R, ELBOW_R)

layers = {}
for name, m in (("rig-antebrazo-izq", mL), ("rig-antebrazo-der", mR)):
    a = im.copy()
    a[..., 3] = np.where(m, im[..., 3], 0)
    layers[name] = a

# cuerpo: se quitan los antebrazos por debajo del codo y se rehace la cintura/cadera que tapaban
yy, xx = np.mgrid[0:H, 0:W]
remove = (poly_mask(FORE_L) | poly_mask(FORE_R)) & (yy > 655)
remove = np.asarray(Image.fromarray(remove.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5))) > 127
remove &= (yy > 655)
body = im.copy()
# silueta de la cintura y la cadera bajo los brazos (trazada a mano sobre la ilustración)
SIL_L = [(318, 655), (318, 690), (300, 722), (262, 760), (236, 790), (212, 820), (194, 848), (182, 875), (176, 905)]
SIL_R = [(565, 655), (565, 695), (580, 716), (606, 750), (628, 790), (645, 830), (657, 862), (667, 905)]
inside = poly_mask(SIL_L + [(176, 1000), (680, 1000)] + SIL_R[::-1])
band = (yy > 655) & (yy < 900)
R_, G_, B_ = [im[..., k].astype(int) for k in range(3)]
skin = (R_ > 170) & (R_ - B_ > 60) & ((xx < 300) | (xx > 575)) & band
remove |= band & ~inside & (im[..., 3] > 0)   # todo lo que sobra fuera de la nueva silueta
remove |= skin & inside                       # restos de la mano en el bolsillo
remove |= band & inside & ((xx < 300) | (xx > 575)) & (yy < 880)  # bolsillos viejos
# relleno: textura real del pantalón/camiseta copiada hacia el centro (misma fila = mismo resorte)
src = body.copy()
filled = body.copy()
skin_src = (R_ > 170) & (R_ - B_ > 60)
for side, shift in (("L", 120), ("R", -120)):
    m = remove & inside & ((xx < 440) if side == "L" else (xx >= 440))
    ys, xs = np.where(m)
    sx = np.clip(xs + shift, 0, W - 1); sy = ys.copy()
    for _ in range(4):  # si cae en la piel de la cintura, baja un poco (resorte del pantalón)
        bad = skin_src[sy, sx]; sy[bad] = np.minimum(sy[bad] + 22, H - 1)
    filled[ys, xs, :3] = src[sy, sx, :3]
# mezcla suave en los bordes del parche para que no se note la costura
soft = np.asarray(Image.fromarray(((remove & inside) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32) / 255
soft = np.where(remove & inside, 1.0, soft)[..., None]
body[..., :3] = (filled[..., :3] * soft + body[..., :3] * (1 - soft)).astype(np.uint8)
body[..., 3] = np.where(remove, np.where(inside, 255, 0), body[..., 3])
# contorno oscuro nuevo (como el trazo de la ilustración)
ol = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(ol)
d.line(SIL_L[1:], fill=255, width=5, joint="curve"); d.line(SIL_R[1:], fill=255, width=5, joint="curve")
ol = (np.asarray(ol) > 127) & remove
body[ol] = (26, 20, 20, 255)
print('contorno px', ol.sum())


# piernas: de la cadera hacia abajo, separadas por la línea del centro
HIP = 960
SEAM = 432
legL = (yy >= HIP - 2) & (xx < SEAM + 5)
legR = (yy >= HIP - 2) & (xx >= SEAM - 5)
for name, m in (("rig-pierna-izq", legL), ("rig-pierna-der", legR)):
    a = im.copy(); a[..., 3] = np.where(m, im[..., 3], 0); layers[name] = a
body[..., 3] = np.where(yy >= HIP + 2, 0, body[..., 3])
# relleno de pantalón detrás de las piernas (tapa la rendija cuando una pierna se adelanta; sin pies)
lum = im[..., :3].astype(int).mean(-1)
shoe = ndi_shoe = (yy > 1640) & (lum > 120)
shoe = np.asarray(Image.fromarray((shoe * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(31))) > 127
under = im.copy(); under[..., 3] = np.where((yy >= HIP) & ~shoe & (yy < 1745), im[..., 3], 0)
layers["rig-piernas-fondo"] = under

# ── brazo que saluda (brazo de la derecha de la pantalla): brazo superior + manga encima ──
SHOULDER_R = (650, 490)
HEM = [(604, 503), (688, 461)]
UP_R = HEM + [(697, 470), (704, 560), (708, 660), (690, 690), (650, 700), (620, 680), (612, 640), (600, 580), (603, 520)]
upm = poly_mask(UP_R) & (im[..., 3] > 0)
up = np.zeros_like(im)
# tapita de hombro (piel) bajo la manga para que el brazo gire sin dejar un corte recto
capm = Image.new("L", (W, H), 0)
ImageDraw.Draw(capm).ellipse([SHOULDER_R[0] - 41, SHOULDER_R[1] - 41, SHOULDER_R[0] + 41, SHOULDER_R[1] + 41], fill=255)
capm = np.asarray(capm) > 127
up[capm] = (238, 136, 82, 255)
up[upm] = im[upm]
layers["rig-brazo-der"] = up
# la manga (solo la tela negra) se dibuja encima del brazo
sl = poly_mask([(575, 395), (712, 385), (712, 470), (688, 461), (604, 503), (580, 512)])
lumi = im[..., :3].astype(int).mean(-1)
manga = im.copy(); manga[..., 3] = np.where(sl & (lumi < 120) & (im[..., 3] > 0), im[..., 3], 0)
layers["rig-manga-der"] = manga
# el cuerpo queda sin ese brazo (detrás hay fondo; el contorno del busto se conserva)
gone = upm & (xx > 604)
body[..., 3] = np.where(gone, 0, body[..., 3])

# ── labios (para fruncirlos en el beso) ──
LIPS = [(413, 233), (424, 225), (439, 221), (450, 225), (463, 227), (473, 237), (480, 251), (469, 259), (450, 265), (431, 260), (419, 249)]
lm = np.asarray(Image.fromarray((poly_mask(LIPS) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
lips = im.copy(); lips[..., 3] = (lm * (im[..., 3] / 255)).astype(np.uint8)
layers["rig-labios"] = lips

layers["rig-cuerpo"] = body

meta = {"size": [W, H], "elbowL": ELBOW_L, "elbowR": ELBOW_R, "hip": HIP,
        "hipL": [330, HIP], "hipR": [545, HIP], "shoulderR": SHOULDER_R}
for name, a in layers.items():
    Image.fromarray(a, "RGBA").save(C + name + ".png")
json.dump(meta, open(C + "rig.json", "w"))
print("rig ok", list(layers))

# ── poses nuevas de la hoja de Britzy: caminando y saludando mirando a la cámara ──
from scipy import ndimage as ndi
sheet = np.asarray(Image.open("assets/original/britzy-poses.png").convert("RGBA"))
labs, _ = ndi.label(ndi.binary_dilation(sheet[..., 3] > 20, iterations=2))


def pose(name, comps_at, box):
    keep = np.isin(labs, [labs[y, x] for x, y in comps_at])
    x0, y0, x1, y1 = box
    p = sheet.copy(); p[..., 3] = np.where(keep, p[..., 3], 0)
    Image.fromarray(p[y0:y1, x0:x1], "RGBA").save(C + name)
    print(name, x1 - x0, y1 - y0)


def seed(box):  # un píxel opaco de la figura dentro de la caja
    x0, y0, x1, y1 = box
    ys, xs = np.where(sheet[y0:y1, x0:x1, 3] > 200)
    i = len(ys) // 2
    return xs[i] + x0, ys[i] + y0


pose("pose-caminando.png", [seed((224, 532, 614, 1256))], (220, 528, 618, 1259))
# saludo: la figura + las rayitas de movimiento junto a la mano
pose("pose-saludo.png", [seed((863, 300, 1112, 780)), seed((1089, 69, 1118, 107)), seed((1110, 69, 1131, 105))], (858, 3, 1136, 784))

# saludo: antebrazo + mano separados para que la mano se mueva de lado a lado (pivote en el codo ≈ 210,258)
sp = np.asarray(Image.open(C + "pose-saludo.png")).copy()
h2, w2 = sp.shape[:2]
fm = Image.new("L", (w2, h2), 0)
ImageDraw.Draw(fm).polygon([(176, 82), (226, 82), (255, 104), (254, 126), (241, 180), (237, 268), (220, 276),
                            (196, 273), (189, 250), (189, 166), (176, 152)], fill=255)
fm = np.asarray(fm) > 127
hand = sp.copy(); hand[..., 3] = np.where(fm, sp[..., 3], 0)
base = sp.copy(); base[..., 3] = np.where(fm, 0, sp[..., 3])
Image.fromarray(hand, "RGBA").save(C + "pose-saludo-mano.png")
Image.fromarray(base, "RGBA").save(C + "pose-saludo-base.png")
print("saludo: base + mano")
