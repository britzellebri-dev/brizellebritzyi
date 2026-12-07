"""Efectos de sonido sintetizados (sin derechos), al estilo de las referencias de la carpeta «Efectos de sonido».
Uso: python3 sfx.py <linea_tiempo.json> <teclas.json> <salida_ui.wav> <salida_cocina.wav>
- ui: teclas del gancho, whoosh en cada cambio de paso, pop al entrar cada texto, riser antes del resultado.
- cocina: solo lo que se ve en pantalla: pimienta molida, plátano cayendo al pilón, majado,
  pollo en la sartén, salsa al servir, cuchara entrando al mofongo.
"""
import json, sys
import numpy as np
from scipy.signal import butter, lfilter

SR = 48000
tl = json.load(open(sys.argv[1]))
teclas = json.load(open(sys.argv[2]))
N = int((tl['total'] + 0.5) * SR)
rng = np.random.default_rng(11)
ui = np.zeros((N, 2)); coc = np.zeros((N, 2))
T = {t['id']: t for t in tl['tomas']}


def filt(x, lo=None, hi=None):
    if lo and hi: b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
    elif lo: b, a = butter(2, lo / (SR / 2), 'high')
    else: b, a = butter(2, hi / (SR / 2))
    return lfilter(b, a, x)


def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))


def put(buf, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = sig[: N - i] * g
    buf[i:i + len(s), 0] += s * (1 - max(pan, 0)); buf[i:i + len(s), 1] += s * (1 + min(pan, 0))


def out_t(toma, src_t):
    """instante en el corte de un segundo del original dentro de una toma"""
    x = T[toma]
    return x['inicio'] + (src_t - x['src']) / x['vel']


# ---------- UI ----------
def tecla(espacio=False):
    d = 0.07; t = tt(d)
    click = filt(noise(d), 1800, 7000) * np.exp(-t / 0.006)
    golpe = np.sin(2 * np.pi * (180 if espacio else 260) * t) * np.exp(-t / 0.018) * 0.5
    return click * (0.7 + 0.3 * rng.random()) + golpe


def whoosh(d=0.45):
    t = tt(d); x = noise(d)
    # barrido de filtro hacia arriba y abajo
    out = np.zeros_like(x); seg = 64
    for k in range(0, len(x), len(x) // seg):
        f = 500 + 4500 * np.sin(np.pi * min(k / len(x), 1))
        out[k:k + len(x) // seg] = filt(x, max(200, f * 0.5), min(f * 1.5, 20000))[k:k + len(x) // seg]
    return out * np.sin(np.pi * t / d) ** 2


def pop():
    d = 0.12; t = tt(d); f = 520 * (1 + 2.2 * t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03)


def riser(d=1.5):
    t = tt(d); f = 200 + 1600 * (t / d) ** 2
    tono = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    ruido = filt(noise(d), 1500, 9000) * 0.5
    return (tono + ruido) * (t / d) ** 2


def chime():
    d = 1.4; t = tt(d); s = 0
    for f, a in ((1318.5, 1), (1975.5, .6), (2637, .35)):
        s = s + a * np.sin(2 * np.pi * f * t)
    return s * np.exp(-t / 0.35) * 0.4


for k in teclas:
    put(ui, tecla(k['espacio']), k['t'], 0.55, rng.uniform(-.25, .25))
if teclas:
    put(ui, tecla(True) * 1.3, teclas[-1]['t'] + 0.16, 0.6)  # "enter"

for c in ('plato', 'pilon', 'majado1', 'pollo', 'moldear', 'banar', 'cierre'):
    put(ui, whoosh(0.42), T[c]['inicio'] - 0.21, 0.35, rng.uniform(-.3, .3))
for tx in tl['textos']:
    if tx['estilo'] == 'lista':
        put(ui, whoosh(0.42), tx['desde'] - 0.21, 0.3)
        for it in tx['items']:
            put(ui, pop(), it['t'], 0.22)
    elif tx['estilo'] != 'teclas':
        put(ui, pop(), tx['desde'] + 0.02, 0.22)
put(ui, riser(1.5), T['resultado']['inicio'] - 1.5, 0.3)
put(ui, chime(), T['resultado']['inicio'], 0.35)

# ---------- cocina (solo lo que se ve) ----------
def chisporroteo(d):
    t = tt(d); base = filt(noise(d), 2500, 11000) * 0.25
    chasq = np.zeros(len(t))
    for i in rng.integers(0, len(t) - 400, int(d * 90)):
        n = rng.integers(60, 300); chasq[i:i + n] += rng.standard_normal(n) * np.exp(-np.arange(n) / (n / 4)) * rng.uniform(.3, 1)
    return base + filt(chasq, 1500, 12000)


def molinillo(d):
    t = tt(d); x = filt(noise(d), 1200, 6000)
    gr = (np.sin(2 * np.pi * 18 * t) > 0.3).astype(float) * 0.7 + 0.3
    return x * gr * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05)


def caida():  # pedazo de plátano cayendo en el pilón de madera
    d = 0.18; t = tt(d)
    return (np.sin(2 * np.pi * 140 * t) * 0.8 + filt(noise(d), 200, 1500) * 0.5) * np.exp(-t / 0.03)


def majado(d):  # presionar y girar: textura húmeda y grave, sin golpes
    t = tt(d); x = filt(noise(d), 150, 1400)
    mod = 0.55 + 0.45 * np.sin(2 * np.pi * 1.6 * t + rng.uniform(0, 6))
    return x * mod * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.15)


def salsa(d):  # cuchara con salsa
    t = tt(d); x = filt(noise(d), 300, 2500)
    return x * (0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * t) ** 2) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2)


put(coc, molinillo(0.75 / T['pimienta']['vel']), out_t('pimienta', 14.4), 0.35)
put(coc, caida(), out_t('platano1', 16.15), 0.5); put(coc, caida(), out_t('platano1', 16.3), 0.35)
for s in (19.5, 19.8, 20.1):
    put(coc, caida(), out_t('platano2', s), 0.4, rng.uniform(-.2, .2))
for m in ('majado1', 'majado2', 'majado3', 'majado_lento', 'majado4'):
    put(coc, majado(T[m]['dur']), T[m]['inicio'], 0.28)
put(coc, chisporroteo(T['pollo']['dur']), T['pollo']['inicio'], 0.32)
for m in ('banar', 'servir'):
    put(coc, salsa(T[m]['dur']), T[m]['inicio'], 0.12)
put(coc, salsa(1.6), T['cuchara']['inicio'] + 0.4, 0.14)


def wav(buf, path):
    from scipy.io import wavfile
    buf = buf / (np.abs(buf).max() + 1e-9) * 0.9
    wavfile.write(path, SR, (buf * 32767).astype(np.int16))


wav(ui, sys.argv[3]); wav(coc, sys.argv[4])
print('efectos listos')
