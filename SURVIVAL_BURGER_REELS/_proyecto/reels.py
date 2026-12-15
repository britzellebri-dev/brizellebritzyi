import sys, os, numpy as np, wave
from concurrent.futures import ThreadPoolExecutor
from engine import *

OUT = '/home/user/brizellebritzyi/SURVIVAL_BURGER_REELS'
WK = f'{S}/work'
os.makedirs(OUT, exist_ok=True); os.makedirs(WK, exist_ok=True)
WHITE = (255, 255, 255)

def build(name, shots):
    parts = []
    jobs = []
    for i, sh in enumerate(shots):
        p = f'{WK}/{name}_{i:02d}.mkv'; parts.append(p)
        src, t_in, d = sh[:3]; kw = sh[3] if len(sh) > 3 else {}
        jobs.append((p, src, t_in, d, kw))
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda j: seg(j[0], j[1], j[2], j[3], **j[4]), jobs))
    base = f'{WK}/{name}_base.mkv'; concat(parts, base)
    starts = np.cumsum([0] + [s[2] for s in shots])
    return base, starts

def whoosh_track(path, times, total, gain=0.18):
    SR = 48000; n = int(total * SR); buf = np.zeros(n); rng = np.random.default_rng(3)
    from scipy.signal import butter, lfilter
    for t in times:
        m = int(0.32 * SR); tt = np.arange(m) / m
        nz = rng.standard_normal(m)
        b, a = butter(2, [600 / 24000, 5000 / 24000], 'band'); nz = lfilter(b, a, nz)
        e = np.sin(np.pi * tt) ** 3
        i = int((t - 0.16) * SR); i = max(i, 0)
        seg_ = (nz * e * gain)[: n - i]; buf[i:i + len(seg_)] += seg_
    st = np.stack([buf, buf], 1)
    d = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())

def add_sfx(base, sfx, out):
    run(f'ffmpeg -v error -y -i "{base}" -i "{sfx}" -filter_complex "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]" '
        f'-map 0:v -map "[a]" -c:v copy -c:a pcm_s16le "{out}"')

def T(name, *a, **k): return text_png(f'{WK}/{name}.png', *a, **k)

# =====================================================================
def reel1():
    """EL BURGER QUE TE HACE SALIVAR — ASMR sensorial."""
    shots = [
        ('IMG_8006.MOV', 1.0, 2.05, dict(speed=0.5, z0=1.45, z1=1.75, cx=0.30, cy=0.74, vol=1.3)),
        ('IMG_7986.MOV', 0.6, 1.36, dict(z0=1.2, z1=1.32, cy=0.62)),
        ('IMG_7995.MOV', 0.0, 1.36, dict(speed=0.75, z0=1.3, z1=1.45, cx=0.45, cy=0.58, vol=1.2)),
        ('IMG_8004.MOV', 0.6, 0.9, dict(z0=1.45, z1=1.55, cx=0.4, cy=0.72)),
        ('IMG_8005.MOV', 0.0, 1.36, dict(z0=1.3, z1=1.42, cx=0.45, cy=0.56)),
        ('IMG_8006.MOV', 2.2, 1.36, dict(speed=0.6, z0=1.25, z1=1.4, cx=0.45, cy=0.66, vol=1.2)),
        ('IMG_8007.MOV', 5.3, 1.36, dict(z0=1.15, z1=1.25, cy=0.45)),
        ('IMG_8008.MOV', 0.0, 1.36, dict(z0=1.15, z1=1.25, cy=0.42)),
        ('IMG_8009.MOV', 0.9, 1.2, dict(speed=1.2, z0=1.15, z1=1.25, cx=0.55, cy=0.62)),
        ('IMG_8011.MOV', 1.2, 1.36, dict(z0=1.1, z1=1.2, cy=0.55)),
        ('IMG_8013.MOV', 4.2, 1.8, dict(speed=1.25, z0=1.05, z1=1.18)),
        ('IMG_8015.MOV', 0.3, 1.0, dict(z0=1.1, z1=1.2, cy=0.4)),
        ('IMG_8014.MOV', 1.0, 2.2, dict(speed=0.75, z0=1.0, z1=1.12)),
        ('IMG_8016.MOV', 0.5, 3.2, dict(z0=1.0, z1=1.1)),
    ]
    base, st = build('r1', shots); D = st[-1]
    ov = [
        (T('r1_hook', [('Súbele el volumen', 'bold', 84, WHITE, None),
                       ('y aguanta las ganas… si puedes', 'semi', 50, SAND, None)], 300), 0.05, 2.0, 'up'),
        (T('r1_l1', ['Sazonada y a la parrilla'], 1330, kind='semi', size=46, pill=NAVY + (230,)), st[1] + .1, st[4] - .1, 'up'),
        (T('r1_l2', ['Queso que se derrite'], 1330, kind='semi', size=46, pill=NAVY + (230,)), st[4] + .1, st[6] - .1, 'up'),
        (T('r1_l3', ['Salsas, lechuga y tomate'], 1330, kind='semi', size=46, pill=NAVY + (230,)), st[6] + .1, st[9] - .1, 'up'),
        (T('r1_l4', ['Bacon'], 1330, kind='semi', size=46, pill=NAVY + (230,)), st[9] + .1, st[10] - .05, 'up'),
        (T('r1_cta', [('¿La compartes', 'bold', 76, WHITE, None), ('o es toda tuya?', 'bold', 76, WHITE, None),
                      ('Te leo en los comentarios · Survival Bistro Bar', 'semi', 40, SAND, None)], 280), st[13] + .1, D - .05, 'up'),
    ]
    final = f'{OUT}/SURVIVAL_BURGER_REEL_01.mp4'
    finish(base, final, ov, music=f'{WK}/m1.wav', music_db=-17, clean_out=f'{OUT}/clean/SURVIVAL_BURGER_REEL_01_SIN_TEXTO.mp4')
    return final

