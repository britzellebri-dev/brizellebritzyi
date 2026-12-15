"""Original, royalty-free music beds synthesized from scratch (no samples)."""
import numpy as np, sys, wave
from scipy.signal import butter, lfilter

SR = 48000
rng = np.random.default_rng(7)

def lp(x, f, o=2):
    b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f, o=2):
    b, a = butter(o, f / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, f1, f2):
    b, a = butter(2, [f1 / (SR / 2), f2 / (SR / 2)], 'band'); return lfilter(b, a, x)

def env(n, a, d, s=0.0, r=0.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (s + (1 - s) * np.exp(-t / max(d, 1e-4)))
    return e

def kick(dur=0.35, f0=120, f1=42):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.04)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / 0.12) * 0.9

def snare(dur=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = bp(rng.standard_normal(n), 1200, 7000) * np.exp(-t / 0.06)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
    return 0.5 * nz + 0.35 * tone

def clap(dur=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    e = np.zeros(n)
    for o in (0, 0.011, 0.022):
        i = int(o * SR); e[i:] += np.exp(-(t[: n - i]) / 0.02)
    e += 0.6 * np.exp(-t / 0.12)
    return bp(rng.standard_normal(n), 900, 4000) * e * 0.45

def hat(dur=0.06, open_=False):
    d = 0.25 if open_ else dur
    n = int(d * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000) * np.exp(-t / (0.08 if open_ else 0.015)) * 0.3

def shaker(dur=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    e = np.sin(np.pi * np.minimum(1, t / dur)) ** 2
    return hp(rng.standard_normal(n), 5000) * e * 0.12

def mtof(m): return 440 * 2 ** ((m - 69) / 12)

def keys(m, dur, vel=0.25, bright=2500):
    """Soft electric-piano-ish tone."""
    n = int(dur * SR); t = np.arange(n) / SR; f = mtof(m)
    x = (np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.3))
         + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.4))
    x *= env(n, 0.005, 0.9, 0.25) * np.minimum(1, (n - np.arange(n)) / (0.05 * SR))
    return lp(x, bright) * vel

def pad(m, dur, vel=0.12):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for dt in (-0.07, 0, 0.06):
        f = mtof(m) * 2 ** (dt / 12)
        x += 2 * ((t * f + rng.random()) % 1) - 1
    a = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.6)
    return lp(x, 1400) * a * vel / 3

def bass(m, dur, vel=0.35):
    n = int(dur * SR); t = np.arange(n) / SR; f = mtof(m)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return x * env(n, 0.004, 0.35, 0.5) * np.minimum(1, (n - np.arange(n)) / (0.02 * SR)) * vel

def pluck(m, dur, vel=0.2):
    n = int(dur * SR); t = np.arange(n) / SR; f = mtof(m)
    x = 2 * ((t * f) % 1) - 1
    return lp(x, 3000) * np.exp(-t / 0.12) * vel

def place(buf, x, t, pan=0.0):
    i = int(t * SR)
    if i >= len(buf): return
    x = x[: len(buf) - i]
    buf[i:i + len(x), 0] += x * (1 - max(0, pan))
    buf[i:i + len(x), 1] += x * (1 + min(0, pan))

def tape_wobble(st, depth=0.0015, rate=0.6):
    n = len(st); t = np.arange(n)
    idx = t + depth * SR * np.sin(2 * np.pi * rate * t / SR)
    idx = np.clip(idx, 0, n - 1)
    return np.stack([np.interp(idx, t, st[:, c]) for c in range(2)], 1)

def write(path, st):
    st = st / (np.max(np.abs(st)) + 1e-9) * 0.89
    d = (st * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())

# ---------------- tracks ----------------
def lofi(total, bpm=88):
    """Reel 1: warm lo-fi groove, sits under ASMR."""
    b = 60 / bpm; buf = np.zeros((int(total * SR) + SR, 2))
    prog = [(57, [57, 60, 64, 67]), (53, [53, 57, 60, 64]), (48, [48, 52, 55, 59]), (55, [55, 59, 62, 65])]
    bar = 0; t = 0.0
    while t < total:
        root, ch = prog[bar % 4]
        for m in ch: place(buf, keys(m, 4 * b, 0.11, 1800), t + rng.random() * 0.02, pan=rng.uniform(-.3, .3))
        place(buf, bass(root - 12, 1.5 * b, 0.32), t); place(buf, bass(root - 12, 1.0 * b, 0.25), t + 2.5 * b)
        for k in (0, 2.5): place(buf, kick(0.3, 100, 45) * 0.8, t + k * b)
        for k in (1, 3): place(buf, snare() * 0.55, t + k * b + 0.01)
        for k in range(8): place(buf, hat() * (0.7 if k % 2 else 0.45), t + k * b / 2 + (0.03 if k % 2 else 0), pan=0.2)
        t += 4 * b; bar += 1
    st = tape_wobble(buf)
    st = np.stack([lp(st[:, c], 6000) for c in range(2)], 1)
    st += rng.standard_normal(st.shape) * 0.004  # vinyl hiss
    return st[: int(total * SR)]

