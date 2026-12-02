# Instrumental elegante y minimalista (piano en arpegios, pad y pulso suave), 100 BPM, La menor. Sintetizado (sin licencias).
import numpy as np, wave, sys
SR = 48000
BPM = 100
BEAT = 60 / BPM
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 22.8
OUT = sys.argv[2] if len(sys.argv) > 2 else "music.wav"
N = int(SR * (DUR + 1.0))
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s; y[i] = s
    return y

def add(buf, t, sig, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += sig[: j - i] * g

def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 48 + 90 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7.5)

def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); t = np.arange(n) / SR
    w = rng.standard_normal(n); w = w - lp(w, 7000)
    return w * np.exp(-t * (18 if open_ else 70))

def rim():
    n = int(0.12 * SR); t = np.arange(n) / SR
    w = rng.standard_normal(n); w = lp(w, 3500) - lp(w, 900)
    return (w * 2.2 + 0.4 * np.sin(2 * np.pi * 820 * t)) * np.exp(-t * 38)

def note(freq, dur, kind="pad"):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "pad":
        s = sum(np.sin(2 * np.pi * freq * k * t + d) / k for k, d in [(1, 0), (2, .3), (3, .7), (4, 1.1)])
        s += 0.5 * np.sin(2 * np.pi * freq * 1.004 * t)
        env = np.minimum(1, t / 0.6) * np.minimum(1, (dur - t) / 0.5)
        return lp(s, 1400) * env
    if kind == "bass":
        s = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)
        return s * np.minimum(1, t / 0.01) * np.exp(-t * 1.6)
    if kind == "piano":
        s = sum(np.sin(2 * np.pi * freq * k * t) * a for k, a in [(1, 1), (2, .35), (3, .12), (4, .05)])
        return s * np.minimum(1, t / 0.004) * np.exp(-t * 2.8)
    if kind == "pluck":
        s = np.sign(np.sin(2 * np.pi * freq * t)) * 0.4 + np.sin(2 * np.pi * freq * t)
        return lp(s, 2200) * np.exp(-t * 6)

mid = lambda m: 440 * 2 ** ((m - 69) / 12)
# Am - F - C - G, un acorde por compás (4 tiempos)
chords = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]
roots = [33, 29, 36, 31]
melody = [76, 72, 74, 71]  # notas sueltas tipo pluck
BAR = 4 * BEAT
END_DRUMS = DUR - 3.4   # la batería se apaga antes del cierre
t0 = 0.0
bar = 0
while t0 < DUR:
    c = chords[bar % 4]
    for m in c:
        p = note(mid(m), BAR + 0.4, "pad")
        add(L, t0, p, 0.05); add(R, t0 + 0.012, p, 0.05)
    b = note(mid(roots[bar % 4]), BAR, "bass")
    add(L, t0, b, 0.22); add(R, t0, b, 0.22)
    for k in range(8):  # corcheas
        tt = t0 + k * BEAT / 2
        if tt >= END_DRUMS: break
        if bar == 0 and k < 2: continue
        if k % 4 == 0: add(L, tt, kick(), 0.38); add(R, tt, kick(), 0.38)
        if k == 7 and bar % 2 == 1: add(L, tt, kick(), 0.22); add(R, tt, kick(), 0.22)
        pass
        h = hat(open_=(k == 5)); g = 0.028 if k % 2 else 0.018
        add(L, tt + 0.004, h, g); add(R, tt, h, g * 0.8)
    arp = [c[0] + 12, c[1] + 12, c[2] + 12, c[1] + 12]
    for k, m_ in enumerate(arp * 2):
        if t0 + k * BEAT / 2 < DUR - 0.5:
            pn = note(mid(m_), 1.4, "piano"); g = 0.07 if k % 2 == 0 else 0.05
            add(L, t0 + k * BEAT / 2, pn, g * (1.1 if k % 3 else 0.9)); add(R, t0 + k * BEAT / 2 + 0.008, pn, g)
    pl = note(mid(melody[bar % 4]), 0.6, "pluck")
    add(L, t0 + BEAT * 1.5, pl, 0.02); add(R, t0 + BEAT * 1.52, pl, 0.03)
    pass
    t0 += BAR; bar += 1

# fade in / out
t = np.arange(N) / SR
env = np.minimum(1, t / 0.3) * np.clip((DUR - t) / 2.0, 0, 1)
L *= env; R *= env
pk = max(np.abs(L).max(), np.abs(R).max())
L /= pk * 1.12; R /= pk * 1.12
n = int(DUR * SR)
st = (np.stack([L[:n], R[:n]], 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
print("ok", OUT, DUR)
