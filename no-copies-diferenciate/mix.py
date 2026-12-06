"""Sound for «El secreto no es copiar» -> out/mix.wav (48 kHz stereo). Everything is synthesised here (numpy/scipy):
voice (vo/*.wav) on top; a modern 104 bpm beat in D minor/F major that starts flat and grey with the copies, erupts at
the break-out, drops to a filtered pad for the reflection and the "tendencias cambian" pause, and lands on a drum hit
for the logo; effects keyed to the same word times the animation uses (lines.json)."""
import json, os, unicodedata, re
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
SR = 48000
LS = {L['id']: L for L in json.load(open('lines.json'))}
DUR = LS['v13']['start'] + LS['v13']['dur'] + 2.4
N = int(DUR * SR)
rng = np.random.default_rng(7)
f32 = lambda x: np.asarray(x, np.float32)
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
def wt(i, needle, k=0):
    c = 0
    for w in LS[i]['words']:
        if norm(needle) in norm(w['w']):
            if c == k: return w['s']
            c += 1
    raise KeyError((i, needle))
st = lambda i: LS[i]['start']; en = lambda i: LS[i]['start'] + LS[i]['dur']
t_ = lambda d: np.arange(int(d * SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)
lp = lambda x, f: filt(x, 'lowpass', f); hp = lambda x, f: filt(x, 'highpass', f)
bp = lambda x, a, b: filt(x, 'bandpass', [a, b])
noise = lambda d: rng.standard_normal(int(d * SR))
def env(d, a=.003, tau=.15): tt = t_(d); return np.minimum(1, tt / a) * np.exp(-tt / tau)
def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = f32(x) * g
    if i >= len(buf) or i + len(x) <= 0: return
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(buf) - i]; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * l * 1.414; buf[i:i + len(x), 1] += x * r * 1.414
hz = lambda n: 440 * 2 ** ((n - 69) / 12)

# ---------- instruments ----------
def kick(v=1): d = .5; tt = t_(d); f = 45 + 110 * np.exp(-tt / .04); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .001, .2) * v
def snare(v=1): d = .3; return (bp(noise(d), 1200, 7000) * env(d, .001, .07) * .8 + np.sin(2 * np.pi * 190 * t_(d)) * env(d, .001, .05) * .5) * v
def clap(v=1):
    d = .25; x = np.zeros(int(d * SR))
    for o in (0, .011, .022): x[int(o * SR):] += bp(noise(d - o), 900, 5000) * env(d - o, .001, .05 if o < .02 else .12)[:len(x) - int(o * SR)]
    return x * v * .6
def hat(v=1, open_=False): d = .25 if open_ else .05; return hp(noise(d), 7500) * env(d, .001, .09 if open_ else .015) * v
def bass(n, d, v=1): tt = t_(d); f = hz(n); x = np.sin(2 * np.pi * f * tt) + .35 * np.sin(4 * np.pi * f * tt) + .15 * np.tanh(3 * np.sin(2 * np.pi * f * tt)); return lp(x, 900) * env(d, .006, d * .7) * v
def keys(n, d, v=1):   # warm electric-piano-ish chord tone
    tt = t_(d); f = hz(n); x = np.sin(2 * np.pi * f * tt + .6 * np.sin(2 * np.pi * f * 2 * tt) * np.exp(-tt / .3)) + .25 * np.sin(4 * np.pi * f * tt) * np.exp(-tt / .2)
    return x * env(d, .005, d * .55) * v
def pluck(n, d=.5, v=1): tt = t_(d); f = hz(n); return (np.sin(2 * np.pi * f * tt) + .5 * np.sin(4 * np.pi * f * tt) * np.exp(-tt / .05)) * env(d, .002, .14) * v
def pad(ns, d, v=1, cut=1800):
    tt = t_(d); x = sum(sum(np.sin(2 * np.pi * hz(n) * (1 + dt) * tt + p) for dt, p in ((-.004, 0), (.004, 1.3))) for n in ns)
    a = np.minimum(1, tt / .8) * np.minimum(1, (d - tt) / .8); return lp(x, cut) * a * v / len(ns)
