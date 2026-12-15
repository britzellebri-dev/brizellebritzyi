"""Las cuatro pistas originales (compuestas por código, libres de derechos)."""
import numpy as np
from audio import (SR, secs, add, silence, kick, clap, rim, hat, shaker, bass, epiano,
                   pad, pluck, marimba, note, reverb, lp, hp, rng, to_stereo)

N = note


def _wrap(x, length):
    """Corta a `length` s sumando la cola al principio (loop sin costura)."""
    n = secs(length)
    out = x[:n].copy()
    tail = x[n:]
    out[: len(tail)] += tail[: n]
    return out


# REEL 01 · lo-fi cálido 80 BPM: los teclados acompañan, el ASMR manda.
def lofi(length):
    bpm = 80
    beat = 60 / bpm
    chords = [["F3", "A3", "C4", "E4"], ["E3", "G3", "B3", "D4"],
              ["D3", "F3", "A3", "C4"], ["C3", "E3", "G3", "B3"]]
    roots = ["F2", "E2", "D2", "C2"]
    bars = int(np.ceil(length / (4 * beat))) + 1
    keys, drums, low = silence(bars * 4 * beat + 3), silence(bars * 4 * beat + 3), silence(bars * 4 * beat + 3)
    for b in range(bars):
        t0 = b * 4 * beat
        c = [N(x) for x in chords[b % 4]]
        add(keys, epiano(c, 4 * beat * 0.95, bright=0.7), t0)
        add(keys, epiano([c[-1] * 2], 0.4, 0.35, bright=0.5), t0 + 2.5 * beat)
        if b >= 1:
            add(low, bass(N(roots[b % 4]), 1.6 * beat), t0)
            add(low, bass(N(roots[b % 4]), 0.8 * beat, 0.7), t0 + 2.5 * beat)
            for k in (0, 2.5):
                add(drums, kick(0.55), t0 + k * beat)
            for k in (1, 3):
                add(drums, rim(0.5), t0 + k * beat)
            for k in range(8):
                sw = 0.08 * beat if k % 2 else 0
                add(drums, hat(0.25 if k % 2 else 0.35), t0 + k * beat / 2 + sw)
    keys = reverb(lp(keys, 3500), 2.2, 0.3)
    mix = keys * 0.9 + low * 0.55 + drums * 0.5
    st = to_stereo(mix, keys, 0.25)
    return st[: secs(length)]


# REEL 02 · marimba juguetona 110 BPM, con un "parón" cómico.
def playful(length, stop_at=None, stop_len=0.55):
    bpm = 110
    beat = 60 / bpm
    prog = [("C4", ["C4", "E4", "G4", "E4"]), ("A3", ["A3", "C4", "E4", "C4"]),
            ("F3", ["F3", "A3", "C4", "A3"]), ("G3", ["G3", "B3", "D4", "B3"])]
    bars = int(np.ceil(length / (4 * beat))) + 1
    T = bars * 4 * beat + 2
    mel, drums, low = silence(T), silence(T), silence(T)
    for b in range(bars):
        t0 = b * 4 * beat
        root, arp = prog[b % 4]
        for k in range(8):
            f = N(arp[k % 4]) * (2 if k in (3, 6) else 1)
            add(mel, marimba(f, 0.8 if k % 2 == 0 else 0.55), t0 + k * beat / 2)
        add(low, pluck(N(root) / 2, 0.45, 1.0), t0)
        add(low, pluck(N(root) / 2 * 1.5, 0.3, 0.7), t0 + 1.5 * beat)
        add(low, pluck(N(root) / 2, 0.45, 0.9), t0 + 2 * beat)
        for k in range(4):
            add(drums, kick(0.6), t0 + k * beat) if k in (0, 2) else add(drums, clap(0.6), t0 + k * beat)
        for k in range(8):
            add(drums, shaker(0.7), t0 + k * beat / 2 + beat / 4)
    mel = reverb(mel, 1.2, 0.18)
    mix = mel * 0.8 + low * 0.7 + drums * 0.55
    if stop_at is not None:
        a, z = secs(stop_at), secs(stop_at + stop_len)
        mix[a:z] *= np.linspace(1, 0, z - a) ** 8
    st = to_stereo(mix, mel, 0.2)
    return st[: secs(length)]


