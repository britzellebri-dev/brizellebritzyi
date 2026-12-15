"""VIDEO 5 — Mándaselo a quien te debe una salida.
Estilo: humor de chat. Burbujas de mensajes (la excusa de siempre), golpe de
"3 meses después", montaje rápido al pulso del dembow (96 bpm) con lo que se
están perdiendo, y cierre con llamada a etiquetar."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
import music as M
from reel import *  # noqa

OUT = os.path.join(os.path.dirname(__file__), "entregas")
os.makedirs(OUT, exist_ok=True)
NAME = "05_Mandaselo_a_Quien_Te_Debe_Una_Salida"
PREVIEW = "--preview" in sys.argv

BPM = 96
B = 60 / BPM  # 0.625 s
GRADE = "eq=contrast=1.07:saturation=1.08,unsharp=5:5:0.4"

tl = Timeline(GRADE)
tl.add(PhotoShot("DSC05906", 3 * B, zoom=(1.0, 1.12), center=(0.5, 0.45)))                          # 0 gancho: brindis
tl.add(VideoShot("IMG_6797", 0.6, 3 * B, zoom=(1.0, 1.06), center=(0.5, 0.45)), "cut")             # 1 esperando en la mesa
tl.add(VideoShot("IMG_6802", 4.2, 3 * B, zoom=(1.05, 1.1), center=(0.5, 0.45)), "cut")             # 2
tl.add(ColorShot(NEGRO, 2 * B), "cut")                                                              # 3 "3 meses después"
# montaje: lo que te estás perdiendo (un pulso por toma)
MONT = [
    (VideoShot("IMG_6825", 0.6, 2 * B, zoom=(1.05, 1.1), center=(0.5, 0.5)), "Sliders"),
    (VideoShot("IMG_9199", 1.2, 2 * B, zoom=(1.0, 1.1), center=(0.5, 0.6), audio=True, gain=1.3), "Tostones"),
    (VideoShot("IMG_4185", 1.0, 2 * B, zoom=(1.1, 1.15), center=(0.5, 0.5), audio=True, gain=1.2), "Cócteles"),
    (PhotoShot("DSC05937", 2 * B, zoom=(1.1, 1.2), center=(0.5, 0.55)), "Quesadilla"),
    (PhotoShot("HM1A1885", 2 * B, zoom=(1.1, 1.2), center=(0.5, 0.5)), "Pulpo"),
    (VideoShot("IMG_6853", 3.2, 2 * B, zoom=(1.0, 1.06), center=(0.5, 0.5)), "Brindis"),
    (VideoShot("IMG_4194", 0.0, 2 * B, zoom=(1.0, 1.05), center=(0.5, 0.5)), "Piscina"),
    (PhotoShot("DSC08217", 2 * B, zoom=(1.1, 1.22), center=(0.5, 0.6)), "Postre"),
]
for k, (s, _) in enumerate(MONT):
    tl.add(s, "zoom" if k == 0 else "cut", 0.15 if k == 0 else 0.0)                                # 4..11
tl.add(PhotoShot("HM1A0034", 4 * B, zoom=(1.0, 1.08), center=(0.5, 0.5)), "whip", 0.18)           # 12 amigos que sí salieron
tl.add(PhotoShot("DSC05916", 8 * B, zoom=(1.0, 1.1), center=(0.5, 0.45)), "cut")                  # 13 cierre

lay, TOTAL = tl.layout()
ST = [s for s, *_ in lay]
M0 = 4
END = ST[13]

from PIL import Image as _I, ImageDraw as _D
logo_w = np.asarray(_I.open(os.path.join(os.path.dirname(__file__), "assets", "logo_white.png")))


def bubble(text, mine=True):
    """Burbuja de chat: la tuya en turquesa a la derecha; la de la otra persona en blanco a la izquierda."""
    fill = BLANCO if mine else NEGRO
    bg = TURQ if mine else (245, 245, 245)
    t = text_img(text, "montserrat-600", 50, fill, max_w=720, align="left")
    w, h = t.shape[1] + 70, t.shape[0] + 46
    im = _I.new("RGBA", (w + 20, h + 6), (0, 0, 0, 0))
    d = _D.Draw(im)
    x0 = 0 if mine else 20
    d.rounded_rectangle((x0, 0, x0 + w, h), 40, fill=bg + (255,))
    # colita
    if mine:
        d.polygon([(w - 30, h - 30), (w + 18, h + 4), (w - 60, h - 4)], fill=bg + (255,))
    else:
        d.polygon([(50, h - 30), (2, h + 4), (80, h - 4)], fill=bg + (255,))
    arr = np.array(im)
    blend(arr, t, x0 + 35, 23, anchor="topleft")
    return arr


B1 = bubble("¿Y la salida que me debes?", True)
B2 = bubble("Esta semana sin falta, ¡te lo juro!", False)
B3 = bubble("…", True)


def pop_in(t, t0, d=0.22):
    u = clamp((t - t0) / d)
    return u, lerp(0.6, 1.0, back_out(u, 2.2))


def word(txt, size=120, box=None, fill=BLANCO):
    return text_img(txt, "montserrat-800", size, fill, shadow=10 if box is None else 0,
                    box=None if box is None else box + (250,), pad=(36, 12), radius=18)


def fx(frame, t):
    # ---- gancho
    if t < ST[1]:
        frame = apply_gradient(frame, gradient(0.0, 0.7, 0.4))
        u, s = pop_in(t, 0.0)
        blend(frame, word("Mándaselo", 112, TURQ), W / 2, H * 0.62, alpha=u, scale=s)
        u2, s2 = pop_in(t, 0.35)
        blend(frame, text_img("a esa persona que", "montserrat-700", 60, BLANCO, shadow=8), W / 2, H * 0.70,
              alpha=u2, scale=s2)
        u3, s3 = pop_in(t, 0.7)
        blend(frame, text_img("te debe una salida", "montserrat-800", 74, ARENA, shadow=8), W / 2, H * 0.755,
              alpha=u3, scale=s3)

    # ---- el chat
    if ST[1] <= t < ST[3]:
        frame = apply_gradient(frame, gradient(0.0, 0.45, 0.3))
        u, s = pop_in(t, ST[1] + 0.15)
        blend(frame, B1, W - 60 - B1.shape[1] * s / 2, H * 0.58, alpha=u, scale=s)
        if t >= ST[1] + 1.0:
            u, s = pop_in(t, ST[1] + 1.0)
            blend(frame, B2, 60 + B2.shape[1] * s / 2, H * 0.68, alpha=u, scale=s)
        if t >= ST[2] + 0.6:
            u, s = pop_in(t, ST[2] + 0.6)
            blend(frame, text_img("Visto", "montserrat-500-italic", 34, GRIS, shadow=4), W - 160, H * 0.755,
                  alpha=u)
    # ---- 3 meses después
    if ST[3] <= t < ST[4]:
        u, s = pop_in(t, ST[3] + 0.05, 0.18)
        blend(frame, text_img("3 meses después…", "montserrat-800-italic", 82, BLANCO), W / 2, H * 0.47, alpha=u,
              scale=s)
        blend(frame, B3, W - 60 - B3.shape[1] / 2, H * 0.56, alpha=clamp((t - ST[3] - 0.5) / 0.1))

    # ---- montaje
    if ST[M0] <= t < ST[12]:
        if t < ST[M0] + 2 * B:
            blend(frame, text_img("Mientras tanto, en Survival:", "montserrat-700", 52, BLANCO, shadow=8,
                                  box=AZUL + (220,), pad=(30, 14), radius=14), W / 2, 330,
                  alpha=clamp((t - ST[M0]) / 0.15))
        for k, (_, lab) in enumerate(MONT):
            i = M0 + k
            if ST[i] <= t < ST[i + 1]:
                u, s = pop_in(t, ST[i], 0.16)
                frame = apply_gradient(frame, gradient(0.0, 0.45, 0.6))
                blend(frame, word(lab, 104, AZUL), W / 2, H * 0.76, alpha=u, scale=s)
                if t - ST[i] < 0.07:
                    frame = flash(frame, 0.35)

    # ---- ellos sí salieron
    if ST[12] <= t < END:
        frame = apply_gradient(frame, gradient(0.0, 0.6, 0.5))
        u, s = pop_in(t, ST[12] + 0.15)
        blend(frame, text_img("Ellos sí cumplieron.", "montserrat-800", 76, BLANCO, shadow=10), W / 2, H * 0.74,
              alpha=u, scale=s)
        u, s = pop_in(t, ST[12] + 1.0)
        blend(frame, text_img("¿Y tú?", "montserrat-800", 96, BLANCO, box=TURQ + (250,), pad=(34, 12), radius=18),
              W / 2, H * 0.81, alpha=u, scale=s)

    # ---- cierre
    if t >= END:
        u = t - END
        frame = apply_gradient(frame, gradient(0.0, 0.82, 0.42))
        a, s = pop_in(t, END + 0.1)
        blend(frame, text_img("Etiqueta a quien", "montserrat-800", 82, BLANCO, shadow=10), W / 2, H * 0.55,
              alpha=a, scale=s)
        a, s = pop_in(t, END + 0.4)
        blend(frame, text_img("te debe esta salida", "montserrat-800", 82, AZUL, box=ARENA + (250,), pad=(34, 12),
                              radius=18), W / 2, H * 0.62, alpha=a, scale=s)
        a, s = pop_in(t, END + 1.0)
        blend(frame, text_img("y que pague la cuenta.", "montserrat-600-italic", 54, ARENA, shadow=8), W / 2,
              H * 0.685, alpha=a, scale=s)
        blend(frame, logo_w, W / 2, H * 0.765, alpha=clamp((u - 1.6) / 0.4), scale=0.24)
        blend(frame, text_img("@survivalbistrobarpr", "montserrat-600", 34, BLANCO, shadow=6), W / 2, H * 0.83,
              alpha=clamp((u - 1.9) / 0.4))
        if u > TOTAL - END - 0.4:
            frame = flash(frame, (u - (TOTAL - END - 0.4)) / 0.4 * 0.9, (0, 0, 0))
    return frame


tl.fx.append(fx)

# ----------------------------------------------------------------- audio ---
mix = Mix(TOTAL)
mus = M.style_dembow(TOTAL + 1, BPM)
mix.place(mus, 0, 0.55, "music", 0.05, 1.2)
mix.shot_audio(tl, "orig", 0.9)
mix.place(sfx("pop"), 0.0, 0.8, "fx")
mix.place(sfx("pop"), 0.35, 0.6, "fx")
mix.place(sfx("pop"), 0.7, 0.7, "fx")
mix.place(sfx("notification"), ST[1] + 0.15, 0.6, "fx")
mix.place(sfx("notification"), ST[1] + 1.0, 0.6, "fx")
mix.place(sfx("click-soft"), ST[2] + 0.6, 0.5, "fx")
mix.place(sfx("glitch-2"), ST[3], 0.6, "fx")
for k in range(len(MONT)):
    mix.place(sfx("whoosh-short"), ST[M0 + k] - 0.08, 0.35, "fx")
mix.place(sfx("impact-bass-1"), ST[12], 0.7, "fx")
mix.place(sfx("pop"), ST[12] + 1.0, 0.7, "fx")
for d in (0.1, 0.4, 1.0):
    mix.place(sfx("pop"), END + d, 0.6, "fx")
# pausa cómica: la música se corta en "3 meses después" y vuelve en el montaje
mb = mix.bus("music")
a, b = int(ST[3] * SR), int(ST[M0] * SR)
mb[a:b] *= 0.08

if __name__ == "__main__":
    wav = os.path.join(OUT, NAME + ".wav")
    mix.render(wav, TOTAL, gains={"music": 1.0, "orig": 0.9, "fx": 1.0})
    print("duración", round(TOTAL, 2))
    tmp = os.path.join(OUT, NAME + ("_preview" if PREVIEW else "") + ".mp4")
    tl.render(tmp, wav, preview=PREVIEW)
    os.remove(wav)
    print("listo", tmp)
