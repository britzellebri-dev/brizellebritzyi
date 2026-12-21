"""Terreno en Aguada · edición vertical 9:16.

  CLIPS=<carpeta con los clips originales> RES=2160 python3 edit.py [--limpia]  ->  out/picture.mp4 (o out/picture_limpia.mp4)

Toda la imagen se arma aquí, fotograma a fotograma (30 fps): selección y reorden de tomas, punch-ins, speed ramp +
whip al dron, cámara lenta con fundido de fotogramas, corrección de color suave, subtítulos minimalistas,
cifras cinéticas (937 m² / $60,000) y tarjeta final. RES=2160 -> 2160x3840 (4K), RES=1080 -> 1080x1920.
Los textos y gráficos se dibujan a la resolución de salida (nítidos en 4K). Coordenadas de diseño en base 1080x1920.
El sonido se arma en mix.py.
"""
import os, sys, subprocess, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
LIMPIA = '--limpia' in sys.argv
W = int(os.environ.get('RES', '2160')); H = W * 16 // 9; K = W / 1080; FPS = 30
DUR = 17.6
FONT = os.path.join(HERE, 'fonts', 'Poppins-SemiBold.ttf')

NEGRO = (15, 15, 15); BEIGE = (232, 216, 181); BLANCO = (247, 245, 242); DORADO = (200, 169, 106)

CLIPS = os.environ.get('CLIPS', os.path.join(HERE, 'src', 'clips'))
def probe(path):
    st = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate',
                                    '-of', 'json', path], capture_output=True, check=True).stdout)['streams'][0]
    w, h = st['width'], st['height']; a, b = map(int, st['r_frame_rate'].split('/'))
    if w > h: w, h = h, w            # los .MOV del iPhone vienen rotados; ffmpeg los endereza al decodificar
    return w, h, a / b

# ---------------------------------------------------------------- tomas (T = tiempo del video final, s = tiempo en el clip)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, x): return a + (b - a) * x

def th_zoom(t):           # punch-ins sobre la frase del gancho
    if t < .74: return lerp(1.0, 1.03, t / .74)
    if t < 2.92: return lerp(1.13, 1.16, (t - .74) / 2.18)
    if t < 3.96: return lerp(1.03, 1.05, (t - 2.92) / 1.04)
    return lerp(1.15, 1.17, (t - 3.96) / .9)

HABLA = '8938.mp4'       # Bri a cámara (720p); su audio coincide con el borrador desplazado 1,07 s
DRON = 'auth.mp4'        # dron (720p, trae texto quemado abajo: se reencuadra desde arriba)
REC = 'IMG_8621.MOV'     # recorrido del terreno, 4K 60 fps
O = 1.07
SHOTS = [  # c = centro del zoom en coordenadas 1080x1920
    dict(n='presentadora', f=HABLA, T0=0.00, T1=4.62, s0=0.00 + O, s1=4.62 + O, z=lambda u, T: th_zoom(T), c=(540, 1240)),
    dict(n='ramp', f=HABLA, T0=4.62, T1=4.86, s0=4.62 + O, s1=5.10 + O, z=lambda u, T: 1.17 + .05 * u, c=(540, 1240), blur=2),
    dict(n='dron', f=DRON, T0=4.86, T1=6.86, s0=0.20, s1=2.20, z=lambda u, T: lerp(1.32, 1.40, ease(u)), c=(540, 0)),
    dict(n='calle', f=REC, T0=6.86, T1=7.43, s0=0.00, s1=0.57, z=lambda u, T: lerp(1.04, 1.08, u), c=(540, 960)),
    dict(n='terreno-lomas', f=REC, T0=7.43, T1=9.17, s0=12.20, s1=13.94, z=lambda u, T: lerp(1.02, 1.07, u), c=(540, 960)),
    dict(n='terreno-arbol', f=REC, T0=9.17, T1=10.65, s0=7.40, s1=8.62,           # cámara lenta suave (60 fps)
         z=lambda u, T: lerp(1.0, 1.02, u) if T < 9.45 else lerp(1.12, 1.16, (T - 9.45) / 1.2), c=(540, 1000)),
    dict(n='acceso', f=REC, T0=10.65, T1=12.45, s0=1.60, s1=3.40, z=lambda u, T: lerp(1.03, 1.09, u), c=(540, 960)),
    dict(n='terreno-vista', f=REC, T0=12.45, T1=14.15, s0=4.00, s1=5.70, z=lambda u, T: lerp(1.08, 1.02, u), c=(540, 900)),
    dict(n='cierre', f=REC, T0=14.15, T1=DUR, s0=14.40, s1=15.80, z=lambda u, T: lerp(1.10, 1.22, ease(u)), c=(540, 960)),
]

