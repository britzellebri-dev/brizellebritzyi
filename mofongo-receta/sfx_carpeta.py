"""Efectos de sonido sacados de la carpeta de Drive «Claude / Efectos de sonido».
Uso: python3 sfx_carpeta.py <linea_tiempo.json> <teclas.json> <salida_ui.wav> <salida_cocina.wav> <carpeta>

<carpeta> tiene los clips de Drive con estos nombres (ver README):
  cocina.mp4    «Cooking Sound Effects» (chopping, lemon, mixing w/ fork, light frying, grind pepper, bacon frying, water boiling)
  capcut.mp4    «Efectos de sonido para tu próximo video» (metallic riser, ding, iPhone charging, Mac typing, gear, punch stop riser, cinematic impact)
  food_ads.mp4  «Sound Effects Food Ads» (crunch, sizzle, pouring liquid, fizz, bite)
  basicos.mp4   «Efectos de sonido que debes conocer» (whoosh, cash register, riser, iPhone camera, sword draw, pop, cartoon slip, ding)
Los clips traen un tono de fondo grave (su música); los sonidos de cocina y las teclas llevan filtro de graves para quitarlo.
Los cortes (segundos) se ubicaron con el espectrograma y los rótulos de cada clip.
"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, lfilter
from scipy.io import wavfile

SR = 48000
tl = json.load(open(sys.argv[1]))
teclas = json.load(open(sys.argv[2]))
carpeta = sys.argv[5]
N = int((tl['total'] + 0.5) * SR)
rng = np.random.default_rng(11)
ui = np.zeros((N, 2)); coc = np.zeros((N, 2))
T = {t['id']: t for t in tl['tomas']}
_cache = {}


def audio(nombre):
    if nombre not in _cache:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(carpeta, nombre), '-vn', '-ac', '1',
                            '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
        _cache[nombre] = np.frombuffer(p.stdout, np.float32).astype(float)
    return _cache[nombre]


def hp(x, f): b, a = butter(2, f / (SR / 2), 'high'); return lfilter(b, a, x)


def corte(nombre, a, b, fi=0.005, fo=0.03, hpf=None):
    x = audio(nombre)[int(a * SR):int(b * SR)].copy()
    if hpf: x = hp(x, hpf)
    n_in, n_out = int(fi * SR), int(fo * SR)
    x[:n_in] *= np.linspace(0, 1, n_in); x[-n_out:] *= np.linspace(1, 0, n_out)
    return x / (np.abs(x).max() + 1e-9)


def largo(x, d, xf=0.3):
    """repite un sonido continuo (sizzle, vertido) con fundido cruzado hasta durar d segundos"""
    n, c = int(d * SR), int(xf * SR)
    out = x.copy()
    while len(out) < n:
        r = np.linspace(0, 1, c)
        out = np.concatenate([out[:-c], out[-c:] * (1 - r) + x[:c] * r, x[c:]])
    out = out[:n]; f = int(0.25 * SR)
    out[:f] *= np.linspace(0, 1, f); out[-f:] *= np.linspace(1, 0, f)
    return out


def put(buf, sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0: sig, i = sig[-i:], 0
    if i >= N: return
    s = sig[: N - i] * g
    buf[i:i + len(s), 0] += s * (1 - max(pan, 0)); buf[i:i + len(s), 1] += s * (1 + min(pan, 0))


def out_t(toma, src_t):
    x = T[toma]
    return x['inicio'] + (src_t - x['src']) / x['vel']


# ---------- sonidos de la carpeta ----------
TECLAS = [corte('capcut.mp4', s - 0.01, s + 0.07, 0.002, 0.02, hpf=1500) for s in (4.655, 4.77, 4.841, 5.322)]
WHOOSH = corte('basicos.mp4', 0.0, 1.0, 0.01, 0.1)
RISER = corte('basicos.mp4', 2.05, 3.55, 0.05, 0.02)
CAMARA = corte('basicos.mp4', 3.6, 4.05, 0.003, 0.05)
POP = corte('basicos.mp4', 4.9, 5.4, 0.002, 0.08)
DING = corte('basicos.mp4', 6.0, 6.9, 0.002, 0.25)
IMPACTO = corte('capcut.mp4', 7.85, 9.7, 0.003, 0.4)
SIZZLE = corte('food_ads.mp4', 1.7, 4.75, 0.05, 0.05, hpf=900)
VERTIDO = corte('food_ads.mp4', 5.0, 8.8, 0.05, 0.05, hpf=800)
PIMIENTA = corte('cocina.mp4', 2.85, 3.6, 0.01, 0.08, hpf=1200)
TENEDOR = corte('cocina.mp4', 1.9, 2.45, 0.01, 0.08, hpf=1500)   # «mixing w/ fork»: textura para el majado
BACON = corte('cocina.mp4', 3.8, 5.6, 0.05, 0.1, hpf=1200)       # «bacon frying»: se suma a la sartén

# ---------- interfaz ----------
for k in teclas:
    s = TECLAS[rng.integers(len(TECLAS))]
    put(ui, s, k['t'] - 0.01, (0.45 if k['espacio'] else 0.6) * rng.uniform(.85, 1), rng.uniform(-.25, .25))
for c in ('plato', 'pilon', 'majado1', 'pollo', 'moldear', 'banar', 'cierre'):
    put(ui, WHOOSH, T[c]['inicio'] - 0.5, 0.45, rng.uniform(-.3, .3))
for tx in tl['textos']:
    if tx['estilo'] == 'lista':  # la nota del planner entra con whoosh y cada palomita suena con un pop
        put(ui, WHOOSH, tx['desde'] - 0.45, 0.4)
        for it in tx['items']:
            put(ui, POP, it['t'], 0.3)
    elif tx['estilo'] != 'teclas':
        put(ui, POP, tx['desde'], 0.3)
r = T['resultado']['inicio']
put(ui, RISER, r - len(RISER) / SR, 0.45)
put(ui, CAMARA, r, 0.55)          # el destello de la toma = foto
put(ui, IMPACTO, r, 0.35)
put(ui, DING, T['cierre']['inicio'] + 0.05, 0.4)

# ---------- cocina (solo lo que se ve) ----------
put(coc, PIMIENTA, out_t('pimienta', 14.4), 0.7)
for m in ('majado1', 'majado2', 'majado3', 'majado_lento', 'majado4', 'majado5'):
    if m in T:
        put(coc, largo(TENEDOR, T[m]['dur'], 0.15), T[m]['inicio'], 0.25)
put(coc, largo(SIZZLE, T['pollo']['dur']), T['pollo']['inicio'], 0.6)
put(coc, largo(BACON, T['pollo']['dur']), T['pollo']['inicio'], 0.3)
for m in ('banar', 'servir'):
    put(coc, largo(VERTIDO, T[m]['dur']), T[m]['inicio'], 0.15)


def wav(buf, path):
    buf = buf / (np.abs(buf).max() + 1e-9) * 0.9
    wavfile.write(path, SR, (buf * 32767).astype(np.int16))


wav(ui, sys.argv[3]); wav(coc, sys.argv[4])
print('efectos de la carpeta listos')
