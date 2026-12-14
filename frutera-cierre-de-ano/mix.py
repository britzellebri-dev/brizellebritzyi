"""Mezcla de audio: voz (Kokoro ef_dora) + pops de pins + campanitas + fondo festivo suave.
Salida: out/mix.wav (48 kHz estéreo). La normalización a -14 LUFS se hace en ffmpeg."""
import json, os
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SR, DUR = 48000, 22.0
N = int(SR * DUR)
rng = np.random.default_rng(3)

def load(p):
    a, sr = sf.read(p, dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    if sr != SR:
        x = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
        a = np.interp(x, np.arange(len(a)), a).astype("float32")
    return a

def place(buf, a, t, g=1.0):
    i = int(t * SR); j = min(N, i + len(a))
    buf[i:j] += a[: j - i] * g

def db(x): return 10 ** (x / 20)

# --- voz ---
VO_AT = {"v1": 0.30, "v2": 4.50, "v3": 12.40, "v4": 17.35, "v5": 19.75}
voice = np.zeros(N, "float32")
for k, t in VO_AT.items():
    a = load(os.path.join(HERE, "vo", k + ".wav"))
    a = a / (np.abs(a).max() + 1e-9) * 0.9
    place(voice, a, t)

# envolvente de voz para ducking
env = np.abs(voice)
win = int(0.25 * SR)
env = np.convolve(env, np.ones(win) / win, "same")
duck = 1 - 0.6 * np.clip(env / (env.max() * 0.25), 0, 1)

# --- pops ---
def pop():
    d = 0.11; t = np.arange(int(d * SR)) / SR
    f = 900 * np.exp(-t * 28) + 380
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 38)
    s[: int(0.003 * SR)] += rng.normal(0, 0.4, int(0.003 * SR))
    return s.astype("float32")

sfx = np.zeros(N, "float32")
T_PINS, STEP, FALL = 3.4, 0.5, 0.28
for i in range(20):
    p = pop() * (1 + 0.05 * (i % 3))
    place(sfx, p, T_PINS + STEP * i + FALL, db(-20))

# --- campanitas al completar ---
def bell(f, d=1.6):
    t = np.arange(int(d * SR)) / SR
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
         + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)
         + 0.25 * np.sin(2 * np.pi * f * 5.40 * t) * np.exp(-t * 9))
    s *= np.minimum(1, t / 0.003)
    return s.astype("float32")

T_DONE = T_PINS + STEP * 19 + FALL
for k, f in enumerate([1046.5, 1318.5, 1568.0, 2093.0]):
    place(sfx, bell(f), T_DONE + 0.07 * k, db(-17))
# brillo (cascabeles)
for k in range(10):
    n = rng.normal(0, 1, int(0.06 * SR)).astype("float32")
    n = np.diff(n, prepend=0) * np.exp(-np.arange(len(n)) / SR * 60)
    place(sfx, n, T_DONE + 0.03 * k, db(-30))

# --- fondo festivo suave (pad + cascabeles a 112 bpm) ---
bed = np.zeros(N, "float32")
t = np.arange(N) / SR
chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
bar = 60 / 112 * 4
for i, ch in enumerate(chords * 4):
    a, b = int(i * bar * SR), int((i + 1) * bar * SR)
    if a >= N: break
    b = min(N, b); tt = t[a:b] - t[a]
    e = np.minimum(1, tt / 0.4) * np.minimum(1, (tt[-1] - tt + 1e-3) / 0.4)
    for f in ch:
        bed[a:b] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) * e * 0.1
beat = 60 / 112
k = 0
while k * beat / 2 < DUR:
    n = rng.normal(0, 1, int(0.07 * SR)).astype("float32")
    n = np.diff(np.diff(n, prepend=0), prepend=0) * np.exp(-np.arange(len(n)) / SR * 45)
    place(bed, n, k * beat / 2, 0.05 if k % 2 else 0.09)
    k += 1
bed *= np.minimum(1, t / 0.8) * np.minimum(1, (DUR - t) / 1.2)
bed = bed / (np.abs(bed).max() + 1e-9)

mix = voice + sfx * (0.55 + 0.45 * duck) + bed * db(-24) * duck
mix = np.tanh(mix * 1.1) / 1.1
st = np.stack([mix, mix], 1)
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
sf.write(os.path.join(HERE, "out/mix.wav"), st, SR)
print("ok", np.abs(mix).max())
