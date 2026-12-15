"""Música original sintetizada para cada Reel (libre de derechos; se genera con código).

Cada estilo devuelve un np.array estéreo float32 a 48 kHz.
"""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, "low", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def adsr(n, a=0.005, d=0.1, s=0.6, r=0.1, hold=None):
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    hold = n - a - d - r if hold is None else int(hold * SR)
    hold = max(0, hold)
    env = np.concatenate([np.linspace(0, 1, max(1, a)), np.linspace(1, s, max(1, d)), np.full(hold, s), np.linspace(s, 0, max(1, r))])
    if len(env) < n:
        env = np.pad(env, (0, n - len(env)))
    return env[:n]


# ------------------------------------------------------------ instrumentos ---
def kick(d=0.45, f0=150, f1=45, punch=1.0):
    t = t_(d)
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 7) * punch
    x[:200] += rng.normal(0, 0.3, 200) * np.linspace(1, 0, 200)
    return x


def snare(d=0.25, tone=190, noise=0.8):
    t = t_(d)
    n = hp(rng.normal(0, 1, len(t)), 1500) * np.exp(-t * 18) * noise
    b = np.sin(2 * np.pi * tone * t) * np.exp(-t * 25) * 0.6
    return n + b


def clap(d=0.25):
    t = t_(d)
    n = bp(rng.normal(0, 1, len(t)), 900, 4000)
    env = np.zeros_like(t)
    for k, o in enumerate([0, 0.011, 0.022]):
        i = int(o * SR)
        env[i:] += np.exp(-(t[i:] - o) * (60 if k < 2 else 14)) * (0.7 if k < 2 else 1.0)
    return n * env * 0.8


def hat(d=0.06, open_=False):
    d = 0.25 if open_ else d
    t = t_(d)
    n = hp(rng.normal(0, 1, len(t)), 7000) * np.exp(-t * (12 if open_ else 70))
    return n * 0.35


def shaker(d=0.09):
    t = t_(d)
    n = bp(rng.normal(0, 1, len(t)), 4000, 11000)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return n * env * 0.22


def pluck(f, d=0.5, bright=0.5):
    """Karplus-Strong simple: cuerdas pulsadas / marimba."""
    n = int(d * SR)
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    k = 0.5 + 0.49 * bright
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = k * buf[i % p] + (1 - k) * buf[(i + 1) % p]
        buf[i % p] *= 0.996
    return out * adsr(n, 0.002, 0.05, 0.8, 0.05)


def marimba(f, d=0.45):
    t = t_(d)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)
    x += 0.15 * np.sin(2 * np.pi * f * 10 * t) * np.exp(-t * 60)
    return x * 0.7


def steel(f, d=0.6):
    t = t_(d)
    parts = [(1, 1), (2.0, 0.45), (3.01, 0.25), (4.02, 0.15), (5.4, 0.08)]
    x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * (5 + 3 * m)) for m, a in parts)
    return x * 0.5 * adsr(len(t), 0.004, 0.05, 1, 0.05)


def piano(f, d=1.6, vel=0.8):
    t = t_(d)
    parts = [(1, 1.0), (2, 0.5), (3, 0.28), (4, 0.16), (5, 0.1), (6, 0.06)]
    x = sum(a * np.sin(2 * np.pi * f * m * t * (1 + 0.0004 * m * m)) * np.exp(-t * (1.2 + 0.9 * m)) for m, a in parts)
    x *= adsr(len(t), 0.003, 0.1, 1, 0.15)
    return x * 0.35 * vel


def saw(f, t):
    return 2 * ((f * t) % 1) - 1


def pad(freqs, d, cutoff=1800, detune=0.004, attack=0.6, release=0.8):
    t = t_(d)
    x = np.zeros_like(t)
    for f in freqs:
        for dt in (-detune, 0, detune):
            x += saw(f * (1 + dt), t + rng.uniform(0, 1))
    x = lp(x / (3 * len(freqs)), cutoff, 2)
    return x * adsr(len(t), attack, 0.2, 0.9, release)


