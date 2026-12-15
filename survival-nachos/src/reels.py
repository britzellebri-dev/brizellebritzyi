"""Los cuatro reels de los Nachos de Survival Bistro Bar.

Uso:  python3 reels.py [1 2 3 4]      (sin argumentos: los cuatro)
Necesita los clips en $NACHOS_WORK/hq/<IMG>.mov (1080x1920, 60 fps, ya corregidos de color).
Entrega en ../entregas/: SURVIVAL_NACHOS_REEL_0X.mp4 (con textos) y _LIMPIO.mp4 (sin textos).
"""
import os
import subprocess
import sys

import numpy as np

import audio as A
import music
import video as V
from video import AZUL, ARENA, TURQUESA, BLANCO, MADERA

OUT = os.path.join(V.HERE, "..", "entregas")
TMP = os.path.join(V.WORK, "build")
os.makedirs(OUT, exist_ok=True)
os.makedirs(TMP, exist_ok=True)

PILL = AZUL + (225,)
KITCHEN = {"8062", "8064", "8066", "8067", "8068", "8069", "8070", "8071", "8072"}


# --------------------------------------------------------------- ambiente
_amb = {}


def amb(clip):
    if clip not in _amb:
        p = os.path.join(TMP, f"amb_{clip}.wav")
        if not os.path.exists(p):
            V.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(V.HQ, f"{clip}.mov"), "-vn", "-ac", "1", "-ar", "48000", p])
        _amb[clip] = A.read(p)
    return _amb[clip]


def ambience(plan, total):
    """Sonido real de cada toma, muy bajo: da textura sin tapar el foley."""
    bed = A.silence(total + 1)
    t = 0
    for s in plan:
        x = amb(s["clip"])
        i = A.secs(s["t_in"])
        piece = x[i:i + A.secs(s["dur"])]
        if s.get("reverse"):
            piece = piece[::-1]
        if len(piece) < A.secs(s["dur"]):
            piece = np.pad(piece, (0, A.secs(s["dur"]) - len(piece)))
        f = A.secs(0.03)
        piece = piece.copy()
        piece[:f] *= np.linspace(0, 1, f)
        piece[-f:] *= np.linspace(1, 0, f)
        if s["clip"] in KITCHEN:  # el extractor de la cocina es un rugido: casi fuera
            piece = A.hp(piece, 250) * 0.12
        else:
            piece = A.hp(piece, 120) * 0.5
        A.add(bed, piece, s["at"])
        t = s["at"] + s["dur"]
    return bed[: A.secs(total)]


def layout(plan, td=0.0):
    t = 0
    for s in plan:
        s["at"] = t
        t += s["dur"] - (td if s.get("x") else 0)
    return t


def render_plan(plan, name, xf=None):
    paths = [V.seg(s["clip"], s["t_in"], s["dur"], s.get("speed", 1), s.get("z0", 1), s.get("z1"),
                   s.get("ox", .5), s.get("oy", .5), s.get("reverse", False)) for s in plan]
    base = os.path.join(TMP, f"{name}_base.mp4")
    if xf:
        items = [(p, s["dur"], s.get("x"), xf) for p, s in zip(paths, plan)]
        _, total = V.xfade_chain(items, base)
    else:
        V.concat(paths, base)
        total = sum(s["dur"] for s in plan)
    return base, total


def mix_and_finish(name, base, total, music_st, fx, amb_bed, texts, music_db=-27, fx_db=-19, amb_db=-34, fade=True):
    n = A.secs(total)
    m = music_st[:n]
    if len(m) < n:
        m = np.pad(m, ((0, n - len(m)), (0, 0)))
    m = m * 10 ** ((music_db - A.rms_db(m)) / 20)
    fxm = fx[:n] * 10 ** ((fx_db - A.rms_db(fx[:n] + 1e-9)) / 20) if np.any(fx) else fx[:n]
    ab = amb_bed[:n] * 10 ** ((amb_db - A.rms_db(amb_bed[:n] + 1e-9)) / 20) if np.any(amb_bed) else amb_bed[:n]
    fx_st = A.to_stereo(A.reverb(fxm, 0.5, 0.08) + ab)
    st = m + fx_st
    if fade:
        fo = A.secs(0.25)
        st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    wav = os.path.join(TMP, f"{name}.wav")
    A.write(wav, st)
    for clean in (False, True):
        out = os.path.join(OUT, f"{name}{'_LIMPIO' if clean else ''}.mp4")
        V.finish(base, [] if clean else texts, wav, out)
        V.loudnorm(out)
        print("ok", out)


