"""Audio original para los reels: música compuesta por código y foley sincronizado.

Todo se sintetiza aquí (sin muestras de terceros), así que es libre de derechos
para uso comercial. Frecuencia de muestreo 48 kHz, mono internamente y estéreo
al exportar (con un poco de anchura en pads y reverb).
"""
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- utilidades
def secs(n):
    return int(round(n * SR))


def silence(d):
    return np.zeros(secs(d))


def env_exp(n, tau):
    t = np.arange(n) / SR
    return np.exp(-t / tau)


def adsr(n, a=0.005, r=0.05):
    e = np.ones(n)
    na, nr = min(secs(a), n), min(secs(r), n)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lp(x, f, order=2):
    sos = signal.butter(order, f, btype="low", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def hp(x, f, order=2):
    sos = signal.butter(order, f, btype="high", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def add(buf, x, t, gain=1.0):
    i = secs(t)
    if i >= len(buf):
        return
    if i < 0:
        x = x[-i:]
        i = 0
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n] * gain


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def norm_rms(x, db):
    return x * 10 ** ((db - rms_db(x)) / 20)


def reverb(x, length=1.6, mix=0.2, damp=4000, seed=1):
    r = np.random.default_rng(seed)
    n = secs(length)
    ir = r.standard_normal(n) * env_exp(n, length / 6)
    ir = lp(ir, damp)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = signal.fftconvolve(x, ir)[: len(x)]
    return x * (1 - mix) + wet * mix


def note(name):
    """'A3' -> Hz"""
    names = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5,
             "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
    p, o = name[:-1], int(name[-1])
    m = names[p] + 12 * (o + 1)
    return 440.0 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------- instrumentos
def kick(level=1.0, tone=50):
    n = secs(0.45)
    t = np.arange(n) / SR
    f = tone + (130 - tone) * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env_exp(n, 0.16)
    click = hp(rng.standard_normal(n), 2500) * env_exp(n, 0.003) * 0.25
    return np.tanh((body + click) * 1.4) * level


def clap(level=1.0):
    n = secs(0.3)
    x = np.zeros(n)
    for k, d in enumerate([0, 0.011, 0.022]):
        b = rng.standard_normal(secs(0.012)) * (0.7 if k < 2 else 1)
        add(x, b, d)
    tail = rng.standard_normal(n) * env_exp(n, 0.07)
    x[secs(0.022):] += tail[: n - secs(0.022)] * 0.8
    return bp(x, 900, 4200) * level * 0.8


def rim(level=1.0):
    n = secs(0.08)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 1750 * t) * 0.6 + np.sin(2 * np.pi * 420 * t)) * env_exp(n, 0.012)
    return x * level * 0.6


def hat(level=1.0, open_=False):
    n = secs(0.25 if open_ else 0.06)
    x = hp(rng.standard_normal(n), 7000, 4) * env_exp(n, 0.08 if open_ else 0.014)
    return x * level * 0.5


def shaker(level=1.0):
    n = secs(0.09)
    e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return bp(rng.standard_normal(n), 4000, 11000) * e * level * 0.35


def bass(f, d, level=1.0):
    n = secs(d)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    x = np.tanh(1.5 * x) * adsr(n, 0.006, min(0.08, d / 3))
    return lp(x, 900) * level * 0.7


def epiano(freqs, d, level=1.0, bright=1.0):
    """Piano eléctrico tipo Rhodes por FM, con trémolo suave."""
    n = secs(d + 0.6)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        idx = bright * 1.8 * np.exp(-t / 0.25)
        x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
        x += 0.18 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.4)
        e = np.exp(-t / 1.4)
        e[secs(d):] *= np.linspace(1, 0, n - secs(d))
        out += x * e
    out *= 1 + 0.08 * np.sin(2 * np.pi * 4.5 * t)
    return out / max(1, len(freqs)) * level * 0.9


def pad(freqs, d, level=1.0, cutoff=2200, attack=0.5):
    n = secs(d)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in freqs:
        for det in (-0.004, 0, 0.0045):
            ff = f * (1 + det)
            ph = rng.uniform(0, 2 * np.pi)
            for h in range(1, 9):
                out += np.sin(2 * np.pi * ff * h * t + ph * h) / h
    out = lp(out, cutoff)
    out *= adsr(n, attack, min(0.6, d / 2))
    return out / (len(freqs) * 6) * level


def pluck(f, d=0.5, level=1.0, damp=0.996):
    """Karplus-Strong: cuerda pulsada natural."""
    n = secs(d)
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    buf = lp(np.concatenate([buf, buf]), 6000)[p:]
    out = np.zeros(n)
    for i in range(n):
        v = buf[i % p]
        out[i] = v
        buf[i % p] = damp * 0.5 * (v + buf[(i + 1) % p])
    return out * adsr(n, 0.001, 0.05) * level * 0.8


def marimba(f, level=1.0):
    n = secs(0.5)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.18) + 0.35 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t / 0.04)
    return x * adsr(n, 0.002, 0.05) * level * 0.8


# ------------------------------------------------------------------- foley
def crunch(d=0.6, density=70, level=1.0):
    """Totopos crujiendo: granos cortos de ruido en banda media-alta."""
    n = secs(d)
    out = np.zeros(n)
    k = max(1, int(density * d))
    for _ in range(k):
        g = secs(rng.uniform(0.003, 0.014))
        gr = rng.standard_normal(g) * env_exp(g, g / SR / 3)
        add(out, gr * rng.uniform(0.3, 1.0), rng.uniform(0, d))
    out = bp(out, 1400, 8500) * 0.8 + bp(out, 380, 1300) * 0.5
    out *= np.sin(np.linspace(0, np.pi, n)) ** 0.4
    return out * level