def bass(f, d, cutoff=500, kind="sine"):
    t = t_(d)
    if kind == "sine":
        x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    else:
        x = lp(saw(f, t), cutoff)
    return x * adsr(len(t), 0.005, 0.08, 0.85, 0.06)


def sub808(f, d):
    t = t_(d)
    x = np.sin(2 * np.pi * f * t + 2 * np.exp(-t * 30))
    return np.tanh(x * 1.6) * np.exp(-t * 1.6) * 0.9


def drone(f, d):
    t = t_(d)
    x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t + 0.5) + 0.3 * np.sin(2 * np.pi * f * 2.01 * t)
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.18 * t)
    return lp(x * lfo, 900) * 0.35


def tick(d=0.04):
    t = t_(d)
    return bp(rng.normal(0, 1, len(t)), 2500, 6000) * np.exp(-t * 120) * 0.7


def heartbeat():
    a = kick(0.3, 90, 40, 0.9)
    b = kick(0.3, 80, 38, 0.6)
    out = np.zeros(int(0.6 * SR))
    out[:len(a)] += a
    i = int(0.22 * SR)
    out[i:i + len(b)] += b[:len(out) - i]
    return lp(out, 300)


def riser(d=1.5):
    t = t_(d)
    f = 200 * (8 ** (t / d))
    n = rng.normal(0, 1, len(t))
    x = bp(n, 300, 9000) * (t / d) ** 2 * 0.4
    x += np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d) ** 3 * 0.15
    return x


def whoosh(d=0.5):
    t = t_(d)
    n = rng.normal(0, 1, len(t))
    env = np.sin(np.pi * t / d) ** 2
    x = np.zeros_like(n)
    seg = 8
    L = len(n) // seg
    for k in range(seg):
        fc = 300 + 5000 * np.sin(np.pi * (k + 0.5) / seg)
        s = slice(k * L, (k + 1) * L if k < seg - 1 else len(n))
        x[s] = bp(n[s], fc * 0.6, min(fc * 1.6, 20000))
    return x * env * 0.5


def impact(d=1.2):
    t = t_(d)
    x = kick(d, 120, 32, 1.2)[:len(t)]
    x += lp(rng.normal(0, 1, len(t)), 2500) * np.exp(-t * 6) * 0.3
    return x


def cash():
    """Caja registradora: dos campanitas + mecanismo."""
    t = t_(0.9)
    bell = lambda f: (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 4)
    x = 0.5 * bell(2093) + 0.4 * bell(2637)
    mech = bp(rng.normal(0, 1, len(t)), 1500, 6000) * np.exp(-t * 40) * 0.5
    i = int(0.08 * SR)
    out = np.zeros(len(t))
    out[:] += mech
    out[i:] += x[:len(t) - i]
    return out * 0.6


def typewriter():
    t = t_(0.08)
    return (bp(rng.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t * 90) + 0.3 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 60)) * 0.8


def ding():
    t = t_(1.2)
    return (np.sin(2 * np.pi * 1760 * t) + 0.3 * np.sin(2 * np.pi * 4400 * t)) * np.exp(-t * 3.5) * 0.4


def pop():
    t = t_(0.12)
    f = 900 * np.exp(-t * 25) + 300
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * 0.7


def stereo(x, pan=0.0, width=0.0):
    l = x * np.sqrt(0.5 * (1 - pan))
    r = x * np.sqrt(0.5 * (1 + pan))
    if width:
        d = int(width * 0.012 * SR)
        r = np.concatenate([np.zeros(d), r[:-d]]) if d else r
    return np.stack([l, r], 1).astype(np.float32)