def txt(name, items):
    return V.text_png(os.path.join(TMP, name + ".png"), items)


def big(text, y, size=84, color=BLANCO, **kw):
    return dict(text=text, y=y, size=size, color=color, maxw=900, **kw)


def pill(text, y, size=46, color=ARENA, box=PILL, **kw):
    return dict(text=text, y=y, size=size, color=color, box=box, maxw=860, **kw)


# ======================================================== REEL 01 · ASMR
def reel1():
    name = "SURVIVAL_NACHOS_REEL_01"
    plan = [
        dict(clip="8066", t_in=0.10, dur=2.00, speed=0.5, z0=1.30, z1=1.12, ox=.35, oy=.45),  # crema sobre queso (gancho)
        dict(clip="8062", t_in=0.20, dur=0.70, speed=1.0),                                     # plato y totopos
        dict(clip="8064", t_in=0.60, dur=2.00, speed=0.6, z0=1.0, z1=1.12, oy=.35),           # queso rallado, lento
        dict(clip="8064", t_in=6.30, dur=1.00, speed=1.0, z0=1.22, z1=1.22, oy=.35),
        dict(clip="8066", t_in=2.00, dur=0.50, speed=1.0),                                     # queso derretido
        dict(clip="8066", t_in=2.30, dur=2.50, speed=0.6, z0=1.08, z1=1.0),                   # hilo de crema
        dict(clip="8067", t_in=0.00, dur=1.80, speed=0.6, z0=1.12, z1=1.0, oy=.4),            # pico de gallo
        dict(clip="8067", t_in=1.10, dur=1.00, speed=1.0),
        dict(clip="8070", t_in=1.00, dur=2.40, speed=0.6, z0=1.1, z1=1.0, oy=.4),             # lluvia de aceitunas
        dict(clip="8071", t_in=0.00, dur=0.90, speed=1.0),
        dict(clip="8072", t_in=0.50, dur=2.00, speed=1.0, z0=1.0, z1=1.12),                   # resultado
        dict(clip="8077", t_in=0.30, dur=2.00, speed=0.8),                                     # terraza, de cerca
        dict(clip="8078", t_in=0.00, dur=1.38, speed=1.0, z0=1.0, z1=1.06),
        dict(clip="8073", t_in=0.00, dur=2.45, speed=1.0),                                     # pared verde de Survival
    ]
    total = layout(plan)
    base, total = render_plan(plan, name)
    T = [s["at"] for s in plan]

    fx = A.silence(total + 1)
    A.add(fx, A.drizzle(1.95, 1.0), 0.03)
    A.add(fx, A.crunch(0.6, 40, 0.5), T[1] + 0.05)
    A.add(fx, A.sprinkle(1.9, 1.0), T[2] + 0.15)
    A.add(fx, A.sprinkle(0.9, 0.9), T[3] + 0.05)
    A.add(fx, A.drizzle(2.4, 1.0), T[5] + 0.05)
    A.add(fx, A.patter(1.6, 18, 1.0), T[6] + 0.05)
    A.add(fx, A.patter(0.9, 8, 0.6), T[7])
    rr = np.random.default_rng(3)
    A.add(fx, A.drops(sorted(rr.uniform(0.1, 2.2, 16)), 0.9), T[8])
    A.add(fx, A.drops([0.15, 0.45], 0.8), T[9])
    A.add(fx, A.tap(0.6), 0.05)

    texts = [
        (txt("r1_hook", [big("Queso\nsobre queso.", 420, 100), pill("Sube el volumen", 640, 40)]), 0.0, T[1], 0.12),
        (txt("r1_l1", [pill("queso rallado", 1330)]), T[2] + 0.2, T[4], 0.15),
        (txt("r1_l2", [pill("+ crema", 1330)]), T[5] + 0.1, T[6], 0.15),
        (txt("r1_l3", [pill("+ pico de gallo", 1330)]), T[6] + 0.1, T[8], 0.15),
        (txt("r1_l4", [pill("+ aceitunas", 1330)]), T[8] + 0.1, T[10], 0.15),
        (txt("r1_end", [dict(text="NACHOS", y=520, size=128, font="Cinzel.ttf", var="Bold", color=ARENA, tracking=6, shadow_a=190),
                        dict(text="SURVIVAL · BISTRO BAR", y=640, size=40, font="Cinzel.ttf", var="Bold", color=BLANCO, tracking=4, shadow_a=200),
                        pill("Ven con hambre.", 1330, 50, color=BLANCO, box=TURQUESA + (235,))]), T[13], total, 0.25),
    ]
    mix_and_finish(name, base, total, music.lofi(total + 1), fx, ambience(plan, total), texts,
                   music_db=-30, fx_db=-18, amb_db=-36)


