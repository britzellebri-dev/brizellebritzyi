"""Música navideña pop moderna (original, sin voces) + efectos sincronizados.

Uso:  python3 src/audio.py [--sin-voz]   → assets/audio.wav o assets/audio-sin-voz.wav (28,6 s, 48 kHz, estéreo, ≈ -14 LUFS)
120 bpm: 1 tiempo = 0,5 s. La música se corta en el mito (6,15 s) y vuelve cálida en la escena 3.
"""
import numpy as np
import sys
import wave

SIN_VOZ = "--sin-voz" in sys.argv  # pista para grabar tu propia voz encima (CapCut): música más baja, con huecos donde va la voz

SR = 48000
DUR = 28.6
# la animación va más lenta en algunos tramos para dar espacio a la voz (mismo mapa que index.html)
WARP = [(0, 0), (4.0, 4.0), (6.75, 6.1), (7.4, 6.75), (10.35, 8.55), (10.8, 9.0), (15.4, 13.1), (21.0, 17.6),
        (23.15, 19.75), (23.35, 19.95), (25.95, 21.6), (26.2, 21.85), (28.6, 23.6)]
def V(ta):  # tiempo de animación → tiempo del video
    return float(np.interp(ta, [a for _, a in WARP], [v for v, _ in WARP]))
LIMIT = [1e9]
VIDEO_TIME = [False]
N = int(SR * DUR)
rng = np.random.default_rng(11)
L = np.zeros(N); R = np.zeros(N)


def add(sig, t0, gain=1.0, pan=0.0):
    if not VIDEO_TIME[0]: t0 = V(t0)
    i = int(t0 * SR)
    if i >= N or i < 0: return
    sig = sig[: max(0, min(N, int(LIMIT[0] * SR)) - i)]
    L[i:i + len(sig)] += sig * gain * np.sqrt((1 - pan) / 2)
    R[i:i + len(sig)] += sig * gain * np.sqrt((1 + pan) / 2)


def tt(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def noise(d): return rng.standard_normal(int(d * SR))


def onepole(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


def hp(x, a): return x - onepole(x, a)


# ── instrumentos ──────────────────────────────────────────────────────────────
def kick():
    t = tt(.35); f = 48 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 1.1 + hp(noise(.35), .5) * np.exp(-t * 120) * .15


def snare():  # clap + caja
    t = tt(.3); n = hp(noise(.3), .35)
    env = sum(np.exp(-np.maximum(0, t - d) * 60) * (t >= d) for d in (0, .012, .024)) / 2
    return n * (env * .7 + np.exp(-t * 14) * .35) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * .3


def hat(open_=False):
    d = .25 if open_ else .05; t = tt(d)
    return hp(noise(d), .7) * np.exp(-t * (14 if open_ else 80)) * .5


def sleigh(d=.12):
    t = tt(d); n = hp(noise(d), .55)
    jing = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (5300, 6800, 8200, 9600)) * .25
    return (n * .5 + jing) * np.exp(-t * 35)


def bass(m, d):
    t = tt(d); f = hz(m)
    s = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * 2 * f * t) + .12 * np.sign(np.sin(2 * np.pi * f * t))
    return s * np.minimum(1, t * 200) * np.minimum(1, (d - t) * 60) * (.75 + .25 * np.exp(-t * 6))


def bell(m, d=1.6):
    t = tt(d); f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in [(1, 1, 2.6), (2.76, .45, 4.5), (5.4, .22, 8), (8.9, .1, 12)])
    return s * np.minimum(1, t * 700)


def pluck(m, d=.4):
    t = tt(d); f = hz(m)
    s = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 10) + .2 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 18)
    return s * np.exp(-t * 6) * np.minimum(1, t * 400)


def pad(ms, d, bright=1.0):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * hz(m) * t * (1 + .002 * np.sin(2 * np.pi * 4.5 * t + i))) + bright * .25 * np.sin(4 * np.pi * hz(m) * t) for i, m in enumerate(ms))
    return s * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .3) / len(ms)


# ── efectos ───────────────────────────────────────────────────────────────────
def whoosh(d, a0=.02, a1=.3):
    n = noise(d); a = np.linspace(a0, a1, len(n)); y = np.empty_like(n); acc = 0
    for i in range(len(n)): acc += a[i] * (n[i] - acc); y[i] = acc
    return y * np.sin(np.pi * tt(d) / d) ** 2 * 3


def riser(d):
    t = tt(d); f = 300 * 2 ** (t / d * 3)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + whoosh(d, .01, .5) * .5) * (t / d) ** 2


def impact():
    t = tt(1.2); f = 40 + 90 * np.exp(-t * 18)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4) * 1.2 + onepole(noise(1.2), .08) * np.exp(-t * 5) * .8


def pop():
    t = tt(.14); return np.sin(2 * np.pi * (320 + 700 * np.exp(-t * 45)) * t) * np.exp(-t * 32)


def tick():
    t = tt(.03); return np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 200)


def ding(m=88):
    return bell(m, 1.0) * .7 + bell(m + 7, 1.0) * .35


