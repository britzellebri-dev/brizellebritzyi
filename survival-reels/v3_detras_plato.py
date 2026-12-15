"""VIDEO 3 — Detrás de cada plato.
Estilo: cinematográfico y elegante. Cámara lenta (originales a 60 fps), corrección
cálida y suave, franjas de cine que se abren al final, tipografía Cinzel fina,
piano. Manos del equipo de cocina en primer plano y platos terminados.

Importante: en el material no hay ninguna toma identificada como el chef Damián
Hernández, así que no se muestra ningún rostro ni se inventa biografía: el texto
solo presenta "la cocina del chef Damián Hernández" (pendiente de confirmar)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
import music as M
from reel import *  # noqa

OUT = os.path.join(os.path.dirname(__file__), "entregas")
os.makedirs(OUT, exist_ok=True)
NAME = "03_Detras_de_cada_Plato"
PREVIEW = "--preview" in sys.argv

# cálido y suave, negros un poco levantados (look de cine), color de la comida intacto
GRADE = ("eq=contrast=1.05:saturation=1.0:gamma=1.0,"
         "colorbalance=rs=0.03:gs=0.01:bs=-0.03:rm=0.02:bm=-0.02:rh=0.01:bh=-0.02,"
         "curves=all='0/0.03 0.5/0.5 1/0.97',unsharp=5:5:0.3")

tl = Timeline(GRADE)
tl.add(VideoShot("IMG_4241", 0.9, 2.8, speed=0.5, zoom=(1.25, 1.4), center=(0.45, 0.6)))            # 0 gancho: salteado al fuego
tl.add(VideoShot("IMG_4240", 0.1, 1.1, speed=0.5, zoom=(1.3, 1.4), center=(0.45, 0.55)), "fade", 0.3)  # 1
tl.add(VideoShot("IMG_4261", 1.6, 2.4, speed=0.5, zoom=(1.15, 1.25), center=(0.45, 0.6)), "fade", 0.3)  # 2 queso
tl.add(VideoShot("IMG_4256", 1.9, 2.6, speed=0.6, zoom=(1.2, 1.3), center=(0.45, 0.7)), "fade", 0.3)  # 3 sartén al plato
tl.add(VideoShot("IMG_9235", 0.2, 2.4, speed=0.6, zoom=(1.05, 1.15), center=(0.5, 0.6), audio=True,
                 gain=1.0), "fade", 0.3)                                                               # 4 emplatado
tl.add(VideoShot("IMG_9254", 1.9, 2.6, speed=0.6, zoom=(1.15, 1.25), center=(0.4, 0.55)), "fade", 0.3)  # 5 cremosa de ajo
tl.add(VideoShot("IMG_4268", 1.6, 2.0, speed=0.6, zoom=(1.2, 1.3), center=(0.4, 0.6)), "fade", 0.3)  # 6 sopa
tl.add(VideoShot("IMG_4266", 0.3, 1.6, speed=0.7, zoom=(1.1, 1.2), center=(0.45, 0.62)), "fade", 0.3)  # 7 mar y tierra
# platos terminados
tl.add(PhotoShot("DSC07159", 1.9, zoom=(1.0, 1.1), center=(0.5, 0.55)), "fade", 0.35)               # 8
tl.add(PhotoShot("DSC06910", 1.9, zoom=(1.05, 1.15), center=(0.5, 0.5)), "fade", 0.35)              # 9
tl.add(PhotoShot("HM1A1885", 1.9, zoom=(1.05, 1.15), center=(0.5, 0.5)), "fade", 0.35)              # 10
tl.add(PhotoShot("DSC07409", 1.9, zoom=(1.05, 1.15), center=(0.5, 0.5)), "fade", 0.35)              # 11
# cierre
tl.add(PhotoShot("DSC07129", 5.4, zoom=(1.0, 1.12), center=(0.5, 0.55)), "fade", 0.5)               # 12

lay, TOTAL = tl.layout()
ST = [s for s, *_ in lay]
END = ST[12]

from PIL import Image as _I
logo_w = np.asarray(_I.open(os.path.join(os.path.dirname(__file__), "assets", "logo_white.png")))
BAR = 150  # franjas de cine


def line_text(txt, size=58, fname="cinzel-600", fill=BLANCO, tracking=2):
    return text_img(txt, fname, size, fill, shadow=8, tracking=tracking, max_w=960)


def fade_win(t, t0, t1, fi=0.5, fo=0.5):
    return clamp((t - t0) / fi) * clamp((t1 - t) / fo)


CAPTIONS = [  # (índice de toma, texto) — solo lo que se ve o se dice en el material
    (2, "Mar y tierra de la casa"),
    (5, "Lomo relleno de amarillo\ncon cremosa de ajo"),
]
WORDS = [(3, "Precisión"), (4, "Detalle"), (6, "Paciencia")]


def fx(frame, t):
    # franjas de cine que se abren en el cierre
    bar = int(BAR * (1 - ease_in_out(clamp((t - END) / 0.8))))
    if bar > 0:
        frame[:bar] = 0
        frame[H - bar:] = 0
    frame = (frame.astype(np.float32) * vignette(0.45, 2.4)).astype(np.uint8)
    # entrada desde negro
    if t < 0.6:
        frame = flash(frame, 1 - t / 0.6, (0, 0, 0))

    # gancho: tres líneas que entran una a una
    if t < ST[2]:
        frame = apply_gradient(frame, gradient(0.0, 0.7, 0.4))
        a1 = fade_win(t, 0.15, ST[2] - 0.2, 0.35, 0.4)
        a2 = fade_win(t, 0.65, ST[2] - 0.2, 0.35, 0.4)
        a3 = fade_win(t, 1.15, ST[2] - 0.2, 0.35, 0.4)
        blend(frame, line_text("Detrás de cada plato", 68), W / 2, H * 0.66, alpha=a1,
              scale=lerp(1.04, 1.0, ease_out(clamp(t / 0.8))))
        blend(frame, line_text("hay una historia", 60, "montserrat-400-italic", ARENA, 1), W / 2, H * 0.715, alpha=a2)
        blend(frame, line_text("que merece contarse.", 60, "montserrat-400-italic", ARENA, 1), W / 2, H * 0.755,
              alpha=a3)

    # presentación del chef (sin rostro)
    if ST[2] + 0.3 <= t < ST[4]:
        a = fade_win(t, ST[2] + 0.3, ST[4] - 0.1, 0.5, 0.5)
        frame = apply_gradient(frame, gradient(0.0, 0.55 * a, 0.55))
        blend(frame, text_img("LA COCINA DEL CHEF", "montserrat-600", 32, TURQ, tracking=10, shadow=5), W / 2,
              H * 0.735, alpha=a)
        blend(frame, line_text("Damián Hernández", 76, "cinzel-700"), W / 2, H * 0.78, alpha=a,
              scale=lerp(1.05, 1.0, ease_out(clamp((t - ST[2] - 0.3) / 1.0))))
        # línea fina que se dibuja
        lw = int(360 * ease_out(clamp((t - ST[2] - 0.5) / 0.8)))
        if lw > 0:
            y = int(H * 0.815)
            frame[y:y + 2, W // 2 - lw // 2: W // 2 + lw // 2] = (np.array(MADERA) * a + frame[y:y + 2, W // 2 - lw // 2: W // 2 + lw // 2] * (1 - a)).astype(np.uint8)

    # palabras sueltas, discretas, arriba
    for i, wd in WORDS:
        if ST[i] <= t < ST[i + 1]:
            a = fade_win(t, ST[i] + 0.2, ST[i + 1], 0.4, 0.35)
            blend(frame, line_text(wd.upper(), 44, "cinzel-400", BLANCO, 12), W / 2, BAR + 110, alpha=a)

    # rótulos de plato (abajo, pequeños)
    for i, txt in CAPTIONS:
        if ST[i + 1] > t >= ST[i] + 0.3 and not (ST[2] + 0.3 <= t < ST[4]):
            a = fade_win(t, ST[i] + 0.3, ST[i + 1], 0.4, 0.35)
            frame = apply_gradient(frame, gradient(0.0, 0.7 * a, 0.5))
            blend(frame, text_img(txt, "montserrat-500-italic", 46, BLANCO, shadow=8, max_w=900, box=(0, 0, 0, 140), pad=(30, 14), radius=14), W / 2, H * 0.80,
                  alpha=a)
    # el rótulo de "mar y tierra" va también en la toma 7 (el mismo plato al horno)
    if ST[7] + 0.2 <= t < ST[8]:
        a = fade_win(t, ST[7] + 0.2, ST[8], 0.3, 0.3)
        frame = apply_gradient(frame, gradient(0.0, 0.45 * a, 0.6))
        blend(frame, text_img("Al horno, con camarones y queso", "montserrat-500-italic", 46, BLANCO, shadow=8, box=(0, 0, 0, 140), pad=(30, 14), radius=14),
              W / 2, H * 0.80, alpha=a)

    # platos terminados: un solo rótulo para el bloque
    if ST[8] <= t < END:
        a = fade_win(t, ST[8] + 0.2, END, 0.5, 0.4)
        blend(frame, line_text("El resultado", 52, "cinzel-400", BLANCO, 8), W / 2, BAR + 110, alpha=a)

    # cierre
    if t >= END:
        u = t - END
        frame = apply_gradient(frame, gradient(0.55, 0.9, 0.3))
        a1 = clamp((u - 0.5) / 0.6)
        blend(frame, line_text("Ven a probar", 64, "montserrat-300-italic", ARENA, 1), W / 2, H * 0.58, alpha=a1)
        blend(frame, line_text("la cocina de Damián", 74, "cinzel-700"), W / 2, H * 0.635, alpha=clamp((u - 0.9) / 0.6),
              scale=lerp(1.05, 1.0, ease_out(clamp((u - 0.9) / 1.2))))
        blend(frame, logo_w, W / 2, H * 0.205, alpha=clamp((u - 1.6) / 0.7) * 0.95, scale=0.34)
        blend(frame, text_img("SURVIVAL BISTRO BAR  ·  BASE RAMEY, AGUADILLA", "montserrat-500", 28, GRIS,
                              tracking=4), W / 2, H * 0.70, alpha=clamp((u - 2.0) / 0.6))
        blend(frame, text_img("Sabores que te conectan", "montserrat-300-italic", 40, BLANCO, shadow=5), W / 2,
              H * 0.745, alpha=clamp((u - 2.5) / 0.6))
        if u > TOTAL - END - 0.6:
            frame = flash(frame, (u - (TOTAL - END - 0.6)) / 0.6, (0, 0, 0))
    return grain(frame, 3, int(t * FPS))


tl.fx.append(fx)

# ----------------------------------------------------------------- audio ---
mix = Mix(TOTAL)
mix.place(M.style_cinematico(TOTAL + 1), 0, 0.6, "music", 1.0, 2.0)
mix.shot_audio(tl, "orig", 0.7)
mix.place(sfx("whoosh-cinematic"), 0.0, 0.35, "fx")
mix.place(sfx("whoosh-cinematic"), END - 0.4, 0.4, "fx")
mix.place(M.stereo(M.impact(2.0)), END + 0.9, 0.35, "fx")
mix.place(sfx("sparkle"), END + 1.6, 0.25, "fx")

if __name__ == "__main__":
    wav = os.path.join(OUT, NAME + ".wav")
    mix.render(wav, TOTAL, gains={"music": 1.0, "orig": 0.8, "fx": 1.0})
    print("duración", round(TOTAL, 2))
    tmp = os.path.join(OUT, NAME + ("_preview" if PREVIEW else "") + ".mp4")
    tl.render(tmp, wav, preview=PREVIEW)
    os.remove(wav)
    print("listo", tmp)