def put(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    e = min(len(buf), i + len(x))
    buf[i:e] += x[:e - i] * g


def reverb(x, size=0.35, mix=0.25):
    """Reverb barata con varias líneas de retardo."""
    out = x.copy()
    for d, g in [(0.029, 0.5), (0.037, 0.45), (0.041, 0.42), (0.053, 0.38), (0.067, 0.33), (0.083, 0.28)]:
        k = int(d * SR * (1 + size))
        y = np.zeros_like(x)
        y[k:] = x[:-k] * g
        for _ in range(3):
            y[k:] += y[:-k] * g * 0.55
        out += lp(y, 5000) * mix / 3
    return out


# ------------------------------------------------------------ estilos ---
def style_interrogatorio(length):
    """Suspenso: dron grave, latidos, tic-tac de reloj y golpes."""
    n = int(length * SR) + SR
    L, R = np.zeros(n), np.zeros(n)
    m = np.zeros(n)
    put(m, drone(midi(33), length + 0.5), 0, 0.9)
    put(m, drone(midi(40), length + 0.5) * 0.5, 0, 0.6)
    bpm = 70
    beat = 60 / bpm
    t = 0.0
    while t < length:
        put(m, heartbeat(), t, 0.9)
        t += beat * 2
    t = 0.0
    while t < length:
        put(m, tick(), t, 0.25)
        t += beat / 2
    # piano grave con notas sueltas
    notes = [45, 48, 44, 45, 52, 51]
    for k, nt in enumerate(notes * 8):
        tt = 0.5 + k * beat * 4
        if tt < length - 1:
            put(m, piano(midi(nt), 3.0, 0.7), tt, 0.7)
    m = reverb(m, 0.6, 0.4)
    return stereo(m * 0.8, 0, 0.6)


def style_mesa(length, bpm=112):
    """Juguetón y ligero: marimba, palmas, bajo saltarín."""
    n = int(length * SR) + SR
    m = np.zeros(n)
    beat = 60 / bpm
    prog = [(60, [60, 64, 67]), (57, [57, 60, 64]), (65, [65, 69, 72]), (67, [67, 71, 74])]
    mel = [72, 76, 79, 76, 74, 72, 69, 72, 77, 76, 74, 72, 74, 71, 67, 71]
    bar = 0
    t = 0.0
    while t < length:
        root, chord = prog[bar % 4]
        for b in range(4):
            tb = t + b * beat
            put(m, kick(0.3, 120, 50, 0.7), tb, 0.55 if b in (0, 2) else 0.0)
            if b in (1, 3):
                put(m, clap(), tb, 0.35)
            put(m, shaker(), tb + beat / 2, 0.5)
            put(m, shaker(), tb + beat * 0.75, 0.3)
            put(m, bass(midi(root - 24), beat * 0.45), tb, 0.45)
            put(m, bass(midi(root - 12), beat * 0.2), tb + beat * 0.5, 0.25)
        for k in range(8):
            nt = mel[(bar * 8 + k) % len(mel)] if (k % 2 == 0 or bar % 2) else None
            if nt:
                put(m, marimba(midi(nt)), t + k * beat / 2, 0.45)
        for c in chord:
            put(m, marimba(midi(c - 12), 0.3), t, 0.18)
            put(m, marimba(midi(c - 12), 0.3), t + 2.5 * beat, 0.14)
        t += 4 * beat
        bar += 1
    return stereo(reverb(m, 0.3, 0.2) * 0.8, 0, 0.4)


def style_cinematico(length, bpm=72):
    """Elegante y emotivo: piano, colchón cálido y crescendo con percusión al final."""
    n = int(length * SR) + SR
    m = np.zeros(n)
    beat = 60 / bpm
    prog = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]  # D - Bm - G - A
    arp = [0, 2, 3, 2, 1, 2, 3, 2]
    bar = 0
    t = 0.0
    while t < length:
        ch = prog[bar % 4]
        put(m, pad([midi(c) for c in ch], 4 * beat + 1.0, 1400, attack=1.0, release=1.2), t, 0.35)
        put(m, piano(midi(ch[0] - 12), 4 * beat, 0.8), t, 0.6)
        for k in range(8):
            put(m, piano(midi(ch[arp[k]] + 12), 2.0, 0.55 + 0.1 * (k == 0)), t + k * beat / 2, 0.5)
        if t > length * 0.45:
            put(m, kick(0.6, 90, 40, 0.8), t, 0.35)
            put(m, kick(0.6, 90, 40, 0.8), t + 2 * beat, 0.25)
        if t > length * 0.6:
            for k in range(8):
                put(m, hat(), t + k * beat / 2, 0.12)
        t += 4 * beat
        bar += 1
    m = reverb(m, 0.8, 0.5)
    return stereo(m * 0.8, 0, 0.8)


