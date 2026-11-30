"""Music bed for «Noticias de marketing en 1 minuto» -> assets/audio/music.wav (48 kHz stereo, 60 s).
Upbeat 120 bpm pop groove (C-G-Am-F): sub kick, clap, ticks, plucked bass, nylon + kalimba arps.
Drums drop out for the lesson (51.2 s) and come back on the logo hit (54.3 s). Ducked under the voice.
Needs the Lemo-Opuscar audio lib:  LIB=<lemolab> python3 tools/music.py"""
import sys, os, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.environ.get('LIB', '/root/.claude/plugins/marketplaces/lemolab'); sys.path.insert(0, LIB)
import numpy as np, soundfile as sf
from core.audio import pluck as P
from core.audio.sfx import SR, add, noise, bp, hp, lp, t_

DUR = 60.0; N = int(DUR * SR); BEAT = .5
mus = np.zeros((N, 2), np.float32)
f32 = lambda x: np.asarray(x, np.float32)
def env(d, a=.002, tau=.1): tt = t_(d); return np.minimum(1, tt / a) * np.exp(-tt / tau)
def kick(v=1): d = .4; tt = t_(d); f = 48 + 90 * np.exp(-tt / .04); return f32(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .001, .13) * v)
def clap(v=.3): d = .2; return f32(bp(noise(d), 900, 4000) * env(d, .001, .05) * v)
def tick(v=.1): d = .04; return f32(hp(noise(d), 7000) * env(d, .001, .01) * v)
def pl(t, preset, p, dur, v, pan=0, g=1.0):
    if 0 <= t < DUR: add(mus, P.pluck(preset, p, dur, v), t, g, pan)

CH = [['C4', 'E4', 'G4', 'C5'], ['B3', 'D4', 'G4', 'B4'], ['A3', 'C4', 'E4', 'A4'], ['A3', 'C4', 'F4', 'A4']]
BASS = ['C2', 'G1', 'A1', 'F1']
LESSON, HIT = 51.23, 54.28
t, i = 0.0, 0
while t < DUR - .5:
    bar = int(t // (4 * BEAT)) % 4; c = CH[bar]
    lesson = LESSON <= t < HIT
    if not lesson:
        if i % 2 == 0: add(mus, kick(.85), t, 1.0, 0)
        if i % 4 == 2: add(mus, clap(.32), t, 1.0, .1)
        add(mus, tick(.12 if i % 2 else .06), t, 1.0, .35)
        if i % 2 == 0: pl(t, 'upright_bass_pizz', BASS[bar], .5, .7, 0, .9)
        if i % 4 == 3: pl(t, 'upright_bass_pizz', BASS[bar], .3, .45, 0, .8)
    pl(t, 'nylon_guitar', c[[0, 2, 1, 3, 2, 1, 3, 2][i % 8]], .8, .3 if not lesson else .38, -.25, .7)
    if i % 2 == 1 and not lesson: pl(t, 'kalimba', c[(i // 2) % 4].replace('4', '5').replace('3', '4'), .5, .22, .3, .6)
    t += BEAT / 2; i += 1
# the logo hit: a bright chord
for k, p in enumerate(['C4', 'G4', 'C5', 'E5', 'G5']): pl(HIT + k * .025, 'harp', p, 2.0, .5, -.3 + .15 * k, .9)

# duck under the voice
W = json.load(open(os.path.join(HERE, 'assets/vo/words.json')))
g = np.ones(N, np.float32)
for k, s in W['starts'].items():
    a, b = int((s - .08) * SR), int((s + W['dur'][k] + .1) * SR); g[max(a, 0):min(b, N)] = .38
k = int(.12 * SR); g = np.convolve(g, np.ones(k) / k, 'same').astype(np.float32)
mus *= g[:, None]
fi = int(.03 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(.8 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
mus = mus / (np.abs(mus).max() + 1e-9) * .5
os.makedirs(os.path.join(HERE, 'assets/audio'), exist_ok=True)
sf.write(os.path.join(HERE, 'assets/audio/music.wav'), mus, SR, subtype='PCM_16'); print('music.wav', DUR)
