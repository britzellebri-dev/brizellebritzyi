"""Reel de 15 s de la experiencia en Frida's (Coffee Boutique & Thrift Shop).

    RAW=<carpeta con IMG_54xx.MOV> python3 build.py

Sale en entregas/: versión con textos y versión limpia (1080x1920, 30 fps, 15,000 s, -14 LUFS).
Si existe vo/voz.wav (la voz en off grabada), se mezcla al frente y el ASMR/música bajan mientras habla.
Los clips originales (iPhone 4K 60 fps) están en Drive: "Videos de Frida Collab".
"""
import os, subprocess, json
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('RAW', os.path.join(HERE, 'raw'))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
ENT = os.path.join(HERE, 'entregas'); os.makedirs(ENT, exist_ok=True)
FPS, W, H, DUR, SR = 30, 1080, 1920, 15.0, 48000

# (clip, inicio en el original, duración en el reel, velocidad, zoom inicial->final, ganancia del sonido original)
# velocidad 0.5 = cámara lenta real (60 fps del iPhone -> 30 fps).
EDL = [
    # 0-3 GANCHO: bizcocho + café
    ('IMG_5449', 15.10, 1.50, 0.5, (1.12, 1.03), 1.0, 0.0),   # la cuchara entra al bizcocho, el café al lado (encuadre a la izquierda)
    ('IMG_5449',  7.15, 1.50, 0.5, (1.05, 1.16), 1.0, 0.3),   # el bocado sube, con el cafecito detrás
    # 3-6 EXPERIENCIA: llegada y local
    ('IMG_5460',  0.00, 0.75, 1.0, (1.00, 1.06), 0.6),   # fachada con el mural de Frida
    ('IMG_5460',  4.25, 0.75, 1.0, (1.04, 1.10), 0.6),   # se abre la puerta
    ('IMG_5460',  9.00, 0.75, 1.0, (1.00, 1.06), 0.6),   # el salón con el cerezo
    ('IMG_5460', 13.55, 0.75, 1.0, (1.06, 1.00), 0.6),   # pared de Frida's y el arbolito
    # 6-10 ANTOJO
    ('IMG_5450',  0.00, 1.25, 0.5, (1.12, 1.02), 0.9),   # café frío sobre el posavasos de cappuccino
    ('IMG_5449', 12.00, 1.25, 0.5, (1.10, 1.22), 1.0),   # cuchara en el bizcocho (ASMR)
    ('IMG_5441',  0.00, 0.75, 1.0, (1.04, 1.12), 0.6),   # el Coffee Bar
    ('IMG_5469',  5.00, 0.75, 1.0, (1.08, 1.00), 0.7),   # el café de Frida's sale de la caja
    # 10-13 VIBE
    ('IMG_5450',  4.60, 1.25, 1.0, (1.00, 1.06), 0.7),   # brindis con el café hacia la ventana
    ('IMG_5441',  5.10, 0.75, 1.0, (1.06, 1.12), 0.6),   # boutique: camisas y gorras de Frida's
    ('IMG_5460',  6.40, 1.00, 1.0, (1.00, 1.05), 0.6),   # el salón completo
    # 13-15 CIERRE
    ('IMG_5450',  7.00, 2.00, 0.5, (1.00, 1.08), 0.7),   # el café en alto con las montañas
]
assert abs(sum(e[2] for e in EDL) - DUR) < 1e-6, sum(e[2] for e in EDL)

# Color cálido, limpio y real: un toque de contraste, medios tonos un pelín cálidos, nitidez suave.
GRADE = ("eq=contrast=1.06:saturation=1.06:gamma=0.98,"
         "colorbalance=rm=0.025:gm=0.005:bm=-0.03:rh=0.01:bh=-0.015,"
         "unsharp=5:5:0.45:5:5:0.0,vignette=angle=PI/5.5")

def run(cmd):
    subprocess.run(cmd, check=True)

def bounds():
    """Inicio y número de fotogramas de cada toma, cuadrados a la rejilla de 30 fps (total exacto: 450)."""
    out, t = [], 0.0
    for e in EDL:
        a, b = int(round(t * FPS)), int(round((t + e[2]) * FPS)); out.append((a / FPS, b - a)); t += e[2]
    return out