# ==================================================== REEL 02 · HUMOR
def reel2():
    name = "SURVIVAL_NACHOS_REEL_02"
    forks = [("8032", 1.60, 0.90, 1.0, "mi hermana"),
             ("8029", 0.35, 1.00, 1.15, "el que «no tenía hambre»"),
             ("8030", 0.55, 0.80, 1.1, "el que llegó tarde"),
             ("8033", 1.30, 0.85, 1.0, "el de la mesa de al lado"),
             ("8031", 0.60, 0.90, 1.1, "mi mamá"),
             ("8034", 0.30, 0.70, 1.1, "y uno que ni conozco")]
    plan = [dict(clip="8077", t_in=0.40, dur=1.60, speed=1.0, z0=1.12, z1=1.0),
            dict(clip="8081", t_in=0.20, dur=0.80, speed=1.0)]
    plan += [dict(clip=c, t_in=t, dur=d, speed=sp, label=l) for c, t, d, sp, l in forks]
    plan += [dict(clip="8078", t_in=0.00, dur=1.80, speed=0.75, z0=1.0, z1=1.25),       # yo, protegiendo mis nachos
             dict(clip="8073", t_in=0.00, dur=2.45, speed=1.0),                          # se los lleva
             dict(clip="8081", t_in=1.00, dur=3.60, speed=1.0)]                          # cierre
    total = layout(plan)
    base, total = render_plan(plan, name)
    T = [s["at"] for s in plan]
    i_me, i_twist, i_end = 8, 9, 10

    fx = A.silence(total + 1)
    texts = [(txt("r2_hook", [big("Pedí nachos «para compartir».", 430, 82)]), 0.0, T[2], 0.12)]
    texts.append((txt("r2_head", [big("Y llegaron:", 330, 70)]), T[2], T[i_me], 0.1))
    for k, s in enumerate(plan[2:2 + len(forks)]):
        texts.append((txt(f"r2_f{k}", [pill(s["label"], 470, 52, color=BLANCO, box=TURQUESA + (235,))]), s["at"] + 0.05, s["at"] + s["dur"], 0.06))
        A.add(fx, A.whoosh(0.32, 0.9, up=False), s["at"] + 0.05)
        A.add(fx, A.tap(0.5), s["at"] + 0.05)
    texts.append((txt("r2_me", [big("Yo, protegiendo mis nachos:", 430, 80)]), T[i_me], T[i_twist], 0.1))
    texts.append((txt("r2_tw", [big("Lo siento.\nEstos no se comparten.", 430, 82)]), T[i_twist] + 0.25, T[i_end], 0.12))
    texts.append((txt("r2_end", [big("Pídanse los suyos.", 430, 86),
                                 pill("Etiqueta al que siempre pide «una probadita»", 1300, 44, color=BLANCO),
                                 dict(text="SURVIVAL · BISTRO BAR", y=1490, size=36, font="Cinzel.ttf", var="Bold", color=ARENA, tracking=4, shadow_a=200)]),
                  T[i_end] + 0.1, total, 0.15))
    A.add(fx, A.whoosh(0.4, 1.0, up=True), T[i_twist] - 0.1)
    A.add(fx, A.tap(0.6), T[i_end] + 0.1)
    mus = music.playful(total + 1, stop_at=T[i_twist] - 0.05, stop_len=0.55)
    mix_and_finish(name, base, total, mus, fx, ambience(plan, total), texts, music_db=-24, fx_db=-22, amb_db=-34)


