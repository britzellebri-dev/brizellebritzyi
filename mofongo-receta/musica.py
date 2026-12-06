"""Música instrumental original con sabor de plena puertorriqueña (sintetizada, libre de derechos).
Pandero (seguidor + requinto), güiro, bajo y cuatro punteado (Karplus-Strong), 100 BPM.
Uso: python3 musica.py <duracion_s> <salida.wav>
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 48000
BPM = 100
BEAT = 60 / BPM
dur = float(sys.argv[1])
out = sys.argv[2]
N = int((dur + 1.5) * SR)
rng = np.random.default_rng(7)
mix = np.zeros((N, 2))


def bp(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
    return lfilter(b, a, x)


def lp(x, f):
    b, a = butter(2, f / (SR / 2))
    return lfilter(b, a, x)


def put(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    s = sig[: N - i] * gain
    mix[i:i + len(s), 0] += s * (1 - max(pan, 0))
    mix[i:i + len(s), 1] += s * (1 + min(pan, 0))


def drum(f0, f1, decay, length=0.5, noise=0.0):
    n = int(length * SR)
    tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tt / decay)
    if noise:
        s += noise * bp(rng.standard_normal(n), 800, 5000) * np.exp(-tt / 0.03)
    return s


def guiro(length=0.16):
    n = int(length * SR)
    tt = np.arange(n) / SR
    teeth = (np.sin(2 * np.pi * 55 * tt) > 0.2).astype(float)
    s = bp(rng.standard_normal(n), 2500, 8000) * (0.3 + teeth) * np.sin(np.pi * tt / length)
    return s


def pluck(freq, length=1.2, bright=0.5):
    n = int(length * SR)
    p = int(SR / freq)
    buf = rng.uniform(-1, 1, p)
    buf = lp(buf, 2000 + 4000 * bright)
    o = np.zeros(n)
    for i in range(n):
        o[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return o


def bass(freq, length):
    n = int(length * SR)
    tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * tt) + 0.3 * np.sin(4 * np.pi * freq * tt)
    return s * np.minimum(1, tt / 0.01) * np.exp(-tt / 0.35)


seguidor = drum(120, 70, 0.18, noise=0.15)
seguidor_ab = drum(150, 95, 0.05, length=0.2, noise=0.3)
requinto = drum(420, 300, 0.05, length=0.25, noise=0.6)

# progresión en La mayor: A  D  E  A  (un compás por acorde)
notas = {'A': [220.0, 277.18, 329.63, 440.0], 'D': [293.66, 369.99, 440.0, 587.33],
         'E': [329.63, 415.30, 493.88, 659.25]}
raiz = {'A': 110.0, 'D': 73.42, 'E': 82.41}
prog = ['A', 'D', 'E', 'A', 'A', 'D', 'E', 'E']

cache = {}
bars = int(np.ceil(dur / (4 * BEAT))) + 1
for bar in range(bars):
    t0 = bar * 4 * BEAT
    ch = prog[bar % len(prog)]
    intro = bar == 0
    # pandero seguidor: golpe grave en 1 y en el "y" del 2; abierto en 3
    put(seguidor, t0, 0.9)
    put(seguidor, t0 + 1.5 * BEAT, 0.7)
    put(seguidor_ab, t0 + 3 * BEAT, 0.5)
    # requinto: síncopas
    if not intro:
        for b in [0.5, 1.0, 2.5, 3.25, 3.5]:
            put(requinto, t0 + b * BEAT, 0.28 + 0.08 * rng.random(), pan=0.25)
    # güiro en corcheas (largo-corto-corto)
    for b in range(8):
        g = guiro(0.18 if b % 2 == 0 else 0.07)
        put(g, t0 + b * BEAT / 2, 0.22 if b % 2 == 0 else 0.14, pan=-0.35)
    # bajo tumbao
    if not intro:
        put(bass(raiz[ch], 0.6), t0 + 1.5 * BEAT, 0.5)
        put(bass(raiz[ch] * 1.5, 0.6), t0 + 3 * BEAT, 0.45)
    # cuatro: arpegio punteado en corcheas con síncopa
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for k, b in enumerate([0, 0.5, 1, 1.75, 2, 2.5, 3, 3.5]):
        f = notas[ch][pat[k]]
        key = (round(f, 2))
        if key not in cache:
            cache[key] = pluck(f)
        put(cache[key], t0 + b * BEAT, 0.20 if k % 2 == 0 else 0.15, pan=0.15)

mix = mix[: int((dur + 0.8) * SR)]
# final: fundido en los últimos 1,5 s
n = len(mix)
fade = np.ones(n)
fs_ = int(1.5 * SR)
fade[-fs_:] = np.linspace(1, 0, fs_) ** 2
mix *= fade[:, None]
mix /= np.abs(mix).max() + 1e-9
mix *= 0.8
wavfile.write(out, SR, (mix * 32767).astype(np.int16))
print(out, round(n / SR, 2), 's')