def decode(sh):
    path = os.path.join(CLIPS, sh['f']); sw, shh, fps = probe(path)
    n0 = max(0, int(math.floor(sh['s0'] * fps)) - 1); n1 = int(math.ceil(sh['s1'] * fps)) + 2
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{n0 / fps:.4f}', '-i', path, '-frames:v', str(n1 - n0),
           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    sh['fps'] = fps; sh['size'] = (sw, shh)
    return n0, np.frombuffer(raw, np.uint8).reshape(-1, shh, sw, 3)

def frame_at(shot, s):
    n0, fr = shot['frames']; x = s * shot['fps'] - n0; i = int(math.floor(x)); f = x - i
    i = min(max(i, 0), len(fr) - 1); j = min(i + 1, len(fr) - 1)
    if shot.get('blur'):       # speed ramp: mezcla de fotogramas = desenfoque de movimiento
        return np.mean([fr[min(i + k, len(fr) - 1)].astype(np.float32) for k in range(shot['blur'] + 1)], 0).astype(np.uint8)
    if f < .08 or f > .92 or i == j: return fr[i if f < .5 else j]
    return (fr[i].astype(np.float32) * (1 - f) + fr[j].astype(np.float32) * f).astype(np.uint8)

def reframe(img, z, c, size):  # recorte en la fuente + un solo reescalado (Lanczos) a la resolución de salida
    SW, SH = size
    cx, cy = c[0] / 1080 * SW, c[1] / 1920 * SH; w, h = SW / z, SH / z
    x0 = min(max(cx - cx / z, 0), SW - w); y0 = min(max(cy - cy / z, 0), SH - h)
    return Image.fromarray(img).resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))

# corrección de color: curva S suave + un punto de saturación; respeta tonos de piel y verdes reales
xs = np.arange(256) / 255.
CURVE = np.clip((xs * .88 + .12 * (xs * xs * (3 - 2 * xs))) * 255 + .5, 0, 255).astype(np.uint8)
def grade(im, sat=1.04):
    a = CURVE[np.asarray(im)].astype(np.float32)
    l = a @ np.array([.2126, .7152, .0722], np.float32)
    a = l[..., None] + (a - l[..., None]) * sat
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def sharpen(im, size):         # enfoque tras el reescalado: más en los clips de 720p, casi nada en los de 4K
    up = W / size[0]
    if up <= 1.05: return im.filter(ImageFilter.UnsharpMask(radius=1.5, percent=25, threshold=3))
    return im.filter(ImageFilter.UnsharpMask(radius=.9 * up, percent=70, threshold=2))

def whip(img, amount, direction=1):       # desenfoque direccional horizontal para el whip pan
    if amount <= 0: return img
    a = np.asarray(img).astype(np.float32); k = int((8 + 70 * amount) * K); st = max(1, k // 10); acc = np.zeros_like(a); n = 0
    for o in range(0, k, st): acc += np.roll(a, direction * o, axis=1); n += 1
    return Image.fromarray((acc / n).astype(np.uint8))

# ---------------------------------------------------------------- tipografía (medidas en base 1080; se multiplican por K)
_fc = {}
def font(sz): sz = int(round(sz * K)); _fc.setdefault(sz, ImageFont.truetype(FONT, sz)); return _fc[sz]

def line_img(parts, sz, track=0):
    """parts = [(texto, color)] -> imagen RGBA de una línea con sombra suave (sin caja)."""
    f = font(sz); gap = f.getlength(' ')
    ws = [f.getlength(t) for t, _ in parts]; tw = sum(ws) + gap * (len(parts) - 1)
    pad = int(30 * K); h = int(sz * K * 1.5); w = int(tw + 2 * pad)
    txt = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dt, ds = ImageDraw.Draw(txt), ImageDraw.Draw(sh); x = pad; y = int(sz * K * .18)
    for (t, c), ww in zip(parts, ws):
        ds.text((x, y + 3 * K), t, font=f, fill=(0, 0, 0, 190)); dt.text((x, y), t, font=f, fill=c); x += ww + gap
    out = sh.filter(ImageFilter.GaussianBlur(7 * K)); out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2 * K)))
    out.alpha_composite(txt); return out

def paste(layer, im, cx, cy, s=1.0, alpha=1.0):          # cx, cy en base 1080
    if alpha <= 0 or s <= 0: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    layer.alpha_composite(im, (int(cx * K - im.width / 2), int(cy * K - im.height / 2)))

