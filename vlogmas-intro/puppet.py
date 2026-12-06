"""Convierte a la muñequita en marioneta de papel: cuerpo + dos brazos articulados
en el hombro, con manos dibujadas, para que pueda sacar las manos de los bolsillos.

Salidas: assets/doll_body.png, assets/arm_l.png, assets/arm_r.png, assets/puppet.json
"""
import json

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

A = "assets"
OUTLINE = (24, 10, 6, 255)
SKIN = (246, 148, 90, 255)
SKIN_SH = (214, 112, 62, 255)


def skin_mask(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 190) & (g > 95) & (g < 200) & (b > 40) & (b < 140) & (r - b > 90)


def arm_component(sk, seed, y0, y1, xr):
    m = sk.copy()
    m[:y0] = False
    m[y1:] = False
    m[:, : xr[0]] = False
    m[:, xr[1]:] = False
    lab, _ = ndimage.label(m)
    comp = lab == lab[seed[1], seed[0]]
    comp = ndimage.binary_fill_holes(ndimage.binary_closing(comp, iterations=3))
    return comp


def draw_hand(side):
    """Mano de caricatura, mismo trazo negro y tono de piel; muñeca arriba (0,0 = centro muñeca)."""
    w, h = 110, 130
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = w // 2
    # palma
    d.rounded_rectangle((cx - 30, 8, cx + 30, 82), radius=26, fill=SKIN, outline=OUTLINE, width=5)
    # dedos
    for k, (dx, ln) in enumerate([(-21, 30), (-7, 38), (7, 36), (20, 28)]):
        d.rounded_rectangle((cx + dx - 8, 62, cx + dx + 8, 62 + ln), radius=8, fill=SKIN,
                            outline=OUTLINE, width=4)
    d.rounded_rectangle((cx - 28, 50, cx + 28, 74), radius=10, fill=SKIN)  # tapa uniones
    # pulgar hacia el cuerpo
    sx = cx + 26 if side == "l" else cx - 26
    d.ellipse((sx - 12, 34, sx + 12, 70), fill=SKIN, outline=OUTLINE, width=4)
    d.rectangle((min(sx, cx) - 2 if side == "r" else cx, 38, max(sx, cx) + 2 if side == "l" else cx, 66),
                fill=SKIN)
    for k, dx in enumerate([-7, 7]):
        d.line([(cx + dx, 70), (cx + dx, 84)], fill=SKIN_SH, width=3)
    return im


def main():
    doll = Image.open(f"{A}/doll.png").convert("RGBA")
    a = np.asarray(doll).astype(np.int32)
    H, W = a.shape[:2]
    sk = skin_mask(a)
    left = arm_component(sk, (230, 600), 455, 875, (150, 285))
    right = arm_component(sk, (650, 600), 450, 885, (560, 720))

    body = np.asarray(doll).copy()
    meta = {}
    for name, m, shoulder, pocket_side in (("l", left, (222, 470), -1), ("r", right, (640, 462), 1)):
        ys, xs = np.nonzero(m)
        # contorno del brazo incluido en la pieza
        piece_m = ndimage.binary_dilation(m, iterations=6)
        piece = np.asarray(doll).copy()
        piece[..., 3] = np.where(piece_m, piece[..., 3], 0)
        # el borde del corte en la muñeca (dentro del bolsillo) con trazo negro
        pim = Image.fromarray(piece)
        bb = pim.getbbox()
        pim = pim.crop(bb)
        # mano al final del brazo (la punta inferior del brazo)
        bottom = ys.max()
        tip_x = int(xs[ys > bottom - 12].mean()) - bb[0]
        tip_y = bottom - bb[1]
        hand = draw_hand(name)
        canvas = Image.new("RGBA", (pim.width + 120, pim.height + 140), (0, 0, 0, 0))
        hx = tip_x + 60 - hand.width // 2
        hy = tip_y - 22
        canvas.alpha_composite(hand, (hx, hy))
        canvas.alpha_composite(pim, (60, 0))
        canvas.save(f"{A}/arm_{name}.png")
        meta[name] = {"pivot": [shoulder[0] - bb[0] + 60, shoulder[1] - bb[1]],
                      "pos": [shoulder[0], shoulder[1]]}

        # quitar el brazo del cuerpo: arriba de la cintura -> transparente;
        # sobre el pantalon -> rellenar con tejido de pantalon cercano
        rm = ndimage.binary_dilation(m, iterations=7)
        waist, hip_y = 738, 880
        w_x, h_x = (262, 177) if name == "l" else (572, 664)
        for y in range(H):
            row = np.nonzero(rm[y])[0]
            if len(row) == 0:
                continue
            if y < waist:
                body[y, row, 3] = 0
                continue
            s_ = min(1.0, (y - waist) / (hip_y - waist))
            edge_x = h_x + (w_x - h_x) * (1 - s_) ** 2  # curva de la cadera
            shift = 95 if name == "l" else -95
            src = np.clip(row + shift, 0, W - 1)
            body[y, row] = body[y, src]
            outside = row < edge_x if name == "l" else row > edge_x
            body[y, row[outside], 3] = 0
            line = np.abs(row - edge_x) < 5
            body[y, row[line & ~outside]] = OUTLINE
        # linea superior de la pretina donde estaba el brazo
        xs_w = np.nonzero(rm[waist])[0]
        for x in xs_w:
            if (name == "l" and x >= w_x) or (name == "r" and x <= w_x):
                body[waist:waist + 4, x] = OUTLINE
        meta[name]["waist"] = waist

    bimg = Image.fromarray(body)
    # suavizar alpha
    alpha = bimg.split()[3].filter(ImageFilter.GaussianBlur(0.8))
    bimg.putalpha(alpha)
    bimg.save(f"{A}/doll_body.png")
    meta["size"] = [W, H]
    json.dump(meta, open(f"{A}/puppet.json", "w"), indent=1)
    print(meta)


if __name__ == "__main__":
    main()
