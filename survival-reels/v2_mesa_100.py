"""VIDEO 2 — La mesa de los $100.
Estilo: luminoso y juguetón. Contador de presupuesto arriba (estilo recibo en
arena y azul de marca), tarjeta de precio por plato, caja registradora en cada
pedido y collage final con la cuenta completa.

Precios: menú actual de Survival Bistro Bar (fotos del menú en el Drive).
IVU: 11.5 % estimado (PR). Propina no incluida."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
import music as M
from reel import *  # noqa

OUT = os.path.join(os.path.dirname(__file__), "entregas")
os.makedirs(OUT, exist_ok=True)
NAME = "02_La_Mesa_de_los_100"
PREVIEW = "--preview" in sys.argv

# luminoso, natural: un toque de brillo y calidez, sin tocar el color de la comida
GRADE = "eq=contrast=1.04:saturation=1.05:brightness=0.015,colorbalance=rh=0.015:bh=-0.01,unsharp=5:5:0.35"

BUDGET = 100.00
ITEMS = [  # (nombre en pantalla, detalle, precio)
    ("Bolitas de Queso", "con salsa de guayaba y cilantro", 13.00),
    ("Grilled Steak Quesadilla", "con chips de maíz", 25.00),
    ("Bistro Burger", "con papas", 14.00),
    ("2 Mojitos", "$12 c/u", 24.00),
    ("Molten Volcano", "postre", 9.00),
]
SUB = sum(p for *_, p in ITEMS)
IVU = round(SUB * 0.115 + 1e-9, 2)
TOTAL_BILL = round(SUB + IVU, 2)
LEFT = round(BUDGET - TOTAL_BILL, 2)
assert abs(SUB - 85.00) < 1e-6 and abs(IVU - 9.78) < 1e-6 and abs(TOTAL_BILL - 94.78) < 1e-6, (SUB, IVU, TOTAL_BILL)

tl = Timeline(GRADE)
# gancho
tl.add(PhotoShot("DSC05958", 2.4, zoom=(1.0, 1.12), center=(0.5, 0.55)))                       # 0
# 1. bolitas de queso
tl.add(VideoShot("IMG_4294", 0.4, 1.5, zoom=(1.15, 1.25), center=(0.6, 0.62)), "whip", 0.2)     # 1
tl.add(PhotoShot("HM1A1792", 1.9, zoom=(1.0, 1.15), center=(0.45, 0.5)), "cut")                  # 2
# 2. quesadilla
tl.add(VideoShot("IMG_4326", 0.6, 1.6, zoom=(1.0, 1.1), center=(0.5, 0.7)), "whip", 0.2)         # 3
tl.add(PhotoShot("DSC05937", 1.9, zoom=(1.0, 1.12), center=(0.5, 0.55)), "cut")                  # 4
# 3. burger
tl.add(PhotoShot("HM1A0071", 1.1, zoom=(1.2, 1.35), center=(0.5, 0.6)), "whip", 0.2)             # 5
tl.add(PhotoShot("DSC06052", 2.2, zoom=(1.05, 1.18), center=(0.5, 0.6)), "cut")                  # 6
# 4. mojitos
tl.add(PhotoShot("DSC06788", 1.6, zoom=(1.0, 1.1), center=(0.5, 0.55)), "whip", 0.2)             # 7
tl.add(PhotoShot("DSC06790", 1.5, zoom=(1.15, 1.25), center=(0.5, 0.6)), "cut")                  # 8
# 5. postre
tl.add(PhotoShot("DSC08217", 1.6, zoom=(1.05, 1.18), center=(0.5, 0.6)), "whip", 0.2)            # 9
tl.add(PhotoShot("DSC08210", 1.5, zoom=(1.25, 1.4), center=(0.5, 0.5)), "cut")                   # 10
# IVU: clientes en la mesa
tl.add(PhotoShot("HM1A0034", 2.2, zoom=(1.0, 1.1), center=(0.5, 0.5)), "fade", 0.25)             # 11
# cuenta final
tl.add(ColorShot(ARENA, 6.6), "fade", 0.3)                                                        # 12

lay, TOTAL = tl.layout()
ST = [s for s, *_ in lay]
END = ST[12]
ITEM_AT = [ST[1], ST[3], ST[5], ST[7], ST[9]]   # momento de cada pedido
PRICE_AT = [ST[2], ST[4], ST[6], ST[8], ST[10]]  # momento de la caja registradora
IVU_AT = ST[11] + 0.4

# collage final: una foto de cada pedido
from PIL import Image as _I


def _still(shot):
    return next(iter(shot.frames(GRADE)))


TILE_W, TILE_H = W // 2, H // 3
tiles = []
for nm, c in [("HM1A1792", (0.45, 0.5)), ("DSC05937", (0.5, 0.55)), ("DSC06052", (0.5, 0.62)),
              ("DSC06788", (0.5, 0.6)), ("DSC08217", (0.5, 0.62)), ("HM1A0021", (0.5, 0.5))]:
    fr = _still(PhotoShot(nm, 1, zoom=(1.0, 1.0), center=c))
    y0 = int(clamp(c[1] * H - TILE_H, 0, H - TILE_H * 2))
    crop = fr[y0: y0 + TILE_H * 2]
    tiles.append(np.asarray(_I.fromarray(crop).resize((TILE_W, TILE_H), _I.LANCZOS)))
logo_c = np.asarray(_I.open(os.path.join(os.path.dirname(__file__), "assets", "logo_color.png")))


def money(v):
    return f"${v:,.2f}"


def remaining(t):
    """Presupuesto que queda en el instante t, con animación al restar."""
    v = BUDGET
    steps = [(PRICE_AT[i], p) for i, (*_, p) in enumerate(ITEMS)] + [(IVU_AT, IVU)]
    for t0, p in steps:
        u = clamp((t - t0) / 0.45)
        v -= p * ease_out(u)
    return v


def counter_card(v, flash_k=0.0):
    col = AZUL if v > 20 else (196, 72, 52)
    top = text_img("TE QUEDAN", "montserrat-700", 30, TURQ, tracking=6)
    num = text_img(money(max(v, 0)), "montserrat-800", 76, col)
    h = top.shape[0] + num.shape[0] + 34
    w = max(top.shape[1], num.shape[1]) + 90
    card = np.zeros((h, w, 4), np.uint8)
    card[..., :3] = ARENA
    card[..., 3] = 245
    # bordes redondeados
    from PIL import Image, ImageDraw
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=245)
    card[..., 3] = np.asarray(m)
    if flash_k > 0:
        card[..., :3] = (card[..., :3] * (1 - flash_k) + np.array(MADERA) * flash_k).astype(np.uint8)
    blend(card, top, w / 2, 14, anchor="top")
    blend(card, num, w / 2, 14 + top.shape[0] + 4, anchor="top")
    return card


def price_card(name, det, price):
    a = text_img(name, "cinzel-700", 62, AZUL, max_w=860)
    b = text_img(det, "montserrat-400-italic", 36, (70, 90, 110))
    p = text_img(money(price), "montserrat-800", 58, BLANCO, box=TURQ + (255,), pad=(26, 10), radius=14)
    w = max(a.shape[1], b.shape[1]) + 100
    h = a.shape[0] + b.shape[0] + p.shape[0] + 70
    from PIL import Image, ImageDraw
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=242)
    card = np.zeros((h, w, 4), np.uint8)
    card[..., :3] = BLANCO
    card[..., 3] = np.asarray(m)
    blend(card, a, w / 2, 24, anchor="top")
    blend(card, b, w / 2, 24 + a.shape[0] + 2, anchor="top")
    blend(card, p, w / 2, 24 + a.shape[0] + b.shape[0] + 18, anchor="top")
    return card


PCARDS = [price_card(*it) for it in ITEMS]


def fx(frame, t):
    # ---- gancho
    if t < ST[1]:
        frame = apply_gradient(frame, gradient(0.85, 0.0, 0.42, AZUL), AZUL)
        u = t / 0.35
        blend(frame, text_img("Tienes $100", "cinzel-700", 112, BLANCO, shadow=8), W / 2, 330,
              scale=lerp(1.4, 1.0, back_out(clamp(u))), alpha=clamp(u * 2))
        blend(frame, text_img("para comer en Survival…", "montserrat-600", 52, ARENA, shadow=6), W / 2, 440,
              alpha=clamp((t - 0.35) / 0.25))
        if t > 1.1:
            u2 = (t - 1.1) / 0.3
            blend(frame, text_img("¿qué pedirías?", "montserrat-800", 80, BLANCO, box=TURQ + (250,), pad=(34, 14),
                                  radius=16), W / 2, 545, scale=lerp(1.5, 1.0, back_out(clamp(u2))), alpha=clamp(u2 * 2))

    # ---- contador de presupuesto (desde el primer pedido hasta la cuenta)
    if ST[1] - 0.1 <= t < END:
        v = remaining(t)
        fk = 0.0
        for t0 in PRICE_AT + [IVU_AT]:
            if 0 <= t - t0 < 0.3:
                fk = 1 - (t - t0) / 0.3
        a = clamp((t - ST[1] + 0.1) / 0.25)
        blend(frame, counter_card(v, fk), W / 2, 270, alpha=a, scale=1.0 + 0.08 * fk)
        # número del pedido
        for k, t0 in enumerate(ITEM_AT):
            nxt = ITEM_AT[k + 1] if k + 1 < len(ITEM_AT) else ST[11]
            if t0 <= t < nxt:
                blend(frame, text_img(f"PEDIDO {k + 1}/5", "montserrat-700", 30, BLANCO, tracking=6, shadow=5),
                      W / 2, 395, alpha=clamp((t - t0) / 0.2))
                # tarjeta del plato al sonar la caja
                if t >= PRICE_AT[k] - 0.05:
                    u = (t - PRICE_AT[k] + 0.05) / 0.35
                    y = lerp(H + 200, H * 0.78, back_out(clamp(u), 1.3))
                    blend(frame, PCARDS[k], W / 2, y, alpha=clamp(u * 3))

    # ---- IVU
    if ST[11] <= t < END:
        frame = apply_gradient(frame, gradient(0.0, 0.6, 0.45, AZUL), AZUL)
        u = (t - IVU_AT + 0.1) / 0.3
        blend(frame, text_img("+ IVU estimado (11.5 %)", "montserrat-700", 56, BLANCO, shadow=6), W / 2, H * 0.74,
              alpha=clamp(u * 2))
        blend(frame, text_img(money(IVU), "montserrat-800", 92, ARENA, shadow=8), W / 2, H * 0.81,
              alpha=clamp(u * 2), scale=lerp(1.3, 1, ease_out(clamp(u))))

    # ---- cuenta final
    if t >= END:
        u = t - END
        frame[:] = ARENA
        for k, tile in enumerate(tiles):
            tx, ty = (k % 2) * TILE_W, (k // 2) * TILE_H
            a = clamp((u - 0.08 * k) / 0.3)
            if a > 0:
                blend(frame, np.dstack([tile, np.full(tile.shape[:2], 255, np.uint8)]), tx + TILE_W / 2,
                      ty + TILE_H / 2, alpha=a, scale=lerp(0.85, 0.985, ease_out(a)))
        # oscurecer para el recibo
        dk = clamp((u - 0.7) / 0.4)
        frame = (frame.astype(np.float32) * (1 - 0.45 * dk)).astype(np.uint8)
        if u > 0.7:
            rc = receipt(clamp((u - 0.7) / 2.0))
            blend(frame, rc, W / 2, H * 0.42, alpha=clamp((u - 0.7) / 0.25),
                  scale=lerp(0.9, 1.0, ease_out(clamp((u - 0.7) / 0.35))))
        if u > 3.3:
            a = clamp((u - 3.3) / 0.3)
            blend(frame, text_img("¿Y tú qué pedirías?", "montserrat-800", 64, BLANCO, box=AZUL + (245,),
                                  pad=(34, 16), radius=16), W / 2, H * 0.78, alpha=a,
                  scale=lerp(1.3, 1, back_out(a)))
            blend(frame, text_img("Arma tu mesa de $100 en los comentarios", "montserrat-600", 38, BLANCO,
                                  shadow=6), W / 2, H * 0.825, alpha=clamp((u - 3.7) / 0.3))
    return frame


def receipt(p):
    """Recibo con las líneas apareciendo una a una (p: 0..1)."""
    from PIL import Image, ImageDraw
    w, lh = 860, 58
    lines = [(n, money(pr)) for n, _, pr in ITEMS]
    lines += [None, ("Subtotal", money(SUB)), ("IVU estimado 11.5 %", money(IVU)), None,
              ("TOTAL", money(TOTAL_BILL))]
    h = 250 + lh * len(lines) + 150
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=250)
    card = np.zeros((h, w, 4), np.uint8)
    card[..., :3] = BLANCO
    card[..., 3] = np.asarray(m)
    blend(card, logo_c, w / 2, 20, anchor="top", scale=0.17)
    y = 215
    nshow = int(p * (len(lines) + 2))
    for k, ln in enumerate(lines):
        if k >= nshow:
            break
        if ln is None:
            card[y + lh // 2 - 2: y + lh // 2 + 1, 50: w - 50, :3] = GRIS
            card[y + lh // 2 - 2: y + lh // 2 + 1, 50: w - 50, 3] = 255
        else:
            big = ln[0] == "TOTAL"
            fn = "montserrat-800" if big else "montserrat-500"
            sz = 46 if big else 36
            col = AZUL if big else (40, 55, 70)
            blend(card, text_img(ln[0], fn, sz, col), 60, y + 8, anchor="topleft")
            pr = text_img(ln[1], fn, sz, col)
            blend(card, pr, w - 60 - pr.shape[1], y + 8, anchor="topleft")
        y += lh
    if nshow > len(lines):
        blend(card, text_img(f"¡Y te sobran {money(LEFT)}!", "montserrat-800", 46, BLANCO, box=TURQ + (255,),
                             pad=(28, 12), radius=14), w / 2, y + 40, anchor="top")
        blend(card, text_img("Precios del menú actual · propina no incluida", "montserrat-400-italic", 30,
                             (110, 120, 130)), w / 2, h - 34, anchor="bottom")
    return card


tl.fx.append(fx)

# ----------------------------------------------------------------- audio ---
mix = Mix(TOTAL)
mix.place(M.style_mesa(TOTAL + 1), 0, 0.5, "music", 0.3, 1.5)
mix.shot_audio(tl, "orig", 0.8)
mix.place(sfx("pop"), 0.05, 0.7, "fx")
mix.place(sfx("pop"), 1.1, 0.8, "fx")
for k in range(5):
    mix.place(sfx("whoosh-short"), ITEM_AT[k] - 0.15, 0.45, "fx")
    mix.place(M.stereo(M.cash()), PRICE_AT[k], 0.75, "fx")
mix.place(M.stereo(M.cash()), IVU_AT, 0.75, "fx")
mix.place(sfx("whoosh"), END - 0.2, 0.5, "fx")
for k in range(6):
    mix.place(sfx("click-soft"), END + 0.08 * k, 0.4, "fx")
NL = len(ITEMS) + 5
for k in range(NL + 2):
    mix.place(M.stereo(M.tick()), END + 0.7 + 2.0 * (k + 0.5) / (NL + 2), 0.5, "fx")
mix.place(sfx("chime"), END + 0.7 + 2.0, 0.7, "fx")
mix.place(sfx("pop"), END + 3.3, 0.7, "fx")

if __name__ == "__main__":
    print(f"subtotal {SUB:.2f} ivu {IVU:.2f} total {TOTAL_BILL:.2f} sobran {LEFT:.2f}")
    wav = os.path.join(OUT, NAME + ".wav")
    mix.render(wav, TOTAL, gains={"music": 1.0, "orig": 0.6, "fx": 1.0})
    print("duración", round(TOTAL, 2))
    tmp = os.path.join(OUT, NAME + ("_preview" if PREVIEW else "") + ".mp4")
    tl.render(tmp, wav, preview=PREVIEW)
    os.remove(wav)
    print("listo", tmp)