def scratch():  # disco que frena (sin voz)
    t = tt(.55); f = 900 * np.exp(-t * 6) * (1 + .5 * np.sin(2 * np.pi * 9 * t))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .4 + hp(noise(.55), .4) * .3) * np.exp(-t * 3)


def glitch(d=.3):
    t = tt(d); sq = np.sign(np.sin(2 * np.pi * (180 + 1600 * (np.floor(t * 40) % 5)) * t))
    return sq * .3 * (np.floor(t * 60) % 2) + hp(noise(d), .6) * .2


def thud():
    t = tt(.5); f = 60 + 70 * np.exp(-t * 20)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8) + hp(noise(.5), .3) * np.exp(-t * 30) * .3


def shimmer(d=1.2, base=88):
    out = np.zeros(int(d * SR))
    for k, m in enumerate([0, 4, 7, 12, 16, 19, 24]):
        b = bell(base + m - 12, d); i = int(k * .045 * SR); b = b[: len(out) - i]
        out[i:i + len(b)] += b * (.8 - k * .07)
    return out


def blip(m):
    t = tt(.12); return np.sin(2 * np.pi * hz(m) * t) * np.exp(-t * 30) + .3 * np.sin(4 * np.pi * hz(m) * t) * np.exp(-t * 40)


def drum(f0=110):  # tambor (golpe de membrana)
    t = tt(.9); f = f0 + 60 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) + onepole(noise(.9), .15) * np.exp(-t * 25) * .5


# ── música ────────────────────────────────────────────────────────────────────
B = .5
prog_ = [([64, 67, 71], 40), ([60, 64, 67], 36), ([67, 71, 74], 43), ([62, 66, 69], 38)]  # Em C G D
hook = [(0, 76), (.5, 79), (1, 83), (1.75, 81), (2.5, 79), (3, 78), (3.5, 79),
        (4, 76), (4.5, 79), (5, 84), (5.75, 83), (6.5, 81), (7, 79), (7.5, 78)]
CUT = 6.15


def section(t0, t1, drums=True, melody=True, warm=False, gain=1.0):  # en tiempo de video
    LIMIT[0] = t1
    nbar = int(np.ceil((t1 - t0) / (4 * B)))
    for bar in range(nbar):
        tb = t0 + bar * 4 * B
        ch, bn = prog_[bar % 4]
        if warm: ch = [m + 0 for m in ch]
        add(pad(ch + [ch[0] + 12], 4 * B + .1, .6 if warm else 1), tb, .09 * gain)
        for k in range(8):  # bajo en corcheas con salto de octava
            m = bn + (12 if k % 4 == 3 else 0)
            add(bass(m, .22), tb + k * B / 2, .2 * gain, -.05)
        for k in range(8):  # arpegio pluck
            add(pluck(ch[k % 3] + 12, .35), tb + k * B / 2, .07 * gain, .4 * np.sin(k))
        if drums:
            for k in range(4):
                add(kick(), tb + k * B, .5 * gain)
                if k % 2: add(snare(), tb + k * B, .3 * gain, .05)
            for k in range(8): add(hat(k % 2 == 1 and k == 7), tb + k * B / 2 + B / 4 * 0, .12 * gain, .3)
            for k in range(16): add(sleigh(), tb + k * B / 4, (.07 if k % 2 else .11) * gain, -.35)
        if melody and bar % 2 == 0:
            for b, m in hook:
                if tb + b * B < t1: add(bell(m, 1.3), tb + b * B, .15 * gain, .2)


# Escena 1–2 (hasta el corte del mito)
VIDEO_TIME[0] = True
section(0, V(6.12), drums=True)
LIMIT[0] = 1e9
add(riser(.7), V(6.4), .12)
section(V(6.95), V(9.0), drums=False, melody=False, gain=.8)
for k in range(6): add(kick() * .6, V(6.95) + k * B, .35)
section(V(9.0), V(13.1), drums=True, warm=True)
section(V(13.1), V(17.6), drums=True, gain=1.1)
for k in range(22): add(hat(True), V(13.1) + k * B + B / 2, .06, -.3)
section(V(17.6), V(19.95), drums=False, gain=.9)
section(V(19.95), V(21.85), drums=True, gain=1.0)
LIMIT[0] = 1e9
add(pad([64, 67, 71, 76, 79], 2.6, .5), V(21.85), .14)
add(bell(88, 2), V(21.85), .14); add(bell(95, 2), V(21.9), .08)
VIDEO_TIME[0] = False