def cinematic(total, bpm=72):
    """Reel 2: premium commercial bed — pad swell, pulse, impacts."""
    b = 60 / bpm; buf = np.zeros((int(total * SR) + 2 * SR, 2))
    chords = [[50, 57, 62, 65], [46, 53, 58, 62], [43, 50, 55, 58], [45, 52, 57, 61]]
    t = 0.0; i = 0
    while t < total:
        for m in chords[i % 4]: place(buf, pad(m, 4 * b + 0.8, 0.16), t, pan=rng.uniform(-.4, .4))
        place(buf, bass(chords[i % 4][0] - 12, 4 * b, 0.22), t)
        for k in range(8):
            place(buf, pluck(chords[i % 4][(k * 3) % 4] + 12, 0.4, 0.07 + 0.03 * (k % 2)), t + k * b / 2, pan=0.35 * (-1) ** k)
        if t > 2 * b:
            for k in (0, 2): place(buf, kick(0.5, 90, 38) * 0.75, t + k * b)
            for k in range(4): place(buf, shaker(), t + k * b + b / 2, pan=-0.3)
        t += 4 * b; i += 1
    st = buf
    return st[: int(total * SR)]

def upbeat(total, bpm=120):
    """Reel 3: bouncy house-pop groove, cuts on the beat."""
    b = 60 / bpm; buf = np.zeros((int(total * SR) + SR, 2))
    prog = [(60, [64, 67, 71]), (57, [60, 64, 67]), (53, [57, 60, 64]), (55, [59, 62, 65])]
    t = 0.0; bar = 0
    while t < total:
        root, ch = prog[bar % 4]
        for k in range(4): place(buf, kick(0.3, 130, 48), t + k * b)
        for k in (1, 3): place(buf, clap(), t + k * b)
        for k in range(8): place(buf, hat(open_=(k % 2 == 1)) * (0.6 if k % 2 else 0.35), t + k * b / 2, pan=0.25)
        for k in (0.5, 1.5, 2.5, 3.5):
            for m in ch: place(buf, keys(m, 0.35 * b * 2, 0.09, 3500), t + k * b, pan=rng.uniform(-.3, .3))
        for k, d in ((0, 0.4), (0.75, 0.2), (1.5, 0.4), (2.5, 0.4), (3.25, 0.2), (3.5, 0.4)):
            place(buf, bass(root - 24 + (12 if k in (0.75, 3.25) else 0), d * b * 2, 0.33), t + k * b)
        t += 4 * b; bar += 1
    return buf[: int(total * SR)]

def playful(total, bpm=100, stop_at=None, drop_at=None):
    """Reel 4: quirky pizzicato-style tune; stops for suspense, drops on the reveal."""
    b = 60 / bpm; buf = np.zeros((int(total * SR) + SR, 2))
    mel = [72, 76, 79, 76, 74, 77, 81, 77, 71, 74, 77, 74, 72, 76, 79, 84]
    t = 0.0; k = 0
    while t < total:
        in_stop = stop_at is not None and stop_at <= t < drop_at
        after = drop_at is not None and t >= drop_at
        if not in_stop:
            place(buf, pluck(mel[k % 16], 0.3, 0.16), t, pan=0.2 * (-1) ** k)
            if k % 2 == 0: place(buf, bass([48, 53, 55, 48][(k // 4) % 4] - 12, b * 0.9, 0.3), t)
            if after:
                if k % 2 == 0: place(buf, kick(0.3, 130, 45), t)
                if k % 4 == 2: place(buf, clap(), t)
                place(buf, hat() * 0.4, t + b / 4)
            else:
                if k % 4 == 2: place(buf, snare() * 0.25, t)
        t += b / 2; k += 1
    # tension riser before the drop
    if stop_at is not None:
        n = int((drop_at - stop_at) * SR); tt = np.arange(n) / SR
        f = 200 + 1800 * (tt / tt[-1]) ** 2
        r = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.05 * (tt / tt[-1])
        place(buf, r, stop_at)
        place(buf, kick(0.8, 150, 35) * 1.1, drop_at)
    return buf[: int(total * SR)]

if __name__ == '__main__':
    out = sys.argv[1]
    write(f'{out}/m1.wav', lofi(30))
    write(f'{out}/m2.wav', cinematic(32))
    write(f'{out}/m3.wav', upbeat(30))
    write(f'{out}/m4.wav', playful(30, stop_at=float(sys.argv[2]), drop_at=float(sys.argv[3])))
    print('ok')