def whoosh(d=.45, v=1, up=True): tt = t_(d); x = bp(noise(d), 400, 6000) * np.sin(np.pi * tt / d) ** 2; return x * v
def riser(d=1.2, v=1): tt = t_(d); return hp(noise(d), 500) * (tt / d) ** 2.5 * v
def impact(v=1): d = 1.6; tt = t_(d); return (np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-tt / .05)) / SR) * env(d, .001, .35) + lp(noise(d), 2500) * env(d, .001, .25) * .6) * v
def thud(v=1, f=110): d = .3; tt = t_(d); return (np.sin(2 * np.pi * f * tt) * .9 + lp(noise(d), 400) * .4) * env(d, .001, .07) * v
def blip(f=900, d=.09, v=1): tt = t_(d); fr = f * (1 + 1.2 * tt / d); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / (d * .35)) * v
def click(v=1): d = .03; return hp(noise(d), 3000) * env(d, .0005, .004) * v
def tap(v=1): x = thud(.35 * v, 260); x[:int(.03 * SR)] += click(v); return x
def key_click(v=1): d = .04; return bp(noise(d), 1500, 6000) * env(d, .0005, .008) * v
def add_mono(buf, x, t): i = int(t * SR); x = x[:len(buf) - i]; buf[i:i + len(x)] += x
def chime(notes, v=1, gap=.07):
    out = np.zeros(int((len(notes) * gap + 1.2) * SR))
    for i, n in enumerate(notes): add_mono(out, pluck(n, 1.1, 1), i * gap)
    return out * v
def sparkle(v=1, n=8):
    out = np.zeros(int((n * .045 + .6) * SR))
    for i in range(n): add_mono(out, pluck(84 + [0, 3, 7, 10, 12, 15][i % 6], .5, .6), i * .045)
    return out * v
def tape_stop(v=1): d = .45; tt = t_(d); f = 220 * (1 - tt / d) ** 2 + 20; return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 - tt / d) * v * .5
def scribble(d=.8, v=1): tt = t_(d); return bp(noise(d), 2500, 9000) * (.5 + .5 * np.abs(np.sin(2 * np.pi * 9 * tt))) * v
def stamp(v=1): x = thud(v, 80); x[:int(.03 * SR)] += click(.6 * v); return x
def tom(v=1): d = 2.0; tt = t_(d); f = 95 * (1 + .5 * np.exp(-tt / .03)); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .001, .45) + lp(noise(d), 1800) * env(d, .001, .05) * .5) * v

voice, fx, mus = (np.zeros((N, 2), np.float32) for _ in range(3))

# ---------- voice ----------
for i, L in LS.items():
    x, sr = sf.read(f'vo/{i}.wav', dtype='float32'); x = hp(x, 90); x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * .1
    add(voice, x, L['start'], 1.0, 0)

# ---------- music: 104 bpm, Dm – Bb – F – C ----------
BPM = 104; B = 60 / BPM; BAR = 4 * B
PROG = [(50, [62, 65, 69]), (46, [62, 65, 70]), (53, [60, 65, 69]), (48, [60, 64, 67])]
t_break = wt('v01', 'copiar') + .55
sections = [  # (from, to, mode)
    (0.0, t_break, 'grey'), (t_break, st('v10') - .4, 'full'), (st('v10') - .4, en('v10') + .3, 'reflect'),
    (en('v10') + .3, st('v12') - .2, 'full'), (st('v12') - .2, wt('v12', 'identidad') - .1, 'drop'), (wt('v12', 'identidad') - .1, st('v13') - .3, 'lift'), (st('v13') - .3, DUR, 'end')]
def mode_at(t):
    for a, b, m in sections:
        if a <= t < b: return m
    return 'end'
