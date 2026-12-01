"""Sound for "10 regalos para hombres que no fallan" -> out/mix.wav (48 kHz stereo, 57.5 s).   python3 mix.py
Everything is synthesized here (numpy only), so the music is original and free to use:
  - voice (Kokoro ef_dora, vo/*.wav) on top;
  - a 112 bpm bed with a Caribbean dembow pattern (kick, snare, shaker, guiro), a plucked bass and marimba chords,
    ducked under the voice; it starts on the hook's first box and breathes out at the end card;
  - effects with a cause on screen: boxes falling and landing, lids popping, and one signature sound per gift."""
import os, json
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 48000; DUR = 57.5; N = int(DUR * SR)
rng = np.random.default_rng(7)
voice, fx, mus = (np.zeros((N, 2), np.float32) for _ in range(3))

def t_(d): return np.arange(int(d * SR)) / SR
def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or len(x) == 0: return
    x = x[:N - i] * g; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * l * 1.414; buf[i:i + len(x), 1] += x * r * 1.414
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def band(x, lo, hi):                                     # FFT band-pass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x)).astype(np.float32)
def env(d, a=.002, tau=.1): tt = t_(d); return np.minimum(1, tt / a) * np.exp(-tt / tau)
def sine_sweep(f0, f1, d): tt = t_(d); f = f0 + (f1 - f0) * tt / d; return np.sin(2 * np.pi * np.cumsum(f) / SR)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}
def hz(n): return 440 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)

# ---------- instruments ----------
def kick(v=1): d = .32; tt = t_(d); f = 48 + 110 * np.exp(-tt / .035); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .001, .11) * v).astype(np.float32)
def snare(v=1): d = .18; return ((band(noise(d), 1200, 8000) * .6 + np.sin(2 * np.pi * 200 * t_(d)) * .5) * env(d, .001, .05) * v).astype(np.float32)
def shaker(v=1): d = .07; return (band(noise(d), 5000, 12000) * env(d, .012, .02) * v).astype(np.float32)
def guiro(v=1): d = .18; tt = t_(d); return (band(noise(d), 2500, 7000) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 38 * tt))) * env(d, .01, .08) * v).astype(np.float32)
def marimba(n, d=.9, v=.4): tt = t_(d); f = hz(n); return ((np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt / .05)) * env(d, .002, .28) * v).astype(np.float32)
def bass(n, d=.4, v=.6): tt = t_(d); f = hz(n); x = np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * 2 * f * tt); return (np.tanh(1.6 * x) * env(d, .004, .2) * v).astype(np.float32)
def bell(n, d=1.2, v=.3): tt = t_(d); f = hz(n); return ((np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt / .15)) * env(d, .002, .4) * v).astype(np.float32)
# ---------- effects ----------
def whoosh(d=.35, v=.5): tt = t_(d); return (band(noise(d), 500, 5000) * np.sin(np.pi * tt / d) ** 2 * v).astype(np.float32)
def thud(v=.5, f=90): d = .25; tt = t_(d); return ((np.sin(2 * np.pi * f * tt) * .9 + band(noise(d), 40, 400) * .5) * env(d, .002, .06) * v).astype(np.float32)
def pop(v=.4): d = .12; return (sine_sweep(500, 1400, d) * env(d, .001, .03) * v).astype(np.float32)
def blip(f, d=.09, v=.25): return (sine_sweep(f, f * 2.4, d) * env(d, .001, d * .35) * v).astype(np.float32)
def chime(t, notes, g=.3, step=.07):
    for i, n in enumerate(notes): add(fx, bell(n, 1.0, .5), t + i * step, g, rng.uniform(-.4, .4))
def sparkles(t, g=.18):
    for i in range(5): add(fx, bell(['E7', 'G7', 'B7', 'D8', 'G7'][i], .3, .4), t + i * .035, g, rng.uniform(-.6, .6))
def click(v=.3): d = .03; return (band(noise(d), 2000, 9000) * env(d, .0005, .006) * v).astype(np.float32)