# =====================================================================
def reel2():
    """FOOD COMMERCIAL — cinematográfico, slow motion, cierre con letrero Survival."""
    C = dict(grade='cine')
    shots = [
        ('IMG_8025.MOV', 0.0, 3.0, dict(speed=0.5, z0=1.0, z1=1.12, cy=0.35, fadein=0.5, **C)),
        ('IMG_7986.MOV', 0.0, 1.67, dict(speed=0.6, z0=1.15, z1=1.25, cy=0.62, **C)),
        ('IMG_7995.MOV', 0.3, 1.67, dict(speed=0.5, z0=1.4, z1=1.55, cx=0.45, cy=0.58, **C)),
        ('IMG_8004.MOV', 0.5, 1.67, dict(speed=0.6, z0=1.35, z1=1.5, cx=0.4, cy=0.72, **C)),
        ('IMG_8005.MOV', 2.0, 1.67, dict(speed=0.5, z0=1.3, z1=1.45, cx=0.45, cy=0.5, **C)),
        ('IMG_8006.MOV', 1.0, 1.67, dict(speed=0.5, z0=1.5, z1=1.7, cx=0.3, cy=0.74, **C)),
        ('IMG_8008.MOV', 2.9, 1.25, dict(speed=0.8, z0=1.15, z1=1.25, cx=0.6, cy=0.6, **C)),
        ('IMG_8011.MOV', 1.2, 1.67, dict(speed=0.6, z0=1.1, z1=1.22, cy=0.55, **C)),
        ('IMG_8013.MOV', 4.3, 1.67, dict(speed=0.7, z0=1.05, z1=1.15, **C)),
        ('IMG_8015.MOV', 0.4, 1.25, dict(speed=0.5, z0=1.1, z1=1.2, cy=0.4, **C)),
        ('IMG_8026.MOV', 0.0, 2.5, dict(speed=0.6, z0=1.0, z1=1.06, **C)),
        ('IMG_8041.MOV', 0.0, 4.2, dict(speed=1.2, z0=1.0, z1=1.0, grade='out', fadeout=0.6)),
    ]
    base, st = build('r2', shots); D = st[-1]
    P = lambda t, s=64: [(t, 'play', s, SAND, 500)]
    ov = [
        (T('r2_t0', P('Detalle por detalle.', 70), 330), 0.4, 2.9, 'fade'),
        (T('r2_t1', P('Fuego.'), 330), st[2] + .15, st[4] - .1, 'fade'),
        (T('r2_t2', P('Queso.'), 330), st[4] + .15, st[6] - .1, 'fade'),
        (T('r2_t3', P('Bacon.'), 330), st[7] + .15, st[8] - .1, 'fade'),
        (T('r2_t4', P('Y el toque final.'), 330), st[9] + .1, st[10] + 1.0, 'fade'),
        (T('r2_end', [('Un lugar para sobrevivir.', 'play', 58, WHITE, 500),
                      ('Survival Bistro Bar', 'semi', 40, SAND, None)], 1500), st[11] + 1.2, D - .1, 'fade'),
    ]
    final = f'{OUT}/SURVIVAL_BURGER_REEL_02.mp4'
    finish(base, final, ov, music=f'{WK}/m2.wav', music_db=-13, clean_out=f'{OUT}/clean/SURVIVAL_BURGER_REEL_02_SIN_TEXTO.mp4')
    return final

