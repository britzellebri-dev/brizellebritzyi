"""Sonido del video -> out/mix.wav (48 kHz estéreo, 17,6 s).   SRC=<original.mov> python3 mix.py

- Voz original de Bri: filtro de graves, reducción de ruido suave, presencia y compresión; se quitan los silencios.
- Música de fondo hecha aquí (sin licencias de terceros): 96 bpm, cálida, intro filtrada que «cae» en el whip al dron,
  con ducking bajo la voz.
- Efectos con causa en pantalla: whoosh + sub en el whip, tic al contar 937 m², impacto en $60,000, whoosh suave en
  el corte a la escritura, riser + golpe al entrar la tarjeta final, campanita al cerrar la frase final.
"""
import os, subprocess
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get('SRC', os.path.join(HERE, 'src', 'original.mov'))
SR = 48000; DUR = 17.6; N = int(DUR * SR)
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(d * SR)) / SR
def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = np.asarray(x, np.float32)
    if x.ndim == 1: x = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1)
    j = min(N, i + len(x)); buf[i:j] += x[:j - i] * g
def ffilt(x, lo=0, hi=None):                  # filtro de fase cero por FFT
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x)).astype(np.float32)
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def env(d, a=.003, tau=.1): tt = t_(d); return np.minimum(1, tt / a) * np.exp(-tt / tau)
def hz(n): return 440 * 2 ** ((n - 69) / 12)

# ---------------------------------------------------------------- voz
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-ac', '1', '-ar', str(SR), '-af',
                      'highpass=f=85,afftdn=nr=8:nf=-40,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,'
                      'acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=2', '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
v = np.frombuffer(raw, np.float32)
voice = np.zeros((N, 2), np.float32)
# «Cualquier pregunta, me dejas saber» se quitó a pedido de Bri
# gancho: audio propio de la selfie (7AC6.mp4), «¿Estás buscando un terreno…? …te tengo este.»
CLIPS = os.environ.get('CLIPS', os.path.join(HERE, 'src', 'clips'))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(CLIPS, '7AC6.mp4'), '-ac', '1', '-ar', str(SR), '-af',
                      'highpass=f=85,afftdn=nr=8:nf=-40,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,'
                      'acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=2', '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
sv = np.frombuffer(raw, np.float32)[int(.95 * SR):int(5.22 * SR)].copy(); fd = int(.012 * SR)
sv[:fd] *= np.linspace(0, 1, fd); sv[-fd:] *= np.linspace(1, 0, fd)
sv *= np.sqrt(np.mean(v[int(5.7 * SR):int(11 * SR)] ** 2)) / (np.sqrt(np.mean(sv ** 2)) + 1e-9)   # mismo nivel que el resto de la voz
add(voice, sv, 0.0)
for s0, s1, off in [(5.66, 11.14, -0.75), (16.10, 19.62, -5.55)]:
    seg = v[int(s0 * SR):int(s1 * SR)].copy(); fd = int(.012 * SR)
    seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
    add(voice, seg, s0 + off)
CIERRE = os.path.join(HERE, 'vo', 'cierre.wav')   # «Para más información, comunícate al inbox» grabado por Bri (si existe)
if os.path.exists(CIERRE):
    c = subprocess.run(['ffmpeg', '-v', 'error', '-i', CIERRE, '-ac', '1', '-ar', str(SR), '-af',
                        'silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse,'
                        'highpass=f=85,afftdn=nr=8:nf=-40,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=90:makeup=2',
                        '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    add(voice, np.frombuffer(c, np.float32), 14.45)
voice /= np.sqrt(np.mean(voice[np.abs(voice[:, 0]) > 1e-4] ** 2)) + 1e-9; voice *= .12
vp = np.abs(voice[:, 0]); k = int(.2 * SR); vp = np.convolve(vp, np.ones(k) / k, 'same'); vp = np.clip(vp / (vp.max() + 1e-9) * 4, 0, 1)

# ---------------------------------------------------------------- música (96 bpm; caída en el whip, T = 4.86)
B = 60 / 96; DROP = 4.86; END = 14.15
mus = np.zeros((N, 2), np.float32); intro = np.zeros((N, 2), np.float32)
def kick(v=1): d = .4; tt = t_(d); f = 45 + 85 * np.exp(-tt / .035); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .001, .13) * v
def clap(v=1):
    d = .25; x = ffilt(noise(d), 900, 6000); e = np.zeros(len(x))
    for o in (0, .011, .022): e += np.roll(env(d, .001, .05), int(o * SR)) * .5
    return x * e * v
def shaker(v=1): d = .07; return ffilt(noise(d), 6000) * env(d, .004, .02) * v
def pad(notes, d, v=.08):
    tt = t_(d); x = np.zeros(len(tt))
    for n in notes:
        for det in (-.07, .0, .07):
            ph = (hz(n + det) * tt) % 1; x += (2 * ph - 1)
    x = ffilt(x / (len(notes) * 3), 0, 1400)
    a = np.minimum(1, tt / .25) * np.minimum(1, (d - tt) / .3); return x * a * v
def bass(n, d, v=.35): tt = t_(d); f = hz(n); return (np.sin(2 * np.pi * f * tt) + .25 * np.sin(4 * np.pi * f * tt)) * env(d, .005, .35) * v
def pluck(n, d=.6, v=.12):
    tt = t_(d); f = hz(n); return (np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt) + .1 * np.sin(6 * np.pi * f * tt)) * env(d, .002, .18) * v
