"""Música instrumental original + efectos, sincronizados con la animación (sin voces).
Gancho de Britzy (0–3.2 s) y luego el resto, desplazado 2.25 s (OFF).

Uso:  python3 src/audio.py   → assets/audio.wav (8 s, 48 kHz, estéreo)
4 compases a 120 bpm = 2 s por compás = una escena por compás.
"""
import numpy as np
import wave

SR = 48000
DUR = 10.25
OFF = 2.25  # lo que antes empezaba en 0 s ahora empieza tras el gancho
N = int(SR * DUR)
rng = np.random.default_rng(3)
L = np.zeros(N); R = np.zeros(N)


def add(sig, t0, gain=1.0, pan=0.0):
    i = int((t0 + OFF) * SR)
    if i >= N: return
    sig = sig[: N - i]
    L[i:i + len(sig)] += sig * gain * np.sqrt((1 - pan) / 2)
    R[i:i + len(sig)] += sig * gain * np.sqrt((1 + pan) / 2)


def tt(d): return np.arange(int(d * SR)) / SR
def hz(m): return 440 * 2 ** ((m - 69) / 12)


def lowpass(x, a):  # filtro de un polo
    y = np.zeros_like(x); acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc); y[i] = acc
    return y


def celesta(m, d=1.2):  # cajita de música
    t = tt(d); f = hz(m)
    s = np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + .2 * np.sin(2 * np.pi * 4.01 * f * t) * np.exp(-t * 12)
    return s * np.exp(-t * 3.2) * np.minimum(1, t * 400)


def bell(m, d=2.5):  # campanita (parciales inarmónicos)
    t = tt(d); f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in [(1, 1, 2.2), (2.76, .5, 4), (5.4, .25, 7), (8.9, .12, 10)])
    return s * np.minimum(1, t * 600)


def pluck(m, d=.6):  # pizzicato
    t = tt(d); f = hz(m)
    s = np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t)
    return s * np.exp(-t * 7) * np.minimum(1, t * 300)


def pad(ms, d):  # cuerdas suaves
    t = tt(d)
    s = sum(np.sin(2 * np.pi * hz(m) * t * (1 + .0015 * np.sin(2 * np.pi * 5 * t + i))) for i, m in enumerate(ms))
    env = np.minimum(1, t / .35) * np.minimum(1, (d - t) / .4)
    return s * env / len(ms)


def noise(d): return rng.standard_normal(int(d * SR))


def shaker(d=.09):  # cascabel de trineo
    t = tt(d); n = noise(d) - lowpass(noise(d), .25)
    jing = sum(np.sin(2 * np.pi * f * t) for f in (5200, 6900, 8300)) * .3
    return (n * .6 + jing) * np.exp(-t * 45)


# ── música ────────────────────────────────────────────────────────────────────
BEAT = .5
chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]  # C  Am  F  G
bass = [36, 33, 29, 31]
melody = [  # (tiempo en beats, nota)
    (0, 76), (1, 79), (1.5, 77), (2, 76), (3, 72),
    (4, 74), (5, 76), (5.5, 72), (6, 69), (7, 72),
    (8, 77), (9, 76), (9.5, 74), (10, 72), (11, 69),
    (12, 71), (12.5, 74), (13, 79), (13.5, 77), (14, 76), (14.5, 74), (15, 84),
]
for b, m in melody:
    add(celesta(m, 1.6), b * BEAT, .22, pan=.15 * np.sin(b))
for bar in range(4):
    t0 = bar * 2
    add(pad(chords[bar], 2.05), t0, .10)
    for k in range(4):
        add(pluck(bass[bar] + (12 if k % 2 else 0) + 12, .5), t0 + k * BEAT, .16, pan=-.2)
for k in range(32):  # cascabeles en corcheas
    t0 = k * .25
    add(shaker(), t0, .05 if k % 2 else .09, pan=.35)
add(pad([60, 64, 67, 72], 1.2), 6.8, .12)  # acorde final que queda sonando
add(celesta(72, 1.8), 7.5, .2); add(celesta(84, 1.8), 7.5, .12)

# ── efectos ───────────────────────────────────────────────────────────────────
def paper(d, density=260):  # papel que se arruga / desenvuelve
    out = np.zeros(int(d * SR))
    for _ in range(int(d * density)):
        i = rng.integers(0, len(out) - 900); n = int(rng.integers(150, 900))
        g = rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 4)) * rng.uniform(.2, 1)
        out[i:i + n] += g
    return out - lowpass(out, .08)


def whoosh(d, f0=.02, f1=.25):
    n = noise(d); t = tt(d); env = np.sin(np.pi * t / d) ** 2
    a = np.linspace(f0, f1, len(t)) if f1 > f0 else np.linspace(f0, f1, len(t))
    y = np.zeros_like(n); acc = 0
    for i in range(len(n)):
        acc += a[i] * (n[i] - acc); y[i] = acc
    return y * env * 3


def shimmer(d=1.4, base=84):  # magia: arpegio de campanitas que sube
    out = np.zeros(int(d * SR))
    for k, m in enumerate([0, 4, 7, 12, 16, 19, 24, 28]):
        b = bell(base + m - 12, d)[: len(out) - int(k * .05 * SR)]
        i = int(k * .05 * SR); out[i:i + len(b)] += b * (.8 - k * .06)
    return out