# =====================================================================
def reel3():
    """POV — el tenedor recorre Survival y aterriza en el burger."""
    O = dict(grade='out')
    shots = [
        ('IMG_8045.MOV', 3.4, 1.0, dict(z0=1.12, z1=1.2, **O)),
        ('IMG_8032.MOV', 0.6, 1.0, dict(speed=1.5, **O)),
        ('IMG_8030.MOV', 0.45, 1.0, dict(speed=1.1, **O)),
        ('IMG_8027.MOV', 0.0, 1.0, dict(speed=0.9, **O)),
        ('IMG_8033.MOV', 1.25, 1.0, dict(speed=0.85, **O)),
        ('IMG_8044.MOV', 0.35, 2.0, dict(speed=1.1, **O)),
        ('IMG_8044.MOV', 2.6, 1.5, dict(z0=1.0, z1=1.22, cx=0.55, cy=0.6, **O)),
        ('IMG_8045.MOV', 0.4, 2.0, dict(speed=1.1, z0=1.05, z1=1.12, **O)),
        ('IMG_8041.MOV', 0.9, 4.0, dict(z0=1.0, z1=1.0, **O)),
    ]
    base, st = build('r3', shots); D = st[-1]
    whoosh_track(f'{WK}/r3_sfx.wav', [st[i] for i in range(1, 6)], D)
    base2 = f'{WK}/r3_base2.mkv'; add_sfx(base, f'{WK}/r3_sfx.wav', base2)
    ov = [
        (T('r3_hook', [('POV: tu tenedor ya sabe', 'bold', 70, WHITE, None),
                       ('lo que vas a pedir', 'bold', 70, WHITE, None)], 300), 0.05, st[4], 'up'),
        (T('r3_t1', [('…y aterriza aquí', 'bold', 70, WHITE, None)], 300), st[5] + 0.6, st[7], 'up'),
        (T('r3_t2', ['Burger + papas, en Survival'], 1330, kind='semi', size=46, pill=NAVY + (230,)), st[7] + .1, st[8] - .05, 'up'),
        (T('r3_cta', [('¿Con quién vienes?', 'bold', 72, WHITE, None),
                      ('Etiquétalo aquí abajo', 'semi', 48, SAND, None)], 820), st[8] + .2, D - .05, 'up'),
    ]
    final = f'{OUT}/SURVIVAL_BURGER_REEL_03.mp4'
    finish(base2, final, ov, music=f'{WK}/m3.wav', music_db=-15, clean_out=f'{OUT}/clean/SURVIVAL_BURGER_REEL_03_SIN_TEXTO.mp4')
    return final

# =====================================================================
R4_STOP, R4_DROP = 2.7, 7.1
def reel4():
    """EXPERIMENTAL — expectativa vs realidad al revés: de gomita a burger real."""
    shots = [
        ('IMG_7984.MOV', 0.0, 1.5, dict(z0=1.3, z1=1.45, cx=0.5, cy=0.45)),
        ('IMG_7998.MOV', 0.1, 1.2, dict(z0=1.8, z1=2.1, cx=0.6, cy=0.5)),
        ('IMG_8023.MOV', 0.0, 3.0, dict(speed=1.5, z0=1.05, z1=1.15, vol=1.3)),
        ('IMG_8018.MOV', 11.2, 1.4, dict(z0=1.0, z1=1.08, flash_end=True, vol=1.2)),
        ('IMG_8019.MOV', 0.4, 1.8, dict(z0=1.0, z1=1.3, cy=0.55)),
        ('IMG_8025.MOV', 0.0, 1.8, dict(speed=0.5, z0=1.0, z1=1.08, cy=0.35)),
        ('IMG_8011.MOV', 1.2, 0.9, dict(z0=1.1, z1=1.18, cy=0.55)),
        ('IMG_8006.MOV', 1.0, 0.9, dict(speed=0.5, z0=1.5, z1=1.65, cx=0.3, cy=0.74)),
        ('IMG_8015.MOV', 0.3, 0.9, dict(z0=1.1, z1=1.2, cy=0.4)),
        ('IMG_8044.MOV', 2.6, 2.8, dict(z0=1.0, z1=1.15, cx=0.55, cy=0.6, grade='out')),
    ]
    base, st = build('r4', shots); D = st[-1]
    ov = [
        (T('r4_t0', [('Pedí una burger…', 'bold', 76, WHITE, None)], 300), 0.05, st[1], 'up'),
        (T('r4_t1', [('y me trajeron ESTO', 'bold', 76, WHITE, None)], 300), st[1] + .05, st[2], 'up'),
        (T('r4_t2', [('Chef: "dame un segundo"', 'bold', 66, WHITE, None)], 300), st[2] + .2, st[3] + .2, 'up'),
        (T('r4_t3', [('AHORA SÍ', 'bold', 120, WHITE, None)], 320), st[4] + .05, st[5] + .3, 'up'),
        (T('r4_t4', [('Carne, queso, bacon,', 'semi', 50, WHITE, None), ('lechuga y tomate', 'semi', 50, WHITE, None)], 1300,
           pill=NAVY + (225,)), st[6] + .05, st[9] - .05, 'up'),
        (T('r4_cta', [('¿Gomita o la de verdad?', 'bold', 66, WHITE, None),
                      ('Comenta y ven por la tuya a Survival', 'semi', 42, SAND, None)], 300), st[9] + .1, D - .05, 'up'),
    ]
    final = f'{OUT}/SURVIVAL_BURGER_REEL_04.mp4'
    finish(base, final, ov, music=f'{WK}/m4.wav', music_db=-15, clean_out=f'{OUT}/clean/SURVIVAL_BURGER_REEL_04_SIN_TEXTO.mp4')
    return final, st

if __name__ == '__main__':
    os.makedirs(f'{OUT}/clean', exist_ok=True)
    for r in sys.argv[1:]:
        print(r, globals()[r]())