# subtítulos: frase completa, minimalista, palabras clave en dorado. Tiempos en el original + desplazamiento del bloque de voz
V1, V2, V3, V4 = 0.0, -0.75, -5.55, -5.80
G = DORADO; Bc = BLANCO
CAPS = [  # (inicio, fin, desplazamiento, partes)
    (0.00, 1.34, V1, [('Si', Bc), ('estás', Bc), ('buscando', Bc), ('un', Bc), ('terreno', G)]),
    (1.34, 2.92, V1, [('a', Bc), ('un', Bc), ('precio', Bc), ('accesible', G)]),
    (2.92, 5.40, V1, [('y', Bc), ('en', Bc), ('Aguada,', G), ('te', Bc), ('tengo', Bc), ('este.', Bc)]),
    (5.76, 6.86, V2, [('Ubicado', Bc), ('en', Bc), ('el', Bc), ('barrio', Bc)]),
    (6.86, 8.14, V2, [('Jagüey', G), ('Chiquito,', G), ('en', Bc), ('Aguada,', Bc)]),
    (16.20, 18.00, V3, [('La', Bc), ('escritura', G), ('y', Bc), ('registro', Bc), ('del', Bc), ('CRIM', G)]),
    (18.00, 19.95, V3, [('sin', Bc), ('ningún', Bc), ('tipo', Bc), ('de', Bc), ('gravamen.', G)]),
]
CAP_Y = 1450; CAP_SZ = 52
_cap_cache = {}
def draw_caption(layer, T):
    for i, (t0, t1, off, parts) in enumerate(CAPS):
        a, b = t0 + off, t1 + off
        if not (a <= T < b): continue
        if i not in _cap_cache: _cap_cache[i] = line_img(parts, CAP_SZ)
        k = ease((T - a) / .14) * (1 - ease((T - (b - .1)) / .1))
        paste(layer, _cap_cache[i], 540, CAP_Y + 14 * (1 - ease((T - a) / .18)), 1, k)

_img_cache = {}
def L(key, parts, sz):
    if key not in _img_cache: _img_cache[key] = line_img(parts, sz)
    return _img_cache[key]

def kinetic(layer, T):
    # «cuenta con 937 metros» (el número cuenta hacia arriba) · «el precio 60,000» (impacto); mismo estilo sin caja
    a0, a1 = 8.18 + V2, 9.17
    if a0 <= T < a1:
        k = ease((T - a0) / .15) * (1 - ease((T - (a1 - .1)) / .1))
        paste(layer, L('cc', [('cuenta con', BEIGE)], 44), 540, 1230, 1, k)
        t9 = 8.38 + V2
        if T >= t9:
            n = int(round(937 * ease((T - t9) / .55)))
            m = ease((T - (9.24 + V2)) / .15)
            parts = [(f'{n}', BLANCO)] + ([('m²', DORADO)] if m > 0 else [])
            paste(layer, line_img(parts, 150), 540, 1370, .92 + .08 * ease((T - t9) / .15), k)
    b0, b1 = 9.92 + V2, 10.65
    if b0 <= T < b1:
        k = ease((T - b0) / .12) * (1 - ease((T - (b1 - .1)) / .1))
        paste(layer, L('ep', [('el precio', BEIGE)], 44), 540, 1230, 1, k)
        hit = 10.20 + V2
        if T >= hit:
            u = (T - hit) / .22; s = 1.3 - .3 * ease(u)
            paste(layer, L('60', [('$60,000', DORADO)], 150), 540, 1370, s, min(1, u * 3) * k)

def kicker(layer, T):        # gancho: etiqueta superior desde el primer fotograma (mismo estilo, sin caja)
    if T >= 4.86: return
    k = ease(T / .25) * (1 - ease((T - 4.62) / .2))
    paste(layer, L('kick', [('TERRENO', BLANCO), ('EN', BLANCO), ('VENTA', BLANCO), ('·', DORADO), ('AGUADA,', DORADO), ('PR', DORADO)], 38),
          540, 170 + 20 * (1 - k), 1, k)