# ================================================== REEL 03 · CINEMATIC
def reel3():
    name = "SURVIVAL_NACHOS_REEL_03"
    XF = 0.35
    plan = [
        dict(clip="8077", t_in=0.20, dur=2.60, speed=0.6, z0=1.12, z1=1.0, x="fade"),
        dict(clip="8064", t_in=0.70, dur=2.20, speed=0.5, z0=1.0, z1=1.1, oy=.35, x="fade"),
        dict(clip="8066", t_in=0.15, dur=2.40, speed=0.5, z0=1.15, z1=1.05, ox=.35, x="fade"),
        dict(clip="8067", t_in=0.00, dur=2.20, speed=0.5, z0=1.1, z1=1.0, x="fade"),
        dict(clip="8070", t_in=1.10, dur=2.40, speed=0.55, z0=1.08, z1=1.0, x="fade"),
        dict(clip="8072", t_in=0.30, dur=2.40, speed=1.0, z0=1.0, z1=1.12, x="fadeblack"),
        dict(clip="7958", t_in=0.50, dur=2.60, speed=1.3, x="smoothleft"),
        dict(clip="8080", t_in=2.30, dur=2.40, speed=1.1, x="fade"),
        dict(clip="8081", t_in=0.00, dur=2.40, speed=0.8, x="fade"),
        dict(clip="8078", t_in=0.00, dur=1.30, speed=1.0, z0=1.0, z1=1.06, x="fade"),
        dict(clip="8073", t_in=0.00, dur=3.00, speed=0.82),
    ]
    layout(plan, XF)
    base, total = render_plan(plan, name, xf=XF)
    T = [s["at"] for s in plan]
    fx = A.silence(total + 1)
    A.add(fx, A.sprinkle(1.8, 0.8), T[1] + 0.2)
    A.add(fx, A.drizzle(2.0, 0.8), T[2] + 0.1)
    A.add(fx, A.patter(1.8, 12, 0.8), T[3] + 0.05)
    A.add(fx, A.drops(sorted(np.random.default_rng(5).uniform(0.1, 2.0, 12)), 0.7), T[4])
    A.add(fx, A.whoosh(0.6, 0.7, up=True), T[6] - 0.3)
    it = lambda t, y, s=58: dict(text=t, y=y, size=s, font="PlayfairDisplay-Italic.ttf", color=BLANCO, shadow_a=200, maxw=900)
    G = dict(grad=(0, 900, 175))
    texts = [
        (txt("r3_t1", [G, dict(text="NACHOS", y=520, size=150, font="Cinzel.ttf", var="Bold", color=ARENA, tracking=10, shadow_a=200),
                       it("de Survival Bistro Bar", 650, 56)]), 0.15, T[1] + 0.3, 0.3),
        (txt("r3_t2", [G, it("Capa por capa.", 380, 66)]), T[1] + 0.4, T[3], 0.3),
        (txt("r3_t3", [G, it("Hecho en nuestra cocina.", 380, 66)]), T[3] + 0.3, T[5] + 0.6, 0.3),
        (txt("r3_t4", [G, it("Para disfrutar\njunto a la piscina.", 400, 66)]), T[6] + 0.5, T[8] + 0.6, 0.3),
        (txt("r3_end", [dict(grad=(0, 1000, 190)), dict(text="SURVIVAL", y=440, size=120, font="Cinzel.ttf", var="Bold", color=ARENA, tracking=8, shadow_a=200),
                        dict(text="BISTRO BAR", y=545, size=40, font="Cinzel.ttf", var="Bold", color=BLANCO, tracking=12, shadow_a=200),
                        it("Sabores que te conectan.", 680, 60),
                        dict(text="Te esperamos", y=770, size=40, font="Poppins-Regular.ttf", color=ARENA, shadow_a=190)]),
         T[10] + 0.2, total, 0.35),
    ]
    mix_and_finish(name, base, total, music.deep_house(total + 1), fx, ambience(plan, total), texts,
                   music_db=-22, fx_db=-27, amb_db=-36)