def render_segments():
    files = []
    for i, (e, (t, n)) in enumerate(zip(EDL, bounds())):
        clip, ss, d, speed, (z0, z1) = e[:5]; ax = e[6] if len(e) > 6 else 0.5
        d = n / FPS; src = os.path.join(RAW, clip + '.MOV')
        o = os.path.join(OUT, f'seg{i:02d}.mp4'); files.append(o)
        # zoom animado: escala por fotograma y recorte central a 1080x1920
        z = f"({z0}+({z1}-{z0})*min(n/{max(n-1,1)},1))"
        ease = f"({z0}+({z1}-{z0})*(1-pow(1-min(n/{max(n-1,1)},1),2)))"
        vf = (f"fps=60,setpts={1/speed:.4f}*(PTS-STARTPTS),fps={FPS},"
              f"scale=w='trunc({W}*{ease}/2)*2':h='trunc({H}*{ease}/2)*2':eval=frame:flags=bicubic,"
              f"crop={W}:{H}:x='(iw-{W})*{ax}':y='(ih-{H})/2',{GRADE},format=yuv420p")
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss}', '-t', f'{d*speed+0.3}', '-i', src,
             '-vf', vf, '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14',
             '-r', str(FPS), o])
        print(f'{t:5.2f}-{t+d:5.2f}  {clip} @{ss}s x{speed}')
    lst = os.path.join(OUT, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{f}'\n" for f in files))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
         os.path.join(OUT, 'video.mp4')])

