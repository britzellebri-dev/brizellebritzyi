"""Efectos de interfaz para el mofongo con voz, con los clips de la carpeta de Drive «Efectos de sonido».
Uso: python3 sfx_voz.py <linea_tiempo.json> <teclas.json> <salida_ui.wav> <carpeta>
Mismos cortes que ../mofongo-receta/sfx_carpeta.py. No lleva sonidos de cocina: ahí manda la voz de Bri.
"""
import json, os, subprocess, sys
import numpy as np
from scipy.signal import butter, lfilter
from scipy.io import wavfile

SR = 48000
tl = json.load(open(sys.argv[1])); teclas = json.load(open(sys.argv[2])); carpeta = sys.argv[4]
N = int((tl['total'] + 0.5) * SR)
rng = np.random.default_rng(7)
ui = np.zeros((N, 2)); _c = {}


def audio(n):
    if n not in _c:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(carpeta, n), '-vn', '-ac', '1', '-ar', str(SR),
                            '-f', 'f32le', '-'], capture_output=True, check=True)
        _c[n] = np.frombuffer(p.stdout, np.float32).astype(float)
    return _c[n]


def corte(n, a, b, fi=0.005, fo=0.03, hpf=None):
    x = audio(n)[int(a * SR):int(b * SR)].copy()
    if hpf:
        bb, aa = butter(2, hpf / (SR / 2), 'high'); x = lfilter(bb, aa, x)
    x[:int(fi * SR)] *= np.linspace(0, 1, int(fi * SR)); x[-int(fo * SR):] *= np.linspace(1, 0, int(fo * SR))
    return x / (np.abs(x).max() + 1e-9)


def put(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0: sig, i = sig[-i:], 0
    if i >= N: return
    s = sig[:N - i] * g
    ui[i:i + len(s), 0] += s * (1 - max(pan, 0)); ui[i:i + len(s), 1] += s * (1 + min(pan, 0))


TECLAS = [corte('capcut.mp4', s - 0.01, s + 0.07, 0.002, 0.02, hpf=1500) for s in (4.655, 4.77, 4.841, 5.322)]
WHOOSH = corte('basicos.mp4', 0.0, 1.0, 0.01, 0.1)
RISER = corte('basicos.mp4', 2.05, 3.55, 0.05, 0.02)
CAMARA = corte('basicos.mp4', 3.6, 4.05, 0.003, 0.05)
POP = corte('basicos.mp4', 4.9, 5.4, 0.002, 0.08)
DING = corte('basicos.mp4', 6.0, 6.9, 0.002, 0.25)

for k in teclas:
    put(TECLAS[rng.integers(len(TECLAS))], k['t'] - 0.01, (0.35 if k['espacio'] else 0.5) * rng.uniform(.85, 1), rng.uniform(-.25, .25))
for tx in tl['textos']:
    if tx['estilo'] == 'lista':
        put(WHOOSH, tx['desde'] - 0.45, 0.4)
        for it in tx['items']:
            put(POP, it['t'], 0.35)
    elif tx['estilo'] == 'notas':
        put(WHOOSH, tx['desde'] - 0.45, 0.3)
    elif tx['estilo'] != 'teclas':
        put(POP, tx['desde'], 0.3)
for c in (8.55, 37.33, 53.93):   # cambios grandes de escena: al pilón, al plato, al caldo
    put(WHOOSH, c - 0.5, 0.3, rng.uniform(-.3, .3))
put(RISER, 44.5 - len(RISER) / SR, 0.3)   # se revela el plato servido
put(CAMARA, 44.5, 0.45)
put(DING, 59.35, 0.4)

ui = ui / (np.abs(ui).max() + 1e-9) * 0.9
wavfile.write(sys.argv[3], SR, (ui * 32767).astype(np.int16))
print('efectos listos')