# ---------- voice ----------
VO = {'h1': .5, 'h2': 3.1, 'h3': 5.85, 'c1': 46.75, 'c2': 51.25}
S = [0, 5.7, 10.0, 14.7, 17.7, 21.0, 25.35, 28.35, 31.9, 35.5, 39.15, 43.0, 46.55, 51.0]
for i in range(10): VO[f'g{i + 1}'] = S[i + 2] + .15
for vid, t in VO.items():
    x, sr = sf.read(os.path.join(HERE, 'vo', vid + '.wav'), dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
    x = band(x, 80, 16000); x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * .1
    add(voice, x, t, 1.0, 0)
vp = np.abs(voice[:, 0]); k = int(.3 * SR); c = np.concatenate([[0], np.cumsum(vp)]); vp = (c[np.clip(np.arange(N) + k // 2, 0, N)] - c[np.clip(np.arange(N) - k // 2, 0, N)]) / k; vp = np.clip(vp / (vp.max() + 1e-9) * 3, 0, 1)

# ---------- effects, shot by shot ----------
# A1 hook: boxes rain down on the beat, he's lost, then the hero hop with a swell
for i in range(8): t0 = .05 + i * .11; add(fx, thud(.35, 80 + 12 * (i % 4)), t0 + .3, 1.0, rng.uniform(-.6, .6)); add(fx, whoosh(.25, .15), t0 + .05, 1.0, 0)
add(fx, blip(700, .2, .12), 1.0, 1.0, -.3); add(fx, blip(500, .25, .12), 1.9, 1.0, .3)     # the "?" and the sweat
add(fx, whoosh(.5, .5), 3.0, 1.0, 0); add(fx, thud(.4, 70), 3.55, 1.0, 0); sparkles(3.6, .25)
for n in ['C4', 'E4', 'G4', 'C5']: add(fx, (bell(n, 1.8, .25) * np.minimum(1, t_(1.8) / .4)).astype(np.float32), 3.25, .5, 0)
# A2: ten boxes pop in, counted; the drawer slides in, dust, SLAM
for i in range(10): add(fx, pop(.3), 5.7 + .3 + i * .17, 1.0, -.6 + .13 * i); add(fx, marimba(['C5', 'D5', 'E5', 'G5', 'A5', 'C6', 'D6', 'E6', 'G6', 'A6'][i], .4, .3), 5.7 + .3 + i * .17, .8, -.6 + .13 * i)
d = .4; add(fx, (band(noise(d), 150, 1500) * np.sin(np.pi * t_(d) / d) * .25).astype(np.float32), 5.7 + 2.35, 1.0, .5)
add(fx, thud(.9, 60), 5.7 + 3.72, 1.0, .3); add(fx, (band(noise(.6), 200, 3000) * env(.6, .01, .2) * .25).astype(np.float32), 5.7 + 3.75, 1.0, .3)
# every gift: the box falls and lands, the lid pops, the gift rises with a sparkle
for i in range(10):
    s0 = S[i + 2]
    add(fx, whoosh(.3, .3), s0 + .12, 1.0, .4); add(fx, thud(.55, 85), s0 + .48, 1.0, .4)
    add(fx, pop(.35), s0 + .62, 1.0, .4); sparkles(s0 + .68, .16)
    add(fx, whoosh(.3, .3), s0 - .2, 1.0, rng.uniform(-.3, .3))          # the wipe between gifts
# 1 headphones: whoosh onto his head, a click
s0 = S[2]; add(fx, whoosh(.4, .35), s0 + 1.5, 1.0, -.2); add(fx, click(.5), s0 + 2.05, 1.0, -.3)
# 2 perfume: psst, the mist, a little "love" chime
s0 = S[3]; d = .35; add(fx, (band(noise(d), 3000, 12000) * env(d, .005, .12) * .45).astype(np.float32), s0 + 1.25, 1.0, .3); chime(s0 + 1.6, ['E6', 'G6', 'B6'], .2)
# 3 watch: lands in his hand, tick-tock, the glint
s0 = S[4]; add(fx, click(.4), s0 + 1.7, 1.0, -.2)
for j in range(6): add(fx, click(.25 if j % 2 else .35), s0 + 1.9 + j * .25, 1.0, -.2)
sparkles(s0 + 2.5, .25)
# 4 wallet: it opens, a moth flutters out (on "aunque esté vacía")
s0 = S[5]; add(fx, click(.4), s0 + 1.75, 1.0, -.2); add(fx, (band(noise(.15), 600, 3000) * env(.15, .01, .05) * .3).astype(np.float32), s0 + 2.85, 1.0, -.1)
d = 1.2; tt = t_(d); add(fx, (band(noise(d), 200, 1200) * (.5 + .5 * np.sin(2 * np.pi * 26 * tt)) * np.sin(np.pi * tt / d) * .22).astype(np.float32), s0 + 3.0, 1.0, .3)
# 5 sneakers: hop, squeak, running taps
s0 = S[6]; add(fx, whoosh(.3, .3), s0 + 1.1, 1.0, 0); add(fx, (sine_sweep(1800, 2600, .12) * env(.12, .005, .05) * .2).astype(np.float32), s0 + 1.52, 1.0, 0)
for j in range(10): add(fx, thud(.18, 160), s0 + 1.6 + j * .143, 1.0, -.3 + .06 * j)
# 6 trimmer: the buzz while it cuts, then the "cool" glint
s0 = S[7]; d = .95; tt = t_(d); bz = np.sign(np.sin(2 * np.pi * 118 * tt)) * .5 + np.sin(2 * np.pi * 236 * tt) * .3
add(fx, (band(bz.astype(np.float32), 100, 4000) * (.7 + .3 * np.sin(2 * np.pi * 7 * tt)) * np.minimum(1, tt / .05) * np.minimum(1, (d - tt) / .05) * .16).astype(np.float32), s0 + 1.6, 1.0, -.2)
sparkles(s0 + 2.6, .25)
# 7 speaker: it lands with a boom; the beat gets fatter (below); ¡wepa! gets a stinger
s0 = S[8]; add(fx, thud(.7, 55), s0 + 1.1, 1.0, .3); add(fx, (bell('G5', .6, .3) + bell('C6', .6, .3)).astype(np.float32), s0 + 3.0, .6, 0)
# 8 power bank: low-battery beeps, plug click, the charge rises
s0 = S[9]
for j in range(3): add(fx, (np.sin(2 * np.pi * 880 * t_(.12)) * env(.12, .002, .08) * .18).astype(np.float32), s0 + 1.95 + j * .3, 1.0, -.2)
add(fx, click(.5), s0 + 3.05, 1.0, .1); d = .5; add(fx, (sine_sweep(400, 1600, d) * np.sin(np.pi * t_(d) / d) * .14).astype(np.float32), s0 + 3.05, 1.0, 0); chime(s0 + 3.45, ['C6', 'E6', 'G6'], .2)
# 9 multitool: three metallic clicks as it unfolds, a "shing" when he raises it
s0 = S[10]
for j in range(3): add(fx, bell('A6', .2, .3), s0 + 1.2 + j * .12, .5, .2); add(fx, click(.5), s0 + 1.2 + j * .12, 1.0, .2)
d = .6; add(fx, (band(noise(d), 4000, 14000) * env(d, .005, .2) * .35).astype(np.float32), s0 + 2.8, 1.0, -.2); sparkles(s0 + 2.8, .2)
# 10 thermos: a soft sip, and a contented chime
s0 = S[11]; d = .5; tt = t_(d); add(fx, (band(noise(d), 300, 2500) * (.5 + .5 * np.sin(2 * np.pi * 12 * tt)) * np.sin(np.pi * tt / d) * .2).astype(np.float32), s0 + 1.95, 1.0, -.2)
chime(s0 + 2.9, ['G5', 'B5', 'D6'], .18)
# C1: the ten gifts pop in around him; the confetti burst on "usar"
s0 = S[12]
for i in range(10): add(fx, pop(.22), s0 + .15 + i * .09, 1.0, -.7 + .15 * i)
add(fx, (band(noise(.8), 2000, 12000) * env(.8, .005, .25) * .3).astype(np.float32), s0 + 3.9, 1.0, 0); add(fx, kick(.8), s0 + 3.9, 1.0, 0)
for j in range(12): add(fx, click(.15), s0 + 4.0 + j * .04 + .02 * rng.random(), 1.0, rng.uniform(-.8, .8))
# C2: the logo
chime(S[13] + .25, ['D6', 'F#6', 'A6', 'D7'], .32, .09)

# ---------- music: 112 bpm, dembow pattern, C – G – Am – F ----------
BPM = 112; BEAT = 60 / BPM; SX = BEAT / 4
CH = [['C4', 'E4', 'G4'], ['B3', 'D4', 'G4'], ['A3', 'C4', 'E4'], ['A3', 'C4', 'F4']]
BS = ['C2', 'G1', 'A1', 'F1']
MEL = ['E5', 'G5', 'A5', 'G5', 'E5', 'D5', 'C5', 'D5']
start, stop = .05, 54.6
n16 = int((stop - start) / SX)
for i in range(n16):
    t = start + i * SX; bar = int(i // 16) % 4; p = i % 16
    hook = t < 3.0; end = t > 51.0; fat = S[8] + 1.1 < t < S[9]               # the speaker shot hits harder
    vk = .9 if not end else .5
    if p % 4 == 0: add(mus, kick(vk * (1.2 if fat else 1)), t, 1.0, 0)
    if not hook and p in (3, 6, 11, 14): add(mus, snare(.45 if not end else .25), t, 1.0, .15)
    add(mus, shaker(.18 if p % 2 else .1), t, 1.0, .35)
    if p in (0, 8) and not hook: add(mus, guiro(.18), t, 1.0, -.4)
    if not hook and p in (0, 3, 6, 8, 11, 14): add(mus, bass(BS[bar], .3, .55 * (1.2 if fat else 1)), t, 1.0, 0)
    if p in (0, 6, 10) and t > 3.0:
        for j, n in enumerate(CH[bar]): add(mus, marimba(n, .7, .22), t + j * .012, 1.0, -.3 + .3 * j)
    if p % 2 == 0 and (t > 3.0) and (int(i // 32) % 2 == 1) and not end: add(mus, marimba(MEL[(p // 2) % 8], .45, .16), t, 1.0, .3)
for j, n in enumerate(['C4', 'E4', 'G4', 'C5', 'E5']): add(mus, marimba(n, 2.0, .3), 54.6 + j * .05, 1.0, -.4 + .2 * j)   # final strum

mix = voice + fx * .8 + mus * .55 * (1 - .65 * vp)[:, None]
fo = int(.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = mix / np.abs(mix).max() * .7
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out/mix.wav'), mix.astype(np.float32), SR, subtype='PCM_24'); print('out/mix.wav', DUR)