# ---------------------------------------------------------------- sonido
def load(clip, ss, d):
    """Sonido original en tiempo real (aunque la imagen vaya en cámara lenta) para que el ASMR suene natural."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss}', '-t', f'{d}', '-i', os.path.join(RAW, clip + '.MOV'),
                          '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(round(d * SR))
    return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]

def t_(d): return np.arange(int(round(d * SR))) / SR
def add(buf, x, t, g=1.0):
    i = int(round(t * SR)); x = x[:max(0, len(buf) - i)]
    if x.ndim == 1: x = np.stack([x, x], 1)
    buf[i:i + len(x)] += x * g

def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for k in range(len(x)): s = (1 - a) * x[k] + a * s; y[k] = s
    return y

def build_audio(with_vo):
    N = int(DUR * SR)
    asmr, mus, fx, vo = (np.zeros((N, 2), np.float32) for _ in range(4))
    # 1) sonido original de cada toma, con fundidos cortos en cada corte
    for e, (t, n) in zip(EDL, bounds()):
        clip, ss, g, d = e[0], e[1], e[5], n / FPS
        x = load(clip, ss, d)
        f = int(0.03 * SR); ramp = np.linspace(0, 1, f)[:, None]
        x[:f] *= ramp; x[-f:] *= ramp[::-1]
        add(asmr, x, t, g)
    # filtro de graves (viento/ruido de fondo) y nivel
    hp = asmr - np.stack([onepole_lp(asmr[:, 0], 110), onepole_lp(asmr[:, 1], 110)], 1)
    asmr = (hp / (np.sqrt(np.mean(hp ** 2)) + 1e-9) * 0.06).astype(np.float32)

    # 2) música: beat moderno y cálido a 120 bpm (cortes en la rejilla de 1/16)
    bpm = 120; beat = 60 / bpm; rng = np.random.default_rng(7)
    def kick():
        tt = t_(0.35); f = 45 + 90 * np.exp(-tt * 28)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * 0.9
    def clap():
        tt = t_(0.18); nz = rng.standard_normal(len(tt))
        nz = nz - np.concatenate([[0], nz[:-1]]) * 0.6
        return nz * np.exp(-tt * 22) * 0.25
    def hat():
        tt = t_(0.05); nz = rng.standard_normal(len(tt)); nz = np.diff(np.concatenate([[0], nz]))
        return nz * np.exp(-tt * 90) * 0.08
    def note(f, d, v):
        tt = t_(d); env = np.minimum(1, tt / 0.02) * np.exp(-tt * 1.6)
        return (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.12 * np.sin(6 * np.pi * f * tt)) * env * v
    def pad(fs, d, v):
        tt = t_(d); env = np.minimum(1, tt / 0.25) * np.minimum(1, (d - tt) / 0.3)
        return sum(np.sin(2 * np.pi * f * tt + k) for k, f in enumerate(fs)) * env * v / len(fs)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[65, 69, 72, 76], [64, 67, 71, 74], [62, 65, 69, 72], [60, 64, 67, 71]]   # Fmaj7 Em7 Dm7 Cmaj7
    bass = [41, 40, 38, 36]
    bars = int(DUR / (4 * beat)) + 1
    for b in range(bars):
        t0 = b * 4 * beat; ch = prog[b % 4]
        add(mus, pad([hz(m) for m in ch], 4 * beat, 0.16), t0)
        add(mus, note(hz(bass[b % 4]), 1.6, 0.30), t0); add(mus, note(hz(bass[b % 4]), 0.9, 0.22), t0 + 2.5 * beat)
        for k in range(8):                                     # arpegio suave estilo pluck
            add(mus, note(hz(ch[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12), 0.35, 0.05), t0 + k * beat / 2)
        if t0 >= 2.9:                                          # el beat entra después del gancho
            for k in (0, 1.75, 2.5): add(mus, kick(), t0 + k * beat)
            for k in (1, 3): add(mus, clap(), t0 + k * beat)
            for k in range(8): add(mus, hat(), t0 + k * beat / 2 + 0.25 * beat * (k % 2))
    mus = (mus / (np.abs(mus).max() + 1e-9) * 0.35).astype(np.float32)

    # 3) efectos discretos solo en los cambios de sección
    def whoosh(d=0.35):
        tt = t_(d); nz = rng.standard_normal(len(tt)).astype(np.float32)
        env = np.sin(np.pi * tt / d) ** 2
        return onepole_lp(nz, 2500) * env * 0.35
    for tc in (3.0, 6.0, 10.0, 13.0): add(fx, whoosh(), tc - 0.2)
    tt = t_(1.2); add(fx, np.sin(2 * np.pi * hz(84) * tt) * np.exp(-tt * 3) * 0.05 + np.sin(2 * np.pi * hz(91) * tt) * np.exp(-tt * 3) * 0.03, 13.05)

    # 4) voz en off (si ya llegó): al frente, con ducking del resto
    duck = np.ones(N, np.float32)
    if with_vo:
        x, sr = sf.read(os.path.join(HERE, 'vo', 'voz.wav'), dtype='float32')
        if x.ndim > 1: x = x.mean(1)
        if sr != SR: x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x).astype(np.float32)
        x = x - onepole_lp(x, 90); x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.10
        add(vo, x, float(os.environ.get('VO_OFFSET', '0.15')))
        env = np.convolve(np.abs(vo[:, 0]), np.ones(int(.2 * SR)) / int(.2 * SR), 'same')
        duck = 1 - 0.6 * np.clip(env / (env.max() + 1e-9) * 4, 0, 1)

    # el gancho deja el ASMR solo y la música entra suave
    mus_env = np.clip(np.arange(N) / SR / 1.2, 0.25, 1).astype(np.float32)
    mix = vo + (asmr * 1.0 + fx * 0.8) * duck[:, None] + mus * (0.55 * mus_env * duck)[:, None]
    fo = int(0.35 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.8
    p = os.path.join(OUT, 'mix.wav'); sf.write(p, mix.astype(np.float32), SR, subtype='PCM_24'); return p

def loudnorm_filter(wav):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                        '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    return (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")

def deliver(mixwav, name, ass=None):
    vf = ['-vf', f"ass={ass}:fontsdir={os.path.join(HERE, 'fonts')}"] if ass else []
    run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(OUT, 'video.mp4'), '-i', mixwav, *vf,
         '-af', loudnorm_filter(mixwav), '-ar', '48000',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
         '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '256k', '-t', f'{DUR}', os.path.join(ENT, name)])

if __name__ == '__main__':
    if os.environ.get('SKIP_VIDEO') != '1': render_segments()
    with_vo = os.path.exists(os.path.join(HERE, 'vo', 'voz.wav'))
    m = build_audio(with_vo)
    deliver(m, 'Fridas_Reel-Bizcocho-Cafe_Textos_9x16.mp4', os.path.join(HERE, 'subtitulos.ass'))
    deliver(m, 'Fridas_Reel-Bizcocho-Cafe_Limpia_9x16.mp4')
    print('voz en off:', 'sí' if with_vo else 'pendiente (vo/voz.wav)')