def style_dia(length, bpm=118, night_from=None):
    """Tropical house: bombo cuatro por cuatro, steel pan, bajo cálido; de noche entra más bajo."""
    n = int(length * SR) + SR
    m = np.zeros(n)
    beat = 60 / bpm
    prog = [(57, [69, 72, 76]), (53, [65, 69, 72]), (60, [67, 72, 76]), (55, [67, 71, 74])]  # Am F C G
    mel = [76, 74, 72, 74, 76, 79, 76, 74]
    bar = 0
    t = 0.0
    night_from = night_from if night_from is not None else length * 0.7
    while t < length:
        root, chord = prog[bar % 4]
        night = t >= night_from
        intro = t < 4 * beat
        for b in range(4):
            tb = t + b * beat
            if not intro:
                put(m, kick(0.35, 130, 48, 0.9), tb, 0.55)
            put(m, hat(), tb + beat / 2, 0.3)
            put(m, shaker(), tb + beat * 0.25, 0.25)
            if b in (1, 3) and not intro:
                put(m, clap(), tb, 0.22)
            put(m, bass(midi(root - 24), beat * 0.4, kind="saw" if night else "sine", cutoff=420), tb + beat / 2, 0.4 if night else 0.3)
        put(m, pad([midi(c - 12) for c in chord], 4 * beat + 0.4, 1800 if night else 1200), t, 0.22)
        for k, o in enumerate([0, 0.75, 1.5, 2.5, 3.0]):
            nt = chord[k % 3] if not night else mel[(bar + k) % len(mel)]
            put(m, steel(midi(nt)), t + o * beat, 0.32)
        t += 4 * beat
        bar += 1
    return stereo(reverb(m, 0.4, 0.25) * 0.8, 0, 0.5)


def style_dembow(length, bpm=96):
    """Reggaetón/dembow alegre: bombo, caja tresillo, 808, stabs."""
    n = int(length * SR) + SR
    m = np.zeros(n)
    beat = 60 / bpm
    prog = [(57, [69, 72, 76]), (53, [65, 69, 72]), (60, [67, 72, 76]), (55, [67, 71, 74])]
    bar = 0
    t = 0.0
    while t < length:
        root, chord = prog[bar % 4]
        for b in range(4):
            tb = t + b * beat
            put(m, kick(0.35, 140, 45, 1.0), tb, 0.6)
            put(m, snare(0.18, 220, 0.7), tb + beat * 0.75, 0.32)
            put(m, snare(0.18, 220, 0.7), tb + beat * 1.5 if b in (1, 3) else tb + beat * 0.5 + 99, 0.0)
            if b % 2 == 1:
                put(m, snare(0.2, 210, 0.8), tb, 0.38)
            put(m, hat(), tb + beat / 2, 0.22)
            put(m, hat(), tb, 0.12)
        put(m, sub808(midi(root - 24), 4 * beat), t, 0.45)
        for o in [0, 1.5, 2.5, 3.5]:
            for c in chord:
                put(m, pluck(midi(c), 0.35, 0.7), t + o * beat, 0.12)
        t += 4 * beat
        bar += 1
    return stereo(reverb(m, 0.2, 0.12) * 0.8, 0, 0.3)