def endcard(layer, T):
    t0 = 14.15
    if T < t0: return
    u = T - t0; k = ease(u / .35)
    cw, ch = int(900 * K), int(900 * K)
    card = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, cw - 1, ch - 1), int(48 * K), fill=BLANCO + (246,))
    def ctext(txt, y, sz, col, t_in=0, sp=0):
        a = ease((u - t_in) / .25)
        if a <= 0: return
        f = font(sz); yy = (y + 14 * (1 - a)) * K
        if sp:
            ws = [f.getlength(c) + sp * K for c in txt]; x = cw / 2 - (sum(ws) - sp * K) / 2
            for c, ww in zip(txt, ws): d.text((x, yy), c, font=f, fill=col + (int(255 * a),)); x += ww
        else:
            d.text((cw / 2 - f.getlength(txt) / 2, yy), txt, font=f, fill=col + (int(255 * a),))
    ctext('TERRENO EN VENTA', 70, 40, DORADO, .15, sp=8)
    ctext('Bo. Jagüey Chiquito', 150, 62, NEGRO, .25)
    ctext('Aguada, Puerto Rico', 235, 44, (90, 90, 90), .3)
    a = ease((u - .45) / .3)
    if a > 0:
        d.rounded_rectangle((90 * K, 330 * K, cw - 90 * K, 334 * K), int(2 * K), fill=DORADO + (int(255 * a),))
        ctext('937 m²', 372, 100, NEGRO, .45); ctext('$60,000', 500, 100, DORADO, .6)
    chips = ['Escritura', 'CRIM', 'Sin gravamen']; f = font(34)
    ws = [f.getlength(c) + 56 * K for c in chips]; x = cw / 2 - (sum(ws) + 40 * K) / 2
    for i, (c, w) in enumerate(zip(chips, ws)):
        a = ease((u - .8 - .12 * i) / .2)
        if a > 0:
            d.rounded_rectangle((x, 660 * K, x + w, 730 * K), int(35 * K), outline=DORADO + (int(255 * a),), width=int(3 * K), fill=BEIGE + (int(110 * a),))
            d.text((x + 28 * K, 672 * K), c, font=f, fill=NEGRO + (int(255 * a),))
        x += w + 20 * K
    # CTA con las palabras de la voz («Cualquier pregunta, me dejas saber»), palabra por palabra
    cta = [('Cualquier', 20.14), ('pregunta,', 20.44), ('me', 20.72), ('dejas', 20.88), ('saber.', 21.04)]
    f = font(42); sp = f.getlength(' '); ws = [f.getlength(w) for w, _ in cta]; x = cw / 2 - (sum(ws) + sp * 4) / 2
    for (w, ts), wd in zip(cta, ws):
        a = ease((T - (ts + V4)) / .14)
        if a > 0: d.text((x, (790 + 12 * (1 - a)) * K), w, font=f, fill=(DORADO if w == 'saber.' else NEGRO) + (int(255 * a),))
        x += wd + sp
    paste(layer, card, 540, 960 + 60 * (1 - k), .92 + .08 * k, k)

# ---------------------------------------------------------------- render
def main():
    out = os.path.join(HERE, 'out'); os.makedirs(out, exist_ok=True)
    name = ('picture_limpia' if LIMPIA else 'picture') + ('' if W == 2160 else f'_{W}') + '.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p',
                            os.path.join(out, name)], stdin=subprocess.PIPE)
    for fi in range(int(round(DUR * FPS))):
        T = fi / FPS
        sh = next(s for s in SHOTS if s['T0'] <= T < s['T1'] or s is SHOTS[-1])
        if 'frames' not in sh:                       # carga cada toma al llegar y libera las anteriores
            for o in SHOTS:
                if o is not sh: o.pop('frames', None)
            sh['frames'] = decode(sh)
        u = (T - sh['T0']) / (sh['T1'] - sh['T0']); s = lerp(sh['s0'], sh['s1'], u)
        img = reframe(frame_at(sh, s), sh['z'](u, T), sh['c'], sh['size'])
        img = sharpen(grade(img, 1.05 if sh['n'] not in ('presentadora', 'ramp') else 1.03), sh['size'])
        if 4.70 <= T < 4.86: img = whip(img, (T - 4.70) / .16, 1)          # whip pan presentadora -> dron
        if 4.86 <= T < 5.02: img = whip(img, 1 - (T - 4.86) / .16, 1)
        if T >= 14.15 and not LIMPIA:                                       # tarjeta final: fondo desenfocado
            k = ease((T - 14.15) / .45)
            img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(22 * K)), k)
            img = Image.blend(img, Image.new('RGB', (W, H), NEGRO), .45 * k)
        if not LIMPIA:
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            kicker(layer, T); draw_caption(layer, T); kinetic(layer, T); endcard(layer, T)
            img = img.convert('RGBA'); img.alpha_composite(layer); img = img.convert('RGB')
        enc.stdin.write(img.tobytes())
        if fi % 60 == 0: print(f'{T:5.2f}s', flush=True)
    enc.stdin.close(); enc.wait(); print('listo', name)

if __name__ == '__main__':
    main()