def sprinkle(d=1.0, level=1.0):
    """Queso rallado cayendo sobre totopos: lluvia fina de micro-granos."""
    n = secs(d)
    out = np.zeros(n)
    for _ in range(int(160 * d)):
        g = secs(rng.uniform(0.002, 0.006))
        gr = rng.standard_normal(g) * env_exp(g, g / SR / 3)
        add(out, gr * rng.uniform(0.1, 0.6), rng.uniform(0, d))
    out = bp(out, 2500, 11000)
    e = np.minimum(1, np.linspace(0, 6, n)) * np.minimum(1, np.linspace(5, 0, n))
    return out * e * level


def drizzle(d=1.2, level=1.0):
    """Botella apretada + hilo de crema: soplo suave y burbujitas."""
    n = secs(d)
    t = np.arange(n) / SR
    pink = signal.lfilter([0.049922035, -0.095993537, 0.050612699, -0.004408786],
                          [1, -2.494956002, 2.017265875, -0.522189400], rng.standard_normal(n))
    flow = bp(pink, 250, 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t) ** 2)
    out = flow * 3
    for _ in range(int(9 * d)):
        m = secs(0.03)
        tt = np.arange(m) / SR
        f0 = rng.uniform(450, 900)
        ch = np.sin(2 * np.pi * (f0 * tt + f0 * 2 * tt ** 2 / 0.03)) * env_exp(m, 0.008)
        add(out, ch * rng.uniform(0.1, 0.3), rng.uniform(0, d))
    e = np.minimum(1, np.linspace(0, 8, n)) * np.minimum(1, np.linspace(6, 0, n))
    return out * e * level


def patter(d=1.0, density=14, level=1.0):
    """Pico de gallo cayendo: golpecitos húmedos y blandos."""
    n = secs(d)
    out = np.zeros(n)
    for _ in range(int(density * d)):
        g = secs(rng.uniform(0.015, 0.04))
        gr = lp(rng.standard_normal(g), rng.uniform(700, 1400)) * env_exp(g, 0.008)
        add(out, gr * rng.uniform(0.4, 1.0), rng.uniform(0, d))
    return hp(out, 120) * level * 1.6


def drops(times, level=1.0):
    """Aceitunas cayendo: 'toc' corto y blando por cada una."""
    d = max(times) + 0.2
    out = silence(d)
    for t0 in times:
        m = secs(0.05)
        tt = np.arange(m) / SR
        f = rng.uniform(650, 1050)
        x = np.sin(2 * np.pi * f * tt) * env_exp(m, 0.009) + lp(rng.standard_normal(m), 2500) * env_exp(m, 0.003) * 0.6
        add(out, x * rng.uniform(0.5, 1.0), t0)
    return out * level


def whoosh(d=0.4, level=1.0, up=True):
    n = secs(d)
    t = np.linspace(0, 1, n)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    hop = 512
    f = (300 + 3500 * (t if up else 1 - t) ** 1.5)
    for i in range(0, n, hop):
        fc = f[i]
        seg = x[max(0, i - 2048): i + hop]
        y = bp(seg, max(80, fc * 0.6), min(20000, fc * 1.6))[-min(hop, n - i):]
        out[i:i + len(y)] = y
    e = np.sin(np.pi * t) ** 2
    return out * e * level * 1.2


def tape_rewind(d=1.0, level=1.0):
    """Rebobinado: chirridos que suben rápido, como cinta en retroceso."""
    n = secs(d)
    t = np.arange(n) / SR
    f = 500 + 1800 * (t / d)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15
    flutter = (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t))
    noise = bp(rng.standard_normal(n), 1500, 7000) * 0.5
    e = np.minimum(1, np.linspace(0, 10, n)) * np.minimum(1, np.linspace(10, 0, n))
    return (tone + noise) * flutter * e * level


def tap(level=1.0):
    """Toque suave para la entrada de un texto."""
    n = secs(0.06)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 1300 * tt) * env_exp(n, 0.01) * level * 0.5


def thud(level=1.0):
    """Plato que se apoya en la mesa."""
    n = secs(0.25)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * 95 * tt) * env_exp(n, 0.05) + lp(rng.standard_normal(n), 900) * env_exp(n, 0.01) * 0.5
    return x * level


# ------------------------------------------------------------- secuenciador
def sequence(bpm, bars, pattern_fn):
    """pattern_fn(buf, beat_len, bar_index) escribe en buf."""
    beat = 60 / bpm
    buf = silence(bars * 4 * beat + 2)
    for b in range(bars):
        pattern_fn(buf, beat, b)
    return buf, beat


def to_stereo(mono, width_src=None, width=0.0):
    L = mono.copy()
    R = mono.copy()
    if width_src is not None and width:
        d = secs(0.012)
        w = np.concatenate([np.zeros(d), width_src[:-d]]) * width
        L += width_src * width
        R += w
    return np.stack([L, R], 1)


def write(path, st):
    st = np.asarray(st, dtype=np.float64)
    peak = np.max(np.abs(st)) + 1e-9
    if peak > 0.98:
        st = st * (0.98 / peak)
    wavfile.write(path, SR, (st * 32767).astype(np.int16))


def read(path):
    sr, x = wavfile.read(path)
    x = x.astype(np.float64) / 32768
    if x.ndim > 1:
        x = x.mean(1)
    if sr != SR:
        x = signal.resample_poly(x, SR, sr)
    return x
