"""Sound for "Regalos de menos de $20" (Tamborcito) -> out/mix.wav.   LIB=<lemo-opuscar> python3 mix.py
Voice first (Kokoro ef_dora), a light 100 bpm bed (nylon guitar + kalimba) ducked under it, and effects only on what is seen:
the moth, the bulb, the jump, the wipes, the bow and bow tie landing, each gift landing on the pedestal, its price tag, its flight
to the shelf, the pencil writing, the envelope landing, the hearts and the end card."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.environ.get('LIB', '/root/.claude/plugins/marketplaces/lemolab')
sys.path.insert(0, LIB)
import numpy as np, soundfile as sf, soxr
from core.audio import pluck as P
from core.audio.sfx import SR, add, noise, bp, hp, lp, t_

DUR = 60.0; N = int(round(DUR * SR))
VO = json.load(open(os.path.join(HERE, 'timing.json')))
voice, fx, mus = (np.zeros((N, 2), np.float32) for _ in range(3))
rng = np.random.default_rng(7)
for vid, t in VO.items():
    x, sr = sf.read(os.path.join(HERE, 'vo', vid + '.wav'), dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    x = hp(soxr.resample(x, sr, SR), 90).astype(np.float32); x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * .09
    add(voice, x, t, 1.0, 0)
vp = np.abs(voice[:, 0]); k = int(.25 * SR); vp = np.convolve(vp, np.ones(k) / k, 'same'); vp = np.clip(vp / (vp.max() + 1e-9) * 3, 0, 1)

def blip(f, d=.09, v=.25):
    tt = t_(d); fr = f * (1 + 1.8 * tt / d)
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tt / (d * .35)) * v).astype(np.float32)
def chime(t, notes, g=.35, gap=.09):
    for i, n in enumerate(notes): add(fx, P.pluck('music_box', n, .9, .45), t + i * gap, g, rng.uniform(-.4, .4))
def thud(t, v=.5, f=380):
    add(fx, (lp(noise(.14), f) * np.exp(-t_(.14) / .035) * v).astype(np.float32), t, 1.0, 0)
def whoosh(t, d=.45, v=.05, pan=0):
    tt = t_(d); env = np.sin(np.pi * tt / d) ** 2
    add(fx, (bp(noise(d), 900, 3500) * env * v).astype(np.float32), t, 1.0, pan)
def flutter(t0, d):
    tt = t_(d); s = bp(noise(d), 300, 1400) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 26 / 2 * tt))) * .05
    add(fx, (s * np.minimum(1, (d - tt) / .3)).astype(np.float32), t0, 1.0, -.3)

# A: the moth, sweat, bulb, jump
flutter(2.6, 1.6)
add(fx, blip(900, .12, .15), 3.35, 1.0, .3)                 # sweat drop
chime(4.6 + .1, ['C6', 'E6', 'G6'])                         # the bulb
add(fx, blip(300, .25, .25), 5.8, 1.0, 0); thud(6.5, .35)   # the jump
for i in range(4): add(fx, P.pluck('music_box', ['G6', 'B6', 'D7', 'G7'][i], .6, .3), 5.9 + i * .2, .25, rng.uniform(-.5, .5))
# wipes
for t in (7.45, 25.25, 43.05, 46.85): whoosh(t)
# B and C: the accessory, then each gift: lands, tag, flies to the shelf
for start, slots, notes in ((7.6, [2.2, 5.9, 9.6, 13.3], ['E6', 'G6', 'A6', 'C7']), (25.4, [2.0, 5.9, 9.6, 13.3], ['D6', 'F#6', 'A6', 'B6'])):
    thud(start + .75, .4, 600); add(fx, blip(520, .1, .2), start + .78, 1.0, 0)
    for i, s0 in enumerate(slots):
        T = start + s0
        whoosh(T + .3, .35, .03); thud(T + .7, .55)
        add(fx, P.pluck('music_box', notes[i], .7, .4), T + 1.0, .35, .3)
        whoosh(T + 3.7, .5, .035, -.3); add(fx, blip(700 + 80 * i, .08, .15), T + 4.2, 1.0, -.4)
    chime(start + slots[3] + 4.3, ['C6', 'E6', 'G6', 'C7'], .25)
# candle flame crackle (her candle on the pedestal)
d = 3.4; c = (hp(noise(d), 3000) * (rng.random(int(d * SR)) > .9985) * .25).astype(np.float32); add(fx, c[:, None].repeat(2, 1)[:, 0], 7.6 + 2.9, .7, .2)
# D: the pencil writes, the heart, the envelope lands, hearts
d = 2.6; s = bp(noise(d), 1500, 5000) * .04 * (.6 + .4 * np.abs(np.sin(2 * np.pi * 5 * t_(d)))); add(fx, s.astype(np.float32), 44.0, 1.0, .2)
add(fx, P.pluck('music_box', 'A6', .8, .4), 46.65, .35, 0)
whoosh(47.75, .5, .04, .3); thud(48.3, .45, 700)
chime(48.4, ['E6', 'G6', 'B6', 'E7', 'G7'], .3, .08)
# E: the end card
chime(53.0, ['D6', 'F#6', 'A6', 'D7'], .3)

BEAT = 60 / 100
def pl(t, preset, p, dur, v, pan=0, g=1.0):
    if 0 <= t < DUR: add(mus, P.pluck(preset, p, dur, v), t, g, pan)
CH = [['C3', 'G3', 'C4', 'E4'], ['A2', 'E3', 'A3', 'C4'], ['F2', 'C3', 'F3', 'A3'], ['G2', 'D3', 'G3', 'B3']]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]
t = .3; i = 0
while t < DUR - 1.5:
    if not (t < 4.4 and i % 2) and not (51.8 < t < 52.8):   # sparse while the wallet is empty; a breath at the iris
        c = CH[int(i // 8) % 4]; pl(t, 'nylon_guitar', c[ARP[i % 8]], 1.3, .32, -.2 + .1 * (i % 4), .8)
    t += BEAT / 2; i += 1
for s0 in (7.6, 25.4, 43.2):
    for p_, b in [('E5', 0), ('G5', 1), ('C6', 2), ('G5', 3.5)]: pl(s0 + b * BEAT, 'kalimba', p_, 1.3, .38, .2, .5)
for k_, p_ in enumerate(['C3', 'G3', 'C4', 'E4', 'G4']): pl(57.8 + k_ * .03, 'nylon_guitar', p_, 1.6, .45, -.2 + .1 * k_, .9)

mix = voice + fx * .9 + mus * .6 * (1 - .75 * vp)[:, None]
fo = int(.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = mix / np.abs(mix).max() * .7
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out/mix.wav'), mix.astype(np.float32), SR, subtype='PCM_24'); print('mix.wav', DUR)