# ── efectos por escena ─────────────────────────────────────────────────────────
# 1 · gancho
add(impact(), 0.03, .55); add(whoosh(.35, .05, .45), 0.0, .35)
for i in range(6): add(pop(), .05 + i * .06, .14, -.6 + i * .24)          # palabras que entran
add(impact() * .6, .58, .4); add(shimmer(1.0, 91), .6, .16)                # VLOGMAS
add(pop(), .82, .2, .7); add(ding(93), .85, .1, .7)                        # arbolito
add(pop(), .6, .15, -.6)                                                   # regalos
add(ding(86), 1.18, .18, .5)                                               # chip #1
add(riser(.6), 3.0, .25); add(whoosh(.4, .02, .5), 3.25, .35)              # zoom al celular
# 2 · métricas
for k in range(int((5.9 - 3.95) / .06)): add(tick(), 3.95 + k * .06, .06 + .05 * k / 32, np.sin(k))
for n_, t0 in enumerate([4.05, 4.45, 4.85, 5.2, 5.5]): add(ding(84 + n_ * 2), t0, .14, .5 * (-1) ** n_)
add(whoosh(.3, .05, .4), 3.65, .2)
add(scratch(), 6.1, .4); add(glitch(.35), 6.15, .22)                       # el mito se rompe
add(whoosh(.6, .1, .02), 6.3, .25)                                         # los números caen
add(thud(), 6.95, .55); add(impact() * .5, 6.75, .3)                       # cae el letrero
for i in range(13): add(pop() * .5, 6.75 + i * .09, .1, -.5 + (i % 5) * .25)
add(whoosh(.5, .03, .3), 8.55, .25); add(shimmer(1.2, 84), 8.75, .14)       # iris cálido
# 3 · comunidad
for i in range(6): add(pop(), 9.3 + i * .16, .18, -.6 + (i % 2) * 1.2)     # personitas
for i in range(6): add(blip(79 + 2 * i), 10.1 + i * .22, .12, (-1) ** i * .5)  # comentarios
add(shimmer(.9, 91), 9.6, .14)
add(whoosh(.35, .03, .5), 13.05, .35)                                      # barrido
# 4 · cinco seguidores
add(ding(91), 13.55, .22); add(ding(96), 13.62, .12)
add(impact() * .6, 13.55, .35)
for i in range(30): add(pop() * .35, 13.55 + rng.uniform(0, .6), .07, rng.uniform(-.8, .8))  # confeti
for k in range(2): add(thud() * .6, 14.1 + k * .6 + .45, .25)
for i in range(5):
    add(whoosh(.25, .05, .4), 14.35 + i * .32, .14, .6); add(blip(84 + 3 * i), 14.6 + i * .32, .15, .5)
for i in range(30): add(pop() * .3, 15.9 + rng.uniform(0, .6), .06, rng.uniform(-.8, .8))
add(riser(.5), 17.3, .2); add(whoosh(.35, .04, .5), 17.6, .3)
# 5 · mensaje final
add(shimmer(1.4, 88), 17.9, .16)
for i in range(4): add(pop() * .6, 18.15 + i * .09, .12)
add(whoosh(.25, .2, .02), 18.9, .3); add(thud() * .5, 19.1, .3)            # tachado de VIEWS
add(whoosh(.35, .05, .4), 19.75, .2)
for i in range(7): add(pop() * .6, 19.95 + i * .09, .12, -.5 + i * .15)
# logo: tambor «ba-dum» + campanas
add(whoosh(.4, .03, .4), 21.55, .2)
add(drum(120), 21.75, .55); add(drum(95), 21.88, .65)
add(shimmer(1.6, 96), 22.15, .16)

# ── voz en off (Kokoro, vo/*.wav) con la música agachada debajo ───────────────
VO = {"v1": .15, "v2": 3.8, "v3": 7.45, "v4": 10.95, "v5": 15.7, "v6": 21.6, "v7": 23.45, "v8": 26.25}  # tiempo de video
voice = np.zeros(N)
for k, t0 in VO.items():
    with wave.open(f"vo/{k}.wav") as w:
        sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    a = np.interp(np.arange(int(len(a) * SR / sr)) / SR, np.arange(len(a)) / sr, a)
    i = int(t0 * SR); voice[i:i + len(a)] += a[: N - i]
from scipy.ndimage import maximum_filter1d, uniform_filter1d
env = uniform_filter1d(maximum_filter1d(np.abs(voice), int(.12 * SR)), int(.15 * SR))  # envolvente suave
duck = 1 - .6 * np.clip(env / (env.max() * .25), 0, 1)
L *= duck; R *= duck
mus = np.sqrt((np.stack([L, R], 1) ** 2).mean())
vr = np.sqrt((voice[np.abs(voice) > .01] ** 2).mean())
L /= mus; R /= mus
if not SIN_VOZ: L += voice / vr * 1.4; R += voice / vr * 1.4

# ── mezcla ────────────────────────────────────────────────────────────────────
st = np.stack([L, R], 1)
idx = np.arange(N)
st *= np.minimum(1, np.minimum(idx / (.01 * SR), (N - idx) / (.4 * SR)))[:, None]
st *= 10 ** ((-26 if SIN_VOZ else -19) / 20) / np.sqrt((st ** 2).mean())
st = np.tanh(st * 1.15) / np.tanh(1.15)
st = np.clip(st, -.97, .97)
OUT = "assets/audio-sin-voz.wav" if SIN_VOZ else "assets/audio.wav"
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print(OUT, DUR, "s")