CH = [[65, 69, 72, 76], [57, 60, 64, 67], [62, 65, 69, 72], [60, 64, 67, 71]]   # Fmaj7 Am7 Dm7 Cmaj7
RT = [41, 45, 38, 36]
bar0 = DROP - 8 * B          # dos compases de intro antes de la caída
for bi in range(8):
    tb = bar0 + bi * 4 * B; c = bi % 4
    if tb > END + 2.5: break
    tgt = intro if tb < DROP else mus
    if tb + 4 * B > 0: add(tgt, pad(CH[c], 4 * B + .3), max(0, tb), 1.0, 0)
    for b8 in range(8):
        t = tb + b8 * B / 2
        if t < 0 or t > END + .01: continue
        tg = intro if t < DROP else mus
        add(tg, shaker(.07 if b8 % 2 else .045), t, 1, .35)
        if t >= DROP:
            if b8 in (0, 4) or (b8 == 7 and bi % 2): add(mus, kick(.55), t)
            if b8 in (2, 6): add(mus, clap(.16), t, 1, -.1)
            if b8 % 2 == 0: add(mus, bass(RT[c] + (12 if b8 == 6 else 0), B * .9), t)
            if b8 in (1, 3, 6): add(mus, pluck(CH[c][[3, 2, 1][(b8 // 2) % 3]] + 12, .5, .06), t, 1, .25)
# la intro va filtrada (como «detrás de una puerta») y se abre en la caída
intro = np.stack([ffilt(intro[:, 0], 0, 900), ffilt(intro[:, 1], 0, 900)], 1)
mus += intro * 8.0
# cierre: acorde que queda sonando bajo la tarjeta final
add(mus, pad([53, 60, 64, 69, 72], 3.4, .22), END)
for i, n in enumerate([72, 76, 79, 84]): add(mus, pluck(n, 1.4, .14), END + .05 + i * .09, 1, -.3 + .2 * i)

# ---------------------------------------------------------------- efectos
fx = np.zeros((N, 2), np.float32)
def whoosh(d, v=.4, lo=400, hi=6000):
    x = noise(d); tt = t_(d); sh = np.sin(np.pi * tt / d) ** 2
    lowp, highp = ffilt(x, lo, 1800), ffilt(x, 1800, hi); w = tt / d
    return (lowp * (1 - w) + highp * w) * sh * v
def sub(d=.9, v=.5): tt = t_(d); f = 70 * np.exp(-tt / .5) + 32; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, .004, .35) * v
def tick(f=1800, v=.12): d = .05; tt = t_(d); return np.sin(2 * np.pi * f * tt) * env(d, .001, .012) * v
def riser(d, v=.25):
    tt = t_(d); x = ffilt(noise(d), 1500, 9000) * (tt / d) ** 2
    tone = np.sin(2 * np.pi * np.cumsum(300 + 900 * (tt / d) ** 2) / SR) * (tt / d) ** 3 * .25
    return (x + tone) * v
add(fx, whoosh(.42, .55), DROP - .26, 1, 0)                  # whip presentadora -> dron
add(fx, sub(1.0, .55), DROP)                                 # caída de bajo
for i in range(6): add(fx, tick(1500 + 120 * i, .06), 7.63 + i * .09, 1, .2)    # contador 937
add(fx, tick(2400, .14), 8.49, 1, 0)                         # «m²»
hit = 9.45                                                   # $60,000
add(fx, kick(1.0), hit); add(fx, sub(.8, .4), hit); add(fx, ffilt(noise(.6), 200, 5000) * env(.6, .002, .12) * .22, hit)
add(fx, whoosh(.32, .22, 600, 7000), 10.65 - .2, 1, -.2)     # corte a la escritura
add(fx, riser(1.0, .22), END - 1.0)                          # entrada de la tarjeta final
add(fx, kick(.7), END); add(fx, whoosh(.5, .25), END - .1)
for i, n in enumerate([84, 88, 91]): add(fx, pluck(n, 1.2, .05), 15.24 + i * .07, 1, .3)   # «saber.» en dorado

# ---------------------------------------------------------------- mezcla
duck = (1 - .78 * vp)[:, None]
mix = voice + fx * .9 + mus * .55 * duck
fo = int(.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix = mix / np.abs(mix).max() * .8
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix.astype(np.float32), SR, subtype='PCM_24')
sf.write(os.path.join(HERE, 'out', 'voz.wav'), voice.astype(np.float32), SR, subtype='PCM_24')
g = .8 / np.abs(voice + fx * .9 + mus * .55 * duck).max()
for nm, x in [('voz', voice * g), ('musica', mus * .55 * duck * g), ('fx', fx * .9 * g)]:
    for a, b in [(1, 4.5), (5.5, 9), (10.8, 13.8), (14.5, 15.4), (15.6, 17)]:
        seg = x[int(a * SR):int(b * SR)]; print(nm, a, round(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9), 1))
print('mix.wav', DUR)