def tink(m): return bell(m, 1.0) * .6
def pop(): t = tt(.15); return np.sin(2 * np.pi * (300 + 600 * np.exp(-t * 40)) * t) * np.exp(-t * 30)
def thump(): t = tt(.25); return np.sin(2 * np.pi * (90 + 80 * np.exp(-t * 30)) * t) * np.exp(-t * 18) + paper(.25, 120) * .2


# escena 1 · el regalo en sus manos
add(paper(.35, 330), .95, .22, pan=-.1)         # el regalo tiembla en sus manos
add(paper(.25, 600), 1.2, .32)                  # se rasga
add(pop(), 1.25, .35)
add(shimmer(), 1.25, .3)
add(bell(91, 2), 1.27, .18, .3)
add(whoosh(.55, .01, .3), 1.55, .22)           # zambullida en el regalo
# escena 2 · la magia
add(tink(88), 2.45, .25, .5); add(tink(84), 2.55, .22, -.6); add(tink(91), 2.68, .2, .1)
add(whoosh(1.2, .03, .12), 2.25, .28, pan=-.4)  # la carta vuela
add(paper(1.0, 90), 2.3, .1)
add(whoosh(1.5, .015, .05), 2.5, .3, pan=.5)    # el carrito pasa
add(whoosh(.45, .02, .4), 3.75, .35)            # barrido
# escena 3 · el árbol
add(bell(79, 2), 4.3, .16, -.6)                 # campana que baja
sc = paper(1.15, 140) * (1 + .5 * np.sin(2 * np.pi * 9 * tt(1.15)))
add(sc, 4.12, .15)                              # pincel dibujando
add(pop(), 4.5, .2, .6); add(pop(), 4.9, .25, -.4); add(pop(), 5.05, .25, .5)
add(shimmer(.9, 91), 5.25, .2)                  # la estrella
add(whoosh(.55, .02, .2), 5.75, .25)            # la hoja de papel sube
# escena 4 · Britzy y el título
for k in range(4): add(thump() * .4, 6.15 + k * .24, .25, pan=-.5 + k * .2)
for i, m in enumerate([79, 81, 83, 84, 86, 88, 91]):
    add(tink(m), 6.5 + i * .065, .13, pan=-.6 + i * .2)
add(shimmer(1.4, 96), 7.35, .2)
add(bell(96, 1.5), 7.15, .1, -.4)


# ── GANCHO · Britzy (tiempos reales, sin desplazar) ──────────────────────────
OFF = 0.0
def smack():  # besito de labios (chasquido + pop), sin voz
    t = tt(.12); n = noise(.12); n = n - lowpass(n, .3)
    return n * np.exp(-t * 60) * .8 + np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t * 35) * .6
def swish(d=.16):
    return whoosh(d, .05, .35)
def fall(d=.42):  # silbido que baja mientras el regalo cae
    t = tt(d); f = 1800 * np.exp(-t * 2.4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2 * .5
# pasitos al caminar
for k in range(3): add(thump() * .5, .2 + k * .4, .24, pan=-.5 + k * .3)
# saludo: «swish» de la manita en cada vaivén + campanita de hola
for k in range(4): add(swish(), 1.08 + k * .2, .1, pan=.5)
for tt0 in (1.0, 1.56): add(pop() * .7, tt0, .22); add(tink(98), tt0 + .02, .1, .3)  # cambio de pose
add(bell(88, 1.4), 1.05, .14, .4); add(bell(92, 1.2), 1.15, .1, .5)
# parpadeo: tic suave
add(pop() * .4, .52, .12)
# guiño: destello mágico
add(shimmer(.8, 96), 1.64, .2, .5); add(tink(100), 1.68, .16, .6)
# beso: mano a la boca, besito y el corazón que sale volando
add(swish(.25), 1.92, .1, .2)
add(smack(), 2.4, .5, .1)
add(pop(), 2.46, .3, .3); add(whoosh(.5, .03, .3), 2.46, .18, .6)
for i, m in enumerate([84, 88, 91, 96]): add(tink(m), 2.5 + i * .06, .12, pan=.2 + i * .15)
# el regalo cae del cielo y lo atrapa
add(fall(), 2.62, .22); add(thump(), 3.03, .5); add(pop(), 3.04, .25); add(bell(84, 1.6), 3.05, .12)
# música de entrada (mismo pulso de 120 bpm, enlaza con la música del resto)
for k in range(9):
    add(shaker(), .25 + k * .25 - .25, .05 if k % 2 else .09, pan=.35)
for k, m in enumerate([48, 55, 48, 55]):
    add(pluck(m, .5), .25 + k * .5, .14, pan=-.2)
add(pad([60, 64, 67], 2.3), 0.0, .07)
for b, m in [(0, 72), (.5, 76), (1, 79), (1.5, 84), (2, 79), (2.5, 76), (3, 74), (3.5, 71)]:
    add(celesta(m, 1.2), .25 + b * .5, .12, pan=.15)

# ── mezcla ────────────────────────────────────────────────────────────────────
st = np.stack([L, R], 1)
fade = np.minimum(1, np.minimum(np.arange(N) / (.03 * SR), (N - np.arange(N)) / (.35 * SR)))
st *= fade[:, None]
rms = np.sqrt((st ** 2).mean())
st *= 10 ** (-20 / 20) / rms          # ≈ -14 LUFS (nivel de Reels / TikTok)
st = np.tanh(st * 1.1) / np.tanh(1.1)  # limitador suave
st = np.clip(st, -.97, .97)
with wave.open("assets/audio.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("audio.wav", DUR, "s")