# REEL 03 · deep house elegante 118 BPM con intro filtrada.
def deep_house(length):
    bpm = 118
    beat = 60 / bpm
    chords = [["A3", "C4", "E4", "G4", "B4"], ["F3", "A3", "C4", "E4", "G4"],
              ["C4", "E4", "G4", "B4", "D5"], ["G3", "B3", "D4", "E4", "A4"]]
    roots = ["A1", "F1", "C2", "G1"]
    bars = int(np.ceil(length / (4 * beat))) + 1
    T = bars * 4 * beat + 3
    pads, keys, drums, low = silence(T), silence(T), silence(T), silence(T)
    sc = np.ones(secs(T))
    for b in range(bars):
        t0 = b * 4 * beat
        c = [N(x) for x in chords[b % 4]]
        add(pads, pad(c, 4 * beat + 0.3, 1.0, cutoff=1800), t0)
        intro = b < 2
        outro = b >= bars - 2
        if not intro:
            for k in (0.5, 1.75, 3.0):
                add(keys, epiano(c[1:4], 0.25, 0.55, bright=0.9), t0 + k * beat)
        if not intro and not outro:
            for k in range(4):
                add(drums, kick(0.8, tone=46), t0 + k * beat)
                i = secs(t0 + k * beat)
                n = secs(0.25)
                sc[i:i + n] = np.minimum(sc[i:i + n], 0.45 + 0.55 * np.linspace(0, 1, n) ** 1.5)
                add(drums, hat(0.45, open_=True), t0 + (k + 0.5) * beat)
                add(low, bass(N(roots[b % 4]), 0.4 * beat, 0.9), t0 + (k + 0.5) * beat)
            add(drums, clap(0.35), t0 + beat)
            add(drums, clap(0.35), t0 + 3 * beat)
        for k in range(16):
            add(drums, shaker(0.5 if k % 2 else 0.3), t0 + k * beat / 4)
    pads = reverb(pads, 2.5, 0.35)
    # intro filtrada que se abre en los dos primeros compases
    n_intro = secs(8 * beat)
    lpd = lp(pads, 600)
    w = np.ones(len(pads))
    w[:n_intro] = np.linspace(1, 0, n_intro) ** 2
    pads = lpd * w + pads * (1 - w)
    keys = reverb(keys, 1.8, 0.3)
    sc = sc[: len(pads)]
    mix = pads * 0.7 * sc + keys * 0.6 + low * 0.8 * sc + drums * 0.55
    st = to_stereo(mix, pads + keys, 0.3)
    return st[: secs(length)]


# REEL 04 · arpegio hipnótico 120 BPM, en loop exacto de 8 compases (16 s).
def hypnotic(length=16.0):
    bpm = 120
    beat = 60 / bpm
    arps = [["A3", "C4", "E4", "A4"], ["F3", "A3", "C4", "F4"],
            ["C4", "E4", "G4", "C5"], ["G3", "B3", "D4", "G4"]]
    roots = ["A1", "F1", "C2", "G1"]
    bars = int(round(length / (4 * beat)))
    T = bars * 4 * beat + 3
    arp, drums, low = silence(T), silence(T), silence(T)
    for b in range(bars):
        t0 = b * 4 * beat
        ch = (b // 2) % 4
        for k in range(16):
            f = N(arps[ch][[0, 1, 2, 3, 2, 1, 2, 3][k % 8]])
            add(arp, pluck(f * (2 if k % 8 == 7 else 1), 0.35, 0.8 if k % 4 == 0 else 0.5, damp=0.993), t0 + k * beat / 4)
        for k in range(4):
            add(drums, kick(0.75, tone=48), t0 + k * beat)
            add(low, bass(N(roots[ch]), 0.35 * beat, 0.85), t0 + (k + 0.5) * beat)
            add(drums, hat(0.35, open_=True), t0 + (k + 0.5) * beat)
        for k in range(16):
            add(drums, hat(0.18), t0 + k * beat / 4)
        add(drums, clap(0.4), t0 + beat)
        add(drums, clap(0.4), t0 + 3 * beat)
    arp = reverb(arp, 1.4, 0.25)
    mix = arp * 0.75 + low * 0.75 + drums * 0.55
    mix = _wrap(mix, length)
    arpw = _wrap(arp, length)
    return to_stereo(mix, arpw, 0.25)
