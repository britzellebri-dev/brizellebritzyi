"""Base musical suave para «Steak y papas» -> build/musica.wav (48 kHz, estéreo).

Va muy por debajo del ASMR: guitarra de nailon (Karplus-Strong) con acordes cálidos,
bombo sordo y shaker suave a 90 BPM. Los cortes del vídeo caen en la rejilla de
corcheas de este tempo (1/3 s), así que la música y los cortes respiran juntos.
Uso: python3 musica.py <duración_en_segundos> <salida.wav>
"""
import sys
import numpy as np
import soundfile as sf

SR = 48000
BPM = 90
BEAT = 60 / BPM
rng = np.random.default_rng(7)

NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def hz(n):
    name, octave = n[:-1], int(n[-1])
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def pluck(f, dur, bright=0.5):
    """Cuerda de nailon: Karplus-Strong con filtro de pérdida suave."""
    n = int(dur * SR)
    period = max(2, int(round(SR / f)))
    buf = rng.uniform(-1, 1, period)
    # excitación más oscura: suavizar la ráfaga inicial
    for _ in range(3):
        buf = 0.5 * (buf + np.roll(buf, 1))
    out = np.empty(n, np.float32)
    decay = 0.996 + 0.003 * (1 - bright)
    idx = 0
    for i in range(n):
        j = idx % period
        nxt = (idx + 1) % period
        v = buf[j]
        buf[j] = decay * (bright * v + (1 - bright) * 0.5 * (v + buf[nxt]))
        out[i] = v
        idx += 1
    env = np.minimum(1, np.arange(n) / (0.004 * SR))
    return out * env


def kick(dur=0.35):
    t = np.arange(int(dur * SR)) / SR
    f = 52 + 60 * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) * np.exp(-t / 0.12)).astype(np.float32)


def shaker(dur=0.06):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    x = np.diff(x, prepend=0)          # paso alto sencillo
    t = np.arange(n) / SR
    return (x * np.exp(-t / 0.018) * 0.25).astype(np.float32)


def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    buf[i:i + len(x), 0] += x * g * l
    buf[i:i + len(x), 1] += x * g * r


def lowpass(x, a):
    y = np.empty_like(x)
    acc = np.zeros(x.shape[1:], x.dtype)
    for i in range(len(x)):
        acc = acc + a * (x[i] - acc)
        y[i] = acc
    return y


def main(dur, out):
    n = int(dur * SR)
    mus = np.zeros((n, 2), np.float32)
    # Am9 - Fmaj7 - Cmaj7 - G6: cálido, sin dramatismo
    chords = [['A2', 'E3', 'G3', 'B3', 'C4'], ['F2', 'C3', 'E3', 'A3', 'C4'],
              ['C3', 'G3', 'B3', 'E4', 'G4'], ['G2', 'D3', 'E3', 'B3', 'D4']]
    cache = {}

    def note(nn, d, b):
        key = (nn, d, b)
        if key not in cache:
            cache[key] = pluck(hz(nn), d, b)
        return cache[key]

    bar = 4 * BEAT
    t = 0.0
    k = 0
    while t < dur:
        c = chords[k % 4]
        # rasgueo suave en el tiempo 1 y arpegio ligero en corcheas
        for j, nn in enumerate(c):
            add(mus, note(nn, 2.6, 0.35), t + j * 0.018, 0.22, -0.25 + 0.12 * j)
        arp = [c[2], c[3], c[4], c[3], c[2], c[3], c[4], c[3]]
        for s in range(1, 8):
            add(mus, note(arp[s], 1.2, 0.45), t + s * BEAT / 2, 0.10, 0.3 if s % 2 else -0.3)
        t += bar
        k += 1
    # ritmo: bombo en 1 y 3, shaker en las corcheas (entra al segundo compás)
    kk = kick()
    beat = 0
    t = 0.0
    while t < dur:
        if beat % 2 == 0:
            add(mus, kk, t, 0.32)
        if t >= bar:
            add(mus, shaker(), t + BEAT / 2, 0.20, 0.35)
            add(mus, shaker(), t, 0.10, -0.35)
        t += BEAT
        beat += 1
    mus = lowpass(mus, 0.35)              # oscuro, que no compita con el chisporroteo
    fi, fo = int(0.6 * SR), int(1.2 * SR)
    mus[:fi] *= np.linspace(0, 1, fi)[:, None]
    mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mus /= np.abs(mus).max() + 1e-9
    sf.write(out, mus * 0.8, SR)


if __name__ == '__main__':
    main(float(sys.argv[1]), sys.argv[2])