# =============================================== REEL 04 · REBOBINA (LOOP)
def reel4():
    name = "SURVIVAL_NACHOS_REEL_04"
    plan = [
        dict(clip="8080", t_in=4.00, dur=1.5, speed=1.6),                       # llegas a la mesa
        dict(clip="8078", t_in=0.00, dur=1.0, speed=1.0, z0=1.0, z1=1.1),
        # ◀◀ rebobinado
        dict(clip="8072", t_in=0.00, dur=0.5, speed=4.0, reverse=True),
        dict(clip="8071", t_in=0.00, dur=0.5, speed=1.8, reverse=True),
        dict(clip="8070", t_in=0.90, dur=1.0, speed=2.2, reverse=True),
        dict(clip="8067", t_in=0.00, dur=1.0, speed=1.8, reverse=True),
        dict(clip="8066", t_in=0.10, dur=1.0, speed=4.0, reverse=True),
        dict(clip="8064", t_in=0.50, dur=1.5, speed=4.8, reverse=True),
        dict(clip="8062", t_in=0.00, dur=0.5, speed=2.4, reverse=True),
        # ▶ otra vez, a ritmo
        dict(clip="8064", t_in=0.60, dur=0.5, speed=2.8),
        dict(clip="8066", t_in=1.40, dur=0.5, speed=4.0),
        dict(clip="8067", t_in=0.00, dur=0.5, speed=3.0),
        dict(clip="8070", t_in=1.00, dur=0.5, speed=4.0),
        dict(clip="8072", t_in=0.00, dur=1.0, speed=2.0),
        dict(clip="8073", t_in=0.50, dur=1.0, speed=1.4),
        dict(clip="7960", t_in=0.00, dur=1.0, speed=2.0),
        dict(clip="8080", t_in=1.60, dur=2.5, speed=0.96),                      # termina donde empieza
    ]
    total = layout(plan)
    assert abs(total - 16.0) < 1e-6, total
    base, total = render_plan(plan, name)
    T = [s["at"] for s in plan]
    rw0, rw1, fw0 = T[2], T[9], T[9]

    mus = music.hypnotic(16.0)
    a, z = A.secs(rw0), A.secs(rw1)
    mus[a:z] = mus[a:z][::-1]              # la música también se rebobina
    f = A.secs(0.02)
    for i in (a, z):
        mus[i - f:i + f] *= np.concatenate([np.linspace(1, 0.3, f), np.linspace(0.3, 1, f)])[:, None]

    fx = A.silence(total + 1)
    A.add(fx, A.tape_rewind(rw1 - rw0, 0.5), rw0)
    A.add(fx, A.whoosh(0.35, 1.0, up=True), rw0 - 0.15)
    A.add(fx, A.sprinkle(0.45, 1.0), T[9])
    A.add(fx, A.drizzle(0.45, 1.0), T[10])
    A.add(fx, A.patter(0.45, 20, 1.0), T[11])
    A.add(fx, A.drops([0.05, 0.12, 0.2, 0.26, 0.33, 0.4], 0.9), T[12])
    A.add(fx, A.whoosh(0.35, 0.8, up=False), T[14] - 0.1)
    texts = [
        (txt("r4_hook", [big("¿Cómo llegaron estos nachos a tu mesa?", 430, 80)]), 0.0, rw0, 0.0),
        (txt("r4_rw", [dict(text="◀◀  REBOBINANDO", y=330, size=50, font="DejaVuSans-Bold.ttf", color=BLANCO, box=(0, 0, 0, 140), tracking=2)]), rw0, rw1, 0.0),
        (txt("r4_fw", [dict(text="▶  AHORA SÍ", y=330, size=50, font="DejaVuSans-Bold.ttf", color=BLANCO, box=(0, 0, 0, 140), tracking=2)]), fw0, T[14], 0.0),
        (txt("r4_end", [dict(grad=(0, 850, 170)), big("Nachos de Survival", 430, 86),
                        dict(text="SURVIVAL · BISTRO BAR", y=540, size=38, font="Cinzel.ttf", var="Bold", color=ARENA, tracking=4, shadow_a=200)]),
         T[14] + 0.1, 15.75, 0.2),
    ]
    # sin fundido final: el último fotograma empalma con el primero (loop)
    mix_and_finish(name, base, total, mus, fx, ambience(plan, total), texts, music_db=-21, fx_db=-24, amb_db=-36, fade=False)


if __name__ == "__main__":
    which = sys.argv[1:] or ["1", "2", "3", "4"]
    for w in which:
        {"1": reel1, "2": reel2, "3": reel3, "4": reel4}[w]()