nbeats = int(DUR / B) + 2
for k in range(nbeats):
    t = k * B; m = mode_at(t); bar = int(t / BAR); bi = k % 4; root, ch = PROG[bar % 4]
    if m == 'grey':   # the copies: a stiff, repetitive tick and a single grey note, the same every beat
        add(mus, blip(660, .06, .18), t, 1, 0); add(mus, hat(.15), t + B / 2, 1, .2)
        if bi == 0: add(mus, keys(57, B * 3.5, .12), t, 1, 0)
    elif m in ('full', 'lift'):
        g = 1.0 if m == 'full' else .9
        if bi in (0, 2) or (bi == 3 and bar % 2): add(mus, kick(.9 * g), t + (B / 2 if bi == 3 else 0), 1, 0)
        if bi in (1, 3): add(mus, clap(.55 * g), t, 1, 0); add(mus, snare(.25 * g), t, 1, 0)
        for h in range(2): add(mus, hat(.22 * g if h else .14 * g), t + h * B / 2, 1, .3)
        if bi == 3 and bar % 4 == 3: add(mus, hat(.2, True), t + B / 2, 1, -.3)
        bl = [0, 0, 7, 12][bi]; add(mus, bass(root - 12 + bl if bl < 12 else root, B * .9, .5 * g), t, 1, 0)
        if bi == 0: [add(mus, keys(n, BAR * .95, .13 * g), t + j * .012, 1, -.25 + .25 * j) for j, n in enumerate(ch)]
        if bi in (1, 3): add(mus, pluck(ch[(k // 2) % 3] + 12, .35, .1 * g), t + B * .5, 1, .4)
    elif m in ('reflect', 'drop'):
        if bi == 0: add(mus, pad([root - 12] + ch, BAR + .9, .22 if m == 'reflect' else .16, 1400), t, 1, 0)
        if m == 'reflect' and bi == 2: add(mus, pluck(ch[bar % 3] + 12, .8, .07), t, 1, .3)
    elif m == 'end':
        if bi == 0 and t < DUR - 1: add(mus, pad([50, 62, 65, 69], min(BAR + 1, DUR - t), .2, 2000), t, 1, 0)
# sidechain-ish ducking under the voice
vp = np.abs(voice[:, 0]); k = int(.2 * SR); vp = np.convolve(vp, np.ones(k) / k, 'same'); vp = np.clip(vp / (vp.max() + 1e-9) * 4, 0, 1)
mus *= (1 - .45 * vp)[:, None]

# ---------- effects, keyed to the animation ----------
h = lambda i: (np.sin(i * 127.1 + 311.7) * 43758.5453) % 1
tCopy = wt('v01', 'copiar'); tNo = en('v01') - .05
for r in range(-1, 6):
    for c in range(4):
        tc = .25 + h(r * 4 + c) * 1.6
        if tc < tCopy and not (c == 1 and r == 2): add(fx, blip(700 + 300 * h(r + c * 3), .07, .12), tc, 1, (c - 1.5) / 2)
add(fx, tape_stop(.7), tCopy, 1, 0); add(fx, click(.6), tCopy, 1, 0)
add(fx, riser(.5, .35), t_break - .5, 1, 0); add(fx, impact(.9), t_break, 1, 0); add(fx, sparkle(.35, 10), t_break + .05, 1, .2)
add(fx, thud(.8, 70), tNo, 1, 0); add(fx, whoosh(.3, .3), tNo - .2, 1, -.4); add(fx, thud(.8, 60), tNo + .5, 1, 0); add(fx, whoosh(.3, .3), tNo + .3, 1, .4)
# scene cuts (bar wipes)
cuts = [st('v02') + .45] + [st(i) - .12 for i in ('v03', 'v04', 'v05', 'v06', 'v07', 'v08', 'v09', 'v11', 'v12')]
for c in cuts: add(fx, whoosh(.55, .45), c - .3, 1, rng.uniform(-.4, .4))
for c in (st('v10') - .12, st('v13') - .12): add(fx, whoosh(.9, .2), c - .5, 1, 0)
# S1
tDos = wt('v02', 'dos'); add(fx, thud(.5, 90), tDos - .05, 1, 0); add(fx, blip(800, .1, .3), tDos, 1, -.5); add(fx, blip(1000, .1, .3), tDos + .18, 1, .5)
tN = wt('v02', 'nadie'); add(fx, hp(noise(.6), 3000) * np.sin(np.pi * t_(.6) / .6) * .08, tN + .3, 1, 0)
for i in range(5): add(fx, blip(500 + 80 * i, .06, .1), tN + i * .07, 1, -.6 + .3 * i)
# S2: slam, taps, swipe
add(fx, thud(.9, 60), st('v03') - .1, 1, 0); add(fx, thud(.6, 80), wt('v03', 'inspiracion') - .05, 1, 0)
tP = wt('v03', 'panel'); add(fx, whoosh(.5, .3), tP - .4, 1, 0); add(fx, tap(.8), tP + .55, 1, .2); add(fx, whoosh(.25, .2), tP + .65, 1, .5)
add(fx, tap(.8), wt('v03', 'inspiracion', 1) + .05, 1, .2); add(fx, chime([74, 78, 81], .25), wt('v03', 'inspiracion', 1) + .1, 1, 0)
# S3: avatars, hearts, algorithm hum, "aman"
tS = wt('v04', 'seguidores')
for i in range(10): add(fx, blip(900 + 60 * i, .06, .1), tS - .2 + i * .05, 1, -.8 + .16 * i)
for i in range(8): add(fx, blip(1500, .05, .06), tS + .4 + i * .35, 1, rng.uniform(-.6, .6))
tA = wt('v04', 'algoritmo'); d = 3.0; add(fx, lp(np.sin(2 * np.pi * 110 * t_(d)) * (1 + .3 * np.sin(2 * np.pi * 6 * t_(d))), 600) * np.minimum(1, t_(d) / .3) * np.minimum(1, (d - t_(d)) / .5) * .08, tA, 1, 0)
add(fx, chime([69, 74, 77, 81], .3), wt('v04', 'encanta'), 1, 0)
# S4: each attribute lands with a note; scribbles
for j, (w, n) in enumerate([('nicho', 74), ('hablar', 77), ('ideas', 81), ('cambiarias', 86)]):
    t0 = wt('v05', w); add(fx, pluck(n, .6, .35), t0, 1, -.3 + .2 * j); add(fx, whoosh(.2, .15), t0 - .1, 1, .6)
add(fx, scribble(.9, .1), wt('v05', 'cambiarias'), 1, .2); add(fx, thud(.5, 90), wt('v05', 'version') - .25, 1, 0)
# S5
add(fx, thud(.7, 70), wt('v06', 'inspirarse') - .05, 1, 0); add(fx, chime([74, 81], .3), wt('v06', 'inspirarse') + .35, 1, 0)
tC = wt('v06', 'copiar'); add(fx, thud(.6, 60), tC - .05, 1, 0); add(fx, scribble(.25, .15), tC + .2, 1, 0); add(fx, stamp(.8), tC + .4, 1, .3)
tAl = wt('v06', 'algoritmo')
for i in range(5): add(fx, lp(np.sin(2 * np.pi * 220 * t_(.8)) * env(.8, .01, .3), 900) * .12, tAl + i / .6, 1, 0)
for i in range(8): add(fx, blip(1000 + 50 * i, .06, .09), wt('v06', 'seguidores') - .2 + i * .06, 1, -.6 + .15 * i)
for i in range(14): add(fx, blip(1300 + 40 * i, .05, .08), wt('v06', 'personas') - .1 + i * .05, 1, rng.uniform(-.8, .8))
# S6: slam, typing
add(fx, thud(.9, 60), st('v07') - .1, 1, 0); add(fx, thud(.6, 80), wt('v07', 'barra') - .1, 1, 0); add(fx, whoosh(.5, .3), wt('v07', 'barra') + .3, 1, 0)
tE = wt('v07', 'escribe') + .15
for i in range(14): add(fx, key_click(.35), tE + i * .085 + .01 * rng.standard_normal(), 1, rng.uniform(-.2, .2))
for i in range(4): add(fx, blip(1100 + 100 * i, .06, .1), tE + 14 * .085 + .2 + i * .08, 1, -.4 + .25 * i)
add(fx, pluck(76, .5, .3), wt('v07', 'nicho') - .1, 1, -.4); add(fx, pluck(79, .5, .3), wt('v07', 'tema') - .1, 1, .4)
# S7: counters, bookmark, magnifier
for i in range(6): add(fx, blip(800 + 70 * i, .06, .1), st('v08') - .1 + i * .07, 1, -.5 + .2 * i)
tR = wt('v08', 'rendimiento')
for i in range(12): add(fx, click(.25), tR + i * .07, 1, rng.uniform(-.5, .5))
tM1 = wt('v08', 'millon'); add(fx, whoosh(.4, .3), tM1 - .3, 1, 0)
for i in range(10): add(fx, click(.3), tM1 - .2 + i * .07, 1, 0)
tG = wt('v08', 'guardalo'); add(fx, chime([76, 83, 88], .35), tG, 1, 0); add(fx, sparkle(.25), tG + .05, 1, .3)
tM2 = wt('v08', 'dos'); add(fx, whoosh(.4, .3), tM2 - .3, 1, 0)
for i in range(10): add(fx, click(.3), tM2 - .1 + i * .06, 1, 0)
add(fx, whoosh(.6, .35), wt('v08', 'estudialo') - .1, 1, .6); add(fx, thud(.4, 120), wt('v08', 'estudialo'), 1, 0)
# S8: scanner, ? pops, transformation
d = 3.2; tt = t_(d); add(fx, bp(noise(d), 800, 3000) * (.5 + .5 * np.sin(2 * np.pi * 1.5 * tt)) * np.minimum(1, tt / .3) * np.minimum(1, (d - tt) / .4) * .05, st('v09'), 1, 0)
for i in range(6): add(fx, blip(600 + 120 * i, .08, .12), wt('v09', 'analiza') + i * .08, 1, -.6 + .25 * i)
tD = wt('v09', 'despues'); add(fx, riser(.6, .3), tD - .6, 1, 0); add(fx, impact(.7), tD, 1, 0); add(fx, sparkle(.35, 10), tD + .05, 1, -.2)
for j, w in enumerate(('personalidad', 'experiencia', 'comunicarlo')): add(fx, pluck([77, 81, 84][j], .6, .35), wt('v09', w) - .05, 1, [-.5, .5, 0][j])
# S9: the reflection, sparse
add(fx, thud(.4, 70), wt('v10', 'inventar') - .1, 1, 0); add(fx, scribble(.4, .1), wt('v10', 'inventar') + .9, 1, 0)
for i in range(9): add(fx, pluck(86 + [0, 3, 5, 7, 10][i % 5], .4, .1), wt('v10', 'descubrir') + i * .05, 1, -.6 + .15 * i)
add(fx, whoosh(.5, .2), wt('v10', 'saber') - .2, 1, 0); add(fx, stamp(.8), wt('v10', 'tuyas') - .1, 1, .2); add(fx, sparkle(.35, 10), wt('v10', 'tuyas'), 1, 0)
# S10
add(fx, blip(700, .12, .35), wt('v11', 'guarda') - .1, 1, -.4); add(fx, blip(900, .12, .3), wt('v11', 'enviaselo') - .1, 1, -.4)
add(fx, whoosh(.9, .3), wt('v11', 'enviaselo') + .2, 1, .3); add(fx, blip(1200, .1, .25), wt('v11', 'pensando') - .2, 1, .4)
# S11
for i in range(6): add(fx, whoosh(.5, .15), st('v12') + i * .55, 1, rng.uniform(-.8, .8))
add(fx, thud(.6, 70), st('v12') - .05, 1, 0); add(fx, thud(.7, 60), wt('v12', 'cambian') - .05, 1, 0)
add(fx, impact(.8), wt('v12', 'identidad') - .05, 1, 0); add(fx, thud(.7, 60), wt('v12', 'diferencia') - .05, 1, 0)
# S12: the drum (Tambor) and its sound waves
s13 = st('v13') - .25; add(fx, tom(1.0), s13, 1, 0); add(fx, tom(.5), s13 + .18, 1, .2); add(fx, chime([74, 78, 81, 86], .25, .09), wt('v13', 'ideas'), 1, 0)

# ---------- reverb + mix ----------
ir = rng.standard_normal(int(1.4 * SR)) * np.exp(-t_(1.4) / .35); ir = lp(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2))
def verb(x, wet): return x + wet * np.stack([fftconvolve(x[:, c], ir)[:len(x)] for c in range(2)], 1)
mix = voice * 1.0 + verb(fx, .18) * .35 + verb(mus, .12) * .15
fade = np.ones(N); fl = int(.8 * SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade[:, None]
mix = np.tanh(mix * 1.6) / 1.6
os.makedirs('out', exist_ok=True); sf.write('out/mix.wav', f32(mix / (np.abs(mix).max() + 1e-9) * .95), SR)
print('mix', round(DUR, 2), 's')
