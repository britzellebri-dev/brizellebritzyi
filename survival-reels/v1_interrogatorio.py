"""VIDEO 1 — El interrogatorio gastronómico.
Estilo: sala de interrogatorio. Viñeta fuerte, foco de lámpara, expediente con
"sospechosos" y "evidencias", tecleo de máquina, latidos y golpes graves."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
import music as M
from reel import *  # noqa

OUT = os.path.join(os.path.dirname(__file__), "entregas")
os.makedirs(OUT, exist_ok=True)
NAME = "01_Interrogatorio_Gastronomico"
PREVIEW = "--preview" in sys.argv

# corrección: contraste un poco más alto y sombras frías; la comida conserva su color
GRADE = "eq=contrast=1.08:saturation=1.06:gamma=0.97,colorbalance=bs=0.04:bm=0.01:rh=0.02,unsharp=5:5:0.4"

tl = Timeline(GRADE)
# --- gancho
tl.add(PhotoShot("HM1A0071", 2.5, zoom=(1.25, 1.45), center=(0.5, 0.62)))        # carne en la parrilla, humo
tl.add(PhotoShot("DSC05961", 1.0, zoom=(1.15, 1.3), center=(0.5, 0.5)), "flash", 0.15)   # burger
tl.add(VideoShot("IMG_6824", 0.6, 1.2, zoom=(1.35, 1.55), center=(0.45, 0.72)), "flash", 0.15)  # mofongo
# --- sospechoso 1: la hamburguesa
tl.add(VideoShot("IMG_6817", 2.6, 2.3, zoom=(1.2, 1.35), center=(0.5, 0.3)), "black", 0.25)
tl.add(PhotoShot("HM1A0084", 1.7, zoom=(1.05, 1.25), center=(0.5, 0.5)), "cut")
tl.add(VideoShot("IMG_6820", 2.2, 1.6, speed=0.5, zoom=(1.1, 1.25), center=(0.5, 0.45)), "cut")
tl.add(PhotoShot("DSC05958", 1.6, zoom=(1.0, 1.15), center=(0.5, 0.55), mode="cover"), "cut")
# --- sospechoso 2: el mofongo
tl.add(VideoShot("IMG_9199", 1.1, 1.7, speed=0.5, zoom=(1.0, 1.12), center=(0.5, 0.6), audio=True, gain=1.2), "black", 0.25)
tl.add(VideoShot("IMG_6824", 0.2, 2.2, zoom=(1.15, 1.0), center=(0.45, 0.62)), "cut")
tl.add(PhotoShot("DSC07159", 1.6, zoom=(1.1, 1.3), center=(0.5, 0.55)), "cut")
tl.add(PhotoShot("DSC08097", 1.4, zoom=(1.2, 1.35), center=(0.5, 0.62)), "cut")
tl.add(PhotoShot("HM1A0113", 1.5, zoom=(1.0, 1.15), center=(0.5, 0.5)), "cut")
# --- veredicto
tl.add(ColorShot(NEGRO, 5.6), "black", 0.2)

lay, TOTAL = tl.layout()
ST = [s for s, *_ in lay]
VERD = ST[-1]

# imágenes para la pantalla dividida del veredicto
from PIL import Image as _I
def _still(shot, t):
    for k, fr in enumerate(shot.frames(GRADE)):
        if k >= int(t * FPS):
            return fr
top_img = _still(PhotoShot("HM1A0084", 1, zoom=(1.0, 1.0), center=(0.5, 0.45)), 0)
bot_img = _still(PhotoShot("DSC07129", 1, zoom=(1.0, 1.0), center=(0.5, 0.55)), 0)
top_img = crop_zoom(top_img, 1.0, 0.5, 0.5)[H // 4: H // 4 + H // 2]
bot_img = crop_zoom(bot_img, 1.0, 0.5, 0.5)[H // 4: H // 4 + H // 2]

logo_w = np.asarray(_I.open(os.path.join(os.path.dirname(__file__), "assets", "logo_white.png")))

# ----------------------------------------------------------------- textos ---
def typewriter_text(full, t0, cps=24):
    """Devuelve la porción visible del texto según el tiempo (efecto máquina de escribir)."""
    def f(t):
        k = int(max(0, t - t0) * cps)
        return full[:k]
    return f

HOOK = "Tenemos que hacerte una\npregunta importante…"
hook_tw = typewriter_text(HOOK, 0.15, 32)


def tag(text, size=44, box=AZUL, fill=BLANCO):
    return text_img(text, "montserrat-800", size, fill, box=box + (235,), pad=(28, 14), radius=10, tracking=3)


def fx(frame, t):
    # luz de lámpara: viñeta fuerte y parpadeo al inicio
    v = vignette(0.78 if t < VERD else 0.0, 1.8)
    frame = (frame.astype(np.float32) * v).astype(np.uint8)
    if t < 0.5:
        frame = flash(frame, 0.85 * (1 - t / 0.5), (0, 0, 0))
    if 0.9 < t < 1.05 or 1.6 < t < 1.68:
        frame = flash(frame, 0.55, (0, 0, 0))

    # gancho
    if t < ST[1]:
        frame = apply_gradient(frame, gradient(0.0, 0.7, 0.35))
        txt = hook_tw(t)
        if txt:
            blend(frame, text_img(txt + ("|" if int(t * 3) % 2 == 0 else " "), "montserrat-700", 70, BLANCO, shadow=6, max_w=960),
                  W / 2, H * 0.70, anchor="top")
    if ST[1] <= t < ST[3]:
        frame = apply_gradient(frame, gradient(0.0, 0.6, 0.4))
        q = text_img("¿Eres de", "montserrat-600", 64, ARENA, shadow=6)
        blend(frame, q, W / 2, H * 0.56)
        u1 = (t - ST[1]) / 0.25
        blend(frame, tag("HAMBURGUESA", 92), W / 2, H * 0.65, scale=lerp(1.6, 1.0, back_out(u1)), alpha=clamp(u1 * 2))
        if t >= ST[2]:
            u2 = (t - ST[2]) / 0.25
            blend(frame, text_img("o de", "montserrat-600", 60, ARENA, shadow=6), W / 2, H * 0.735, alpha=clamp(u2 * 2))
            blend(frame, tag("MOFONGO?", 104, TURQ), W / 2, H * 0.81, scale=lerp(1.7, 1.0, back_out(u2)), alpha=clamp(u2 * 2))

    # expediente: sospechosos
    for i0, i1, num, name in [(3, 7, "1", "LA HAMBURGUESA"), (7, 12, "2", "EL MOFONGO")]:
        if ST[i0] <= t < ST[i1]:
            u = (t - ST[i0]) / 0.35
            frame = apply_gradient(frame, gradient(0.45, 0.0, 0.2), )
            blend(frame, text_img(f"SOSPECHOSO #{num}", "montserrat-700", 38, TURQ, tracking=8, shadow=4), W / 2, 250,
                  alpha=clamp(u))
            blend(frame, text_img(name, "cinzel-700", 76, BLANCO, shadow=8, max_w=1040), W / 2, 330, alpha=clamp(u),
                  scale=lerp(1.25, 1.0, ease_out(u)))

    # evidencias (datos del menú)
    ev = [
        (4, "EVIDENCIA A", "Bistro Burger"),
        (5, "EVIDENCIA B", "Sliders en pan brioche"),
        (6, "EVIDENCIA C", "Con papas o ensalada"),
        (8, "EVIDENCIA A", "Plátano majado"),
        (9, "EVIDENCIA B", "Mar y tierra"),
        (11, "EVIDENCIA C", "Mofonguitos con spicy crab"),
    ]
    for i, a, b in ev:
        if ST[i] <= t < ST[i + 1]:
            u = (t - ST[i]) / 0.22
            y = H * 0.80
            blend(frame, tag(a, 36, TURQ), 90, y - 70, anchor="topleft", alpha=clamp(u),
                  scale=1.0)
            blend(frame, text_img(b, "montserrat-700", 64, BLANCO, shadow=7, max_w=900, align="left"), 96, y + 10,
                  anchor="topleft", alpha=clamp(u * 1.5))
            # flash de cámara de evidencia
            if t - ST[i] < 0.1:
                frame = flash(frame, 0.5 * (1 - (t - ST[i]) / 0.1))

    # veredicto: pantalla dividida
    if t >= VERD:
        u = t - VERD
        sl = ease_out(u / 0.45)
        frame[:] = NEGRO
        off = int((1 - sl) * W)
        frame[: H // 2, : W - off] = top_img[:, off:] if off < W else frame[: H // 2, :0]
        frame[H // 2:, off:] = bot_img[:, : W - off] if off < W else frame[H // 2:, :0]
        # alternar la luz entre los dos sospechosos
        if 0.6 < u < 2.4:
            k = int((u - 0.6) * 4) % 2
            half = slice(H // 2, H) if k == 0 else slice(0, H // 2)
            frame[half] = (frame[half].astype(np.float32) * 0.35).astype(np.uint8)
        frame[H // 2 - 4: H // 2 + 4] = TURQ
        tag_a = clamp(u / 0.3) * (1 - clamp((u - 2.4) / 0.2))
        if tag_a > 0:
            blend(frame, tag("HAMBURGUESA", 64), W / 2, H * 0.43, alpha=tag_a)
            blend(frame, tag("MOFONGO", 64, TURQ), W / 2, H * 0.57, alpha=tag_a)
        if u > 1.0:
            a = clamp((u - 1.0) / 0.3)
            blend(frame, text_img("No puedes decir\nque los dos.", "montserrat-800", 78, BLANCO, stroke=0, shadow=10,
                                  box=(0, 0, 0, 170), pad=(40, 26), radius=22), W / 2, H * 0.22, alpha=a,
                  scale=lerp(1.15, 1, ease_out(a)))
        if u > 2.5:
            a = clamp((u - 2.5) / 0.3)
            frame = (frame.astype(np.float32) * (1 - 0.55 * a)).astype(np.uint8)
            blend(frame, text_img("¿Cuál escoges?", "cinzel-700", 104, BLANCO, shadow=12), W / 2, H * 0.44, alpha=a,
                  scale=lerp(1.3, 1.0, back_out(a)))
            blend(frame, text_img("Déjalo en los comentarios", "montserrat-600", 48, ARENA, shadow=6), W / 2, H * 0.53,
                  alpha=clamp((u - 3.0) / 0.3))
            blend(frame, logo_w, W / 2, H * 0.80, alpha=clamp((u - 3.4) / 0.4) * 0.95, scale=0.36)
            blend(frame, text_img("Base Ramey · Aguadilla", "montserrat-500", 34, GRIS, tracking=3), W / 2, H * 0.885,
                  alpha=clamp((u - 3.6) / 0.4))
    return grain(frame, 4, int(t * FPS))


tl.fx.append(fx)

# ----------------------------------------------------------------- audio ---
mix = Mix(TOTAL)
mix.place(M.style_interrogatorio(TOTAL + 1), 0, 0.55, "music", 0.8, 1.5)
mix.shot_audio(tl, "orig", 0.8)
# tecleo del gancho
for k, ch in enumerate(HOOK):
    if ch.strip():
        mix.place(M.stereo(M.typewriter()), 0.15 + k / 32, 0.35, "fx")
mix.place(M.stereo(M.ding()), 0.15 + len(HOOK) / 32 + 0.05, 0.25, "fx")
mix.place(sfx("impact-bass-1"), ST[1], 0.9, "fx")
mix.place(sfx("impact-bass-2"), ST[2], 1.0, "fx")
mix.place(sfx("whoosh-cinematic"), ST[3] - 0.25, 0.6, "fx")
mix.place(sfx("whoosh-cinematic"), ST[7] - 0.25, 0.6, "fx")
for i in (4, 5, 6, 8, 9, 11):
    mix.place(sfx("click"), ST[i], 0.6, "fx")
mix.place(M.stereo(M.riser(1.4)), VERD - 1.3, 0.6, "fx")
mix.place(M.stereo(M.impact()), VERD, 0.9, "fx")
mix.place(M.stereo(M.impact()), VERD + 1.0, 0.6, "fx")
mix.place(sfx("impact-bass-1"), VERD + 2.5, 0.9, "fx")
# los latidos de la música se silencian un instante antes del veredicto (pausa estratégica)
mb = mix.bus("music")
a, b = int((VERD - 0.35) * SR), int((VERD + 0.05) * SR)
mb[a:b] *= np.linspace(1, 0.1, b - a)[:, None]

if __name__ == "__main__":
    wav = os.path.join(OUT, NAME + ".wav")
    mix.render(wav, TOTAL, gains={"music": 1.0, "orig": 0.9, "fx": 1.0})
    print("duración", round(TOTAL, 2))
    tmp = os.path.join(OUT, NAME + ("_preview" if PREVIEW else "") + ".mp4")
    tl.render(tmp, wav, preview=PREVIEW)
    os.remove(wav)
    print("listo", tmp)
