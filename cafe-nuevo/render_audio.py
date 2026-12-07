"""Sound for "Café nuevo" -> WORK/mix.wav (48 kHz stereo, 20 s). numpy only.
    python3 render_audio.py RAW_DIR WORK_DIR
 - Music: an original cozy lo-fi bed at 120 bpm (half-time feel): electric-piano chords, soft bass, brushed drums,
   vinyl crackle. Every cut in the edit lands on this grid. Kept low (it is a bed, not the star).
 - Original sound of each shot (drive-thru / car ambience), high-passed so only the air of the place stays.
   The clips carry no speech and no coffee-making sounds, so there is no ASMR to feature.
 - Effects only on what is seen: soft whooshes on the four light-flash transitions, a shutter click on the two
   photos, a light "pop" as each caption appears, a soft chime on the closing line."""
import os, subprocess, sys
import numpy as np
from edl import SHOTS, TEXTS, FLASHES, SHUTTERS, DUR

RAW, WORK = sys.argv[1], sys.argv[2]
SR = 48000; N = int(DUR * SR); rng = np.random.default_rng(7)
def t_(d): return np.arange(int(d * SR)) / SR
def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[: max(0, len(buf) - i)]
    buf[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414
    buf[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414
def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))
def midi(n): return 440 * 2 ** ((n - 69) / 12)

# ---------------- music ----------------
mus = np.zeros((N, 2)); BEAT = 0.5
def epiano(f, d, v):
    tt = t_(d); env = np.exp(-tt * 0.9) * np.minimum(1, tt / 0.006)
    mod = np.sin(2 * np.pi * f * tt) * 1.2 * np.exp(-tt * 6)
    x = np.sin(2 * np.pi * f * tt + mod) + .25 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 3)
    x *= 1 + .12 * np.sin(2 * np.pi * 4.5 * tt)  # tremolo
    rel = np.minimum(1, (d - tt) / .08)
    return x * env * rel * v
# Fmaj9 - Em7 - Dm9 - Cmaj7, two seconds (four beats) each
CH = [[41, 53, 57, 60, 64, 67], [40, 52, 55, 59, 62, 67], [38, 50, 53, 57, 60, 64], [36, 48, 52, 55, 59, 64]]
for k in range(10):
    t0 = k * 2.0; c = CH[k % 4]
    if t0 >= DUR: break
    add(mus, epiano(midi(c[0]), 2.0, .30), t0, 1, 0)                     # bass
    for j, n in enumerate(c[1:]):                                        # gently strummed chord
        add(mus, epiano(midi(n), 2.2 if k < 9 else 2.6, .085), t0 + .018 * j + (0 if k % 2 == 0 else .25), 1, -.4 + .2 * j)
    for b in (1.0, 1.5):                                                # little melodic answer
        if k % 2 == 1: add(mus, epiano(midi(c[-1] + 12), .45, .05), t0 + b, 1, .3)
# drums: kick on 1, brushed snare on 3 (half-time), soft hats on eighths, from 1.0 s, out at 19.0 s
kick_t = t_(.35); kick = np.sin(2 * np.pi * (48 + 70 * np.exp(-kick_t * 30)) * kick_t) * np.exp(-kick_t * 9)
sn = fft_filter(rng.standard_normal(int(.25 * SR)), 900, 6000) * np.exp(-t_(.25) * 14)
hh = fft_filter(rng.standard_normal(int(.06 * SR)), 6000) * np.exp(-t_(.06) * 60)
t = 1.0; i = 0
while t < 19.0:
    if i % 4 == 0: add(mus, kick, t, .55)
    if i % 4 == 2: add(mus, sn, t, .14, .1)
    add(mus, hh, t, .05 if i % 2 == 0 else .03, .35); add(mus, hh, t + .25, .025, .35)
    t += BEAT; i += 1
# vinyl crackle
cr = np.zeros(N); idx = rng.integers(0, N, 420); cr[idx] = rng.uniform(-1, 1, 420)
cr = fft_filter(cr, 1500, 9000) * .15 + fft_filter(rng.standard_normal(N), 200, 3000) * .006
mus[:, 0] += cr; mus[:, 1] += np.roll(cr, 301)
mus[:, 0] = fft_filter(mus[:, 0], 40, 9000); mus[:, 1] = fft_filter(mus[:, 1], 40, 9000)
fade = np.ones(N); fade[: int(.3 * SR)] = np.linspace(0, 1, int(.3 * SR)); tail = int(1.4 * SR)
fade[-tail:] = np.linspace(1, 0, tail) ** 1.5; mus *= fade[:, None]

# ---------------- original ambience per shot ----------------
amb = np.zeros((N, 2)); t = 0.0
for (sid, src, a, b, d, *_r, g) in SHOTS:
    if g > 0 and src.endswith(".MOV"):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", f"{RAW}/{src}",
                              "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).astype(float)
        n = int(d * SR)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x) if len(x) > 1 else np.zeros(n)
        x = fft_filter(x, 220, 7000); x /= (np.sqrt(np.mean(x ** 2)) + 1e-9)
        env = np.minimum(1, np.minimum(t_(d) / .04, (d - t_(d)) / .04))
        add(amb, x * env * .02 * g / .3, t)
    t += d

# ---------------- effects ----------------
fx = np.zeros((N, 2))
for tf in FLASHES:  # whoosh that peaks on the cut
    d = .55; tt = t_(d); env = np.exp(-((tt - .42) / .14) ** 2)
    w = rng.standard_normal(len(tt)); out = np.zeros_like(w)
    for s in range(0, len(w), 1200):  # sweeping band
        c = 600 + 3800 * (s / len(w)); seg = w[s:s + 1200]
        out[s:s + 1200] = fft_filter(seg, c * .6, c * 1.6)
    add(fx, out * env * .16, tf - .42, 1, -.3)
for ts in SHUTTERS:  # soft shutter: two clicks
    for k, dt in enumerate((0, .07)):
        c = fft_filter(rng.standard_normal(int(.03 * SR)), 1500, 8000) * np.exp(-t_(.03) * 160)
        add(fx, c, ts - .02 + dt, .22 if k == 0 else .14, .15)
for (a, *_r) in TEXTS:  # caption pop
    d = .09; tt = t_(d); f = 520 * (1 + 1.2 * tt / d)
    add(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / .025) * .06, a, 1, .1)
for j, n in enumerate([88, 91, 95, 100]):  # closing chime
    tt = t_(1.4); add(fx, np.sin(2 * np.pi * midi(n) * tt) * np.exp(-tt * 3) * .035, 17.35 + .09 * j, 1, -.3 + .2 * j)

# ---------------- mix ----------------
mix = mus * .55 + amb + fx
peak = np.max(np.abs(mix)); mix = mix / peak * .89
np.save(f"{WORK}/mix.npy", mix)
pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes()
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), f"{WORK}/mix.wav"], input=pcm, check=True)
print("audio done")
