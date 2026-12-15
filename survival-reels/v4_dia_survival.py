"""VIDEO 4 — Un día en Survival.
Estilo: recorrido luminoso con ritmo tropical-house (118 bpm, cortes al pulso).
Orden: instalaciones → llegada de clientes → comida → bebidas → piscina →
cuando cae el sol → ambiente. Un arco de sol arriba avanza del día al atardecer.
No se simula noche: el cierre usa tomas reales del atardecer y el letrero de neón."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
import music as M
from reel import *  # noqa

OUT = os.path.join(os.path.dirname(__file__), "entregas")
os.makedirs(OUT, exist_ok=True)
NAME = "04_Un_Dia_en_Survival"
PREVIEW = "--preview" in sys.argv

BPM = 118
B = 60 / BPM  # un pulso ≈ 0.508 s
GRADE = "eq=contrast=1.05:saturation=1.07:gamma=1.0,colorbalance=rm=0.01:bm=0.01,unsharp=5:5:0.35"

tl = Timeline(GRADE)
# --- instalaciones (mañana)
tl.add(VideoShot("IMG_4166", 0.2, 4 * B, zoom=(1.0, 1.08), center=(0.5, 0.5)))                     # 0 gancho: cielo y piscina
tl.add(PhotoShot("IMG_4140", 2 * B, zoom=(1.0, 1.08), center=(0.5, 0.55)), "whip", 0.18)            # 1 exterior
tl.add(VideoShot("IMG_4168", 1.2, 2 * B, zoom=(1.05, 1.1), center=(0.5, 0.45)), "cut")              # 2 pared verde con logo
tl.add(PhotoShot("IMG_4174", 2 * B, zoom=(1.0, 1.1), center=(0.5, 0.5)), "cut")                      # 3 terraza
tl.add(VideoShot("IMG_4167", 0.2, 2 * B, zoom=(1.0, 1.05), center=(0.5, 0.5)), "cut")               # 4 palmas
# --- llegan los clientes (mediodía)
tl.add(VideoShot("IMG_6795", 2.0, 4 * B, zoom=(1.0, 1.08), center=(0.5, 0.45)), "whip", 0.18)       # 5
tl.add(VideoShot("IMG_4299", 0.3, 3 * B, zoom=(1.0, 1.06), center=(0.45, 0.5)), "cut")              # 6
# --- comida
tl.add(VideoShot("IMG_6809", 0.5, 3 * B, zoom=(1.1, 1.2), center=(0.5, 0.55)), "cut")               # 7
tl.add(VideoShot("IMG_6825", 0.3, 3 * B, zoom=(1.0, 1.05), center=(0.5, 0.5)), "cut")               # 8
tl.add(VideoShot("IMG_6781", 0.7, 2 * B, zoom=(1.1, 1.18), center=(0.5, 0.55)), "cut")              # 9
# --- bebidas (tarde)
tl.add(VideoShot("IMG_4185", 0.4, 4 * B, zoom=(1.05, 1.12), center=(0.5, 0.5), audio=True, gain=1.4), "whip", 0.18)  # 10
tl.add(VideoShot("IMG_4186", 1.6, 3 * B, zoom=(1.1, 1.15), center=(0.5, 0.45)), "cut")              # 11
tl.add(VideoShot("IMG_6843", 2.0, 2 * B, zoom=(1.0, 1.05), center=(0.5, 0.5), audio=True, gain=1.2), "cut")  # 12
tl.add(VideoShot("IMG_6853", 3.0, 3 * B, zoom=(1.0, 1.06), center=(0.5, 0.5)), "cut")               # 13
# --- piscina
tl.add(VideoShot("IMG_4194", 0.0, 3 * B, zoom=(1.0, 1.05), center=(0.5, 0.5)), "whip", 0.18)        # 14
tl.add(PhotoShot("DSC05924", 3 * B, zoom=(1.0, 1.1), center=(0.5, 0.5)), "cut")                      # 15
tl.add(PhotoShot("HM1A0021", 2 * B, zoom=(1.05, 1.12), center=(0.5, 0.5)), "cut")                    # 16
# --- cuando cae el sol
tl.add(PhotoShot("IMG_4307", 4 * B, zoom=(1.0, 1.1), center=(0.5, 0.45)), "fade", 0.5)             # 17
tl.add(PhotoShot("IMG_4309", 3 * B, zoom=(1.05, 1.12), center=(0.5, 0.4)), "fade", 0.3)            # 18
# --- ambiente
tl.add(PhotoShot("HM1A0034", 3 * B, zoom=(1.0, 1.08), center=(0.5, 0.5)), "fade", 0.3)             # 19
tl.add(VideoShot("IMG_6775", 0.3, 3 * B, zoom=(1.0, 1.05), center=(0.5, 0.45)), "cut")              # 20
tl.add(PhotoShot("HM1A1932", 8 * B, zoom=(1.0, 1.12), center=(0.5, 0.4)), "zoom", 0.3)              # 21 cierre

lay, TOTAL = tl.layout()
ST = [s for s, *_ in lay]
DUSK = ST[17]
END = ST[21]

CHAPTERS = [(ST[1], "Las instalaciones"), (ST[5], "Llegan los amigos"), (ST[7], "La comida"),
            (ST[10], "La barra"), (ST[14], "La piscina"), (DUSK, "Cuando cae el sol"), (ST[19], "El ambiente")]
DAYPART = [(0, "MAÑANA"), (ST[5], "MEDIODÍA"), (ST[10], "TARDE"), (DUSK, "ATARDECER")]

from PIL import Image as _I, ImageDraw as _D
logo_w = np.asarray(_I.open(os.path.join(os.path.dirname(__file__), "assets", "logo_white.png")))


def sun_arc(p):
    """Arco del día: el sol recorre de izquierda a derecha; el color pasa de turquesa a ámbar."""
    w, h = 560, 150
    im = _I.new("RGBA", (w, h), (0, 0, 0, 0))
    d = _D.Draw(im)
    d.arc((20, 20, w - 20, 2 * h - 40), 180, 360, fill=(255, 255, 255, 150), width=3)
    ang = np.pi * (1 - p)
    cx, cy = w / 2 + (w / 2 - 20) * np.cos(ang), (h - 20) - (h - 40) * np.sin(ang) + 0
    c0, c1 = np.array(TURQ), np.array((246, 170, 70))
    col = tuple(int(v) for v in c0 * (1 - p) + c1 * p)
    for r, a in ((26, 60), (18, 120), (12, 255)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col + (a,))
    return np.asarray(im)


def fx(frame, t):
    # en el atardecer, solo un velo cálido muy suave sobre el cielo (no se toca el plato: va arriba)
    if t >= DUSK - 0.5 and t < END:
        k = clamp((t - DUSK + 0.5) / 1.0) * 0.18
        g = gradient(k, 0.0, 0.45)
        frame = apply_gradient(frame, g, (240, 150, 60))

    # gancho
    if t < ST[1] + 0.1:
        frame = apply_gradient(frame, gradient(0.0, 0.75, 0.38))
        u = t / 0.4
        blend(frame, text_img("Así se vive", "montserrat-400-italic", 64, ARENA, shadow=8), W / 2, H * 0.66,
              alpha=clamp(u * 2), scale=lerp(1.1, 1, ease_out(clamp(u))))
        blend(frame, text_img("un día en", "montserrat-400-italic", 64, ARENA, shadow=8), W / 2, H * 0.705,
              alpha=clamp((t - 0.25) / 0.3))
        blend(frame, text_img("SURVIVAL BISTRO", "cinzel-700", 100, BLANCO, shadow=10, max_w=1040), W / 2, H * 0.77,
              alpha=clamp((t - 0.5) / 0.3), scale=lerp(1.25, 1.0, back_out(clamp((t - 0.5) / 0.4), 1.2)))

    # arco del sol + momento del día (desde el primer corte hasta el cierre)
    if ST[1] <= t < END + 0.4:
        p = clamp((t - ST[1]) / (END - ST[1]))
        a = clamp((t - ST[1]) / 0.3) * clamp((END + 0.4 - t) / 0.4)
        frame = apply_gradient(frame, gradient(0.5 * a, 0.0, 0.24))
        blend(frame, sun_arc(p), W / 2, 230, alpha=a * 0.95)
        dp = [n for t0, n in DAYPART if t >= t0][-1]
        blend(frame, text_img(dp, "montserrat-700", 30, BLANCO, tracking=10, shadow=6), W / 2, 330, alpha=a)

    # capítulo (abajo, se escribe al entrar)
    for k, (t0, name) in enumerate(CHAPTERS):
        t1 = CHAPTERS[k + 1][0] if k + 1 < len(CHAPTERS) else END
        if t0 <= t < t1:
            u = (t - t0) / 0.35
            a = clamp(u) * clamp((t1 - t) / 0.25)
            frame = apply_gradient(frame, gradient(0.0, 0.5 * a, 0.62))
            blend(frame, text_img(name, "cinzel-600", 64, BLANCO, shadow=8), W / 2, H * 0.80, alpha=a,
                  scale=lerp(1.08, 1.0, ease_out(clamp(u))))
            lw = int(220 * ease_out(clamp(u)))
            y = int(H * 0.835)
            if lw > 0 and a > 0.05:
                seg = frame[y:y + 3, W // 2 - lw // 2: W // 2 + lw // 2].astype(np.float32)
                frame[y:y + 3, W // 2 - lw // 2: W // 2 + lw // 2] = (seg * (1 - a) + np.array(TURQ) * a).astype(np.uint8)

    # cierre sobre la toma más atractiva
    if t >= END:
        u = t - END
        frame = apply_gradient(frame, gradient(0.0, 0.92 * clamp(u / 0.6), 0.45))
        blend(frame, text_img("Te esperamos", "montserrat-500-italic", 64, BLANCO, shadow=10), W / 2, H * 0.68,
              alpha=clamp((u - 0.5) / 0.4))
        blend(frame, logo_w, W / 2, H * 0.765, alpha=clamp((u - 0.9) / 0.5), scale=0.30)
        blend(frame, text_img("BASE RAMEY · AGUADILLA", "montserrat-600", 30, BLANCO, tracking=6, shadow=5), W / 2,
              H * 0.85, alpha=clamp((u - 1.4) / 0.4))
        if u > TOTAL - END - 0.5:
            frame = flash(frame, (u - (TOTAL - END - 0.5)) / 0.5 * 0.9, (0, 0, 0))
    return frame


tl.fx.append(fx)

# ----------------------------------------------------------------- audio ---
mix = Mix(TOTAL)
mix.place(M.style_dia(TOTAL + 1, BPM, night_from=DUSK), 0, 0.6, "music", 0.5, 2.0)
mix.shot_audio(tl, "orig", 0.9)
mix.place(sfx("whoosh-short"), ST[1] - 0.12, 0.45, "fx")
for i in (5, 10, 14):
    mix.place(sfx("whoosh"), ST[i] - 0.15, 0.4, "fx")
mix.place(sfx("chime"), DUSK, 0.35, "fx")
mix.place(sfx("sparkle"), END + 0.9, 0.3, "fx")

if __name__ == "__main__":
    wav = os.path.join(OUT, NAME + ".wav")
    mix.render(wav, TOTAL, gains={"music": 1.0, "orig": 0.9, "fx": 1.0}, duck=("music", "orig", 0.35))
    print("duración", round(TOTAL, 2))
    tmp = os.path.join(OUT, NAME + ("_preview" if PREVIEW else "") + ".mp4")
    tl.render(tmp, wav, preview=PREVIEW)
    os.remove(wav)
    print("listo", tmp)
