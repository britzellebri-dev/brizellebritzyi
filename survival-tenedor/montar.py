"""Survival Bistro Bar: el tenedor cae de fondo en fondo hasta las papas.
Uso: python3 montar.py <carpeta_tomas> <carpeta_fuentes> <salida.mp4> [--limpio | --sin-marca]"""
import sys, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SRC, FONTS, OUT = sys.argv[1:4]; CLEAN = '--limpio' in sys.argv; MARCA = not CLEAN and '--sin-marca' not in sys.argv
W, H, FPS = 1080, 1920, 30
NAVY = (13, 45, 77)
# toma, ventana (x,y,ancho) en 2160x3840, [(t_salida, t_toma)...], gamma, ganancias RGB
SHOTS = [
 ('8027', (330, 860, 1660), [(0, .30), (.66, .90)], 1.0, (1, 1, 1)),
 ('8029', (440, 0, 1600), [(0, .36), (.72, 1.42)], 1.05, (1, 1, 1)),
 ('8030', (120, 0, 1960), [(0, .53), (.72, 1.50)], 1.08, (1.02, 1, .98)),
 ('8032', (260, 790, 1710), [(0, 1.70), (.72, 2.58)], 1.0, (1.04, 1, .96)),
 ('8034', (0, 0, 2160), [(0, .32), (.74, 1.30)], 1.22, (1.03, 1, .97)),
 ('8043', (0, 0, 2160), [(0, 11.72), (.75, 12.95), (1.45, 13.65), (2.3, 14.25)], 1.05, (1, 1, 1)),
 ('8044', (0, 0, 2160), [(0, 2.05), (.5, 2.5), (3.2, 4.72)], 1.05, (1, 1, 1)),
]
END = 4.0
def even(v): return int(v) // 2 * 2
def decode(name, box, t0, t1, full=False):
    x, y, w = box; h = min(even(w * 16 / 9), 3840 - y)
    vf = f'fps=60,crop={even(w)}:{h}:{x}:{y},scale={W}:{H}:flags=lanczos'
    p = subprocess.Popen(['ffmpeg','-v','error','-ss',str(t0),'-i',f'{SRC}/IMG_{name}.mov','-t',str(t1-t0+.1),
        '-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE)
    while (b := p.stdout.read(W*H*3)) and len(b) == W*H*3:
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
def grade(f, gamma, rgb):
    x = np.arange(256) / 255.
    lut = np.stack([np.clip(((x**(1/gamma))*g - .5)*1.05 + .5, 0, 1)*255 for g in rgb], 1).astype(np.uint8)
    f = np.stack([lut[f[..., c], c] for c in range(3)], -1)
    hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV); hsv[..., 1] = cv2.multiply(hsv[..., 1], 1.06)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
class SignPatch:
    """Tapa con follaje el letrero de la esquina en IMG_8029, sin tocar tenedor ni mano."""
    def __init__(s, box):
        s.clean = next(decode('8029', box, 0, .1)).copy()
        k = W / box[2]; s.q = lambda x, y: (int((x*4-box[0])*k), int((y*4-box[1])*k))
        s.g = cv2.cvtColor(s.clean, cv2.COLOR_RGB2GRAY)
        s.orb = cv2.ORB_create(4000); s.bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True); s.k1, s.d1 = s.orb.detectAndCompute(s.g, None)
        x1, y0 = s.q(212, 502); s.w, s.y0 = x1, y0
        sx, _ = s.q(345, 0); hh = H - y0; sy = y0 - 60
        tile = s.clean[sy:sy+hh, sx:sx+x1][:, ::-1]
        s.patch = s.clean.copy(); s.patch[y0:y0+tile.shape[0], :x1] = tile
        m = np.zeros((H, W), np.float32); m[y0+25:, :x1-25] = 1
        s.m = cv2.GaussianBlur(m, (0, 0), 12)
    def __call__(s, f):
        g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
        k2, d2 = s.orb.detectAndCompute(g, None); mt = s.bf.match(s.d1, d2)
        M, _ = cv2.estimateAffinePartial2D(np.float32([s.k1[m.queryIdx].pt for m in mt]), np.float32([k2[m.trainIdx].pt for m in mt]), ransacReprojThreshold=2.5)
        wp = lambda a: cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        d = cv2.absdiff(cv2.GaussianBlur(f, (0, 0), 2), cv2.GaussianBlur(wp(s.clean), (0, 0), 2)).max(-1)
        fg = np.uint8(d > 34) * 255
        fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
        n_, lab, st, _ = cv2.connectedComponentsWithStats(fg)  # solo piezas grandes: mano y tenedor
        fg = np.uint8(np.isin(lab, [i for i in range(1, n_) if st[i, 4] > 9000])) * 255
        fg = cv2.GaussianBlur(cv2.dilate(fg, np.ones((5, 5), np.uint8)), (0, 0), 1.5) / 255.
        fg[:, :int(s.w*.45)] = 0
        a = (wp(s.m) * (1 - fg))[..., None]
        return np.uint8(f*(1-a) + wp(s.patch)*a)
# --- graficos ---
def font(sz, wt, fam='Montserrat'):
    f = ImageFont.truetype(f'{FONTS}/{fam}%5Bwght%5D.ttf', sz); f.set_variation_by_axes([wt]); return f
def ig_mask(sz):
    k = 4; S = sz*k; im = Image.new('L', (S, S)); d = ImageDraw.Draw(im); t = int(S*.095)
    d.rounded_rectangle([t//2, t//2, S-t//2, S-t//2], S*.28, outline=255, width=t)
    r = S*.245; d.ellipse([S/2-r, S/2-r, S/2+r, S/2+r], outline=255, width=t)
    r = S*.06; d.ellipse([S*.74-r, S*.26-r, S*.74+r, S*.26+r], fill=255)
    return np.asarray(im.resize((sz, sz), Image.LANCZOS), np.float32)/255
def ig_color(sz, mix):
    y, x = np.mgrid[0:sz, 0:sz]/sz; t = ((1-y)+x*.45)/1.45
    st = np.array([[254,200,90],[250,120,60],[225,48,108],[150,50,190],[90,80,215]], float)
    g = np.stack([np.interp(1-t, np.linspace(0, 1, 5), st[:, c]) for c in range(3)], -1)
    return g*mix + 255*(1-mix)
def text_mask(txt, f, track=0):
    w = int(sum(f.getlength(c)+track for c in txt))+8; h = f.size*2
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); x = 2
    for c in txt: d.text((x, f.size*.3), c, 255, f); x += f.getlength(c)+track
    a = np.asarray(im, np.float32)/255; ys = np.where(a.max(1) > 0)[0]
    return a[ys[0]:ys[-1]+1]
def put(f, mask, col, cx, cy, op=1., shadow=0):
    h, w = mask.shape; x, y = int(cx-w/2), int(cy-h/2)
    if shadow:
        p = 24; m = cv2.GaussianBlur(np.pad(mask, p), (0, 0), 7)*op*shadow
        r = f[y-p:y+h+p, x-p:x+w+p]; m = m[:r.shape[0], :r.shape[1]]; r[:] = r*(1-m[..., None])
    r = f[y:y+h, x:x+w]; a = (mask*op)[..., None]; r[:] = r*(1-a)+np.asarray(col, float)*a
def load_logo():
    im = np.asarray(Image.open(f'{SRC}/logo.png').convert('RGB'))[36:270, 50:385]
    im = cv2.resize(im, None, fx=2.1, fy=2.1, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    bg = np.median(im[:15].reshape(-1, 3), 0); d = np.abs(im-bg).max(-1)
    a = np.clip((d-38)/95, 0, 1)
    turq = np.clip((im[..., 2]-im[..., 0]-70)/40, 0, 1)*np.clip((im[..., 1]-75)/40, 0, 1)
    col = np.array([255, 255, 255.])*(1-turq[..., None])+np.array([64, 184, 220.])*turq[..., None]
    return a, col
ease = lambda x: (lambda x: x*x*(3-2*x))(min(1, max(0, x)))
HANDLE = 'Instagram'
IGs, IGb = ig_mask(56), ig_mask(120); TXs, TXb = text_mask(HANDLE, font(24, 600), .4), text_mask(HANDLE, font(40, 600), 1)
LOGO, LCOL = load_logo()
CTA = text_mask('AGUADILLA, PUERTO RICO', font(24, 500), 6)
def watermark(f, t, total):
    op = 1.; mix = ease((t-1.9)/.5)*(1-ease((t-3.9)/.5))
    put(f, IGs, ig_color(56, mix), 945, 440, op, .45); put(f, TXs, (255,)*3, 945, 494, op, .6)
def endcard(t):
    f = np.empty((H, W, 3), np.float32); f[:] = NAVY
    s = .96+.04*ease(t/1.2); 
    m = cv2.resize(LOGO, None, fx=s, fy=s); c = cv2.resize(LCOL, None, fx=s, fy=s)
    put(f, m, c, W/2, 830, ease((t-.05)/.35))
    if not CLEAN:
        k = ease((t-1.25)/.35); mix = ease((t-1.7)/.4)*(1-ease((t-3.1)/.4))
        put(f, IGb, ig_color(120, mix), W/2, 1180+18*(1-k), k); put(f, TXb, (255,)*3, W/2, 1290+18*(1-k), k)
        put(f, CTA, (242, 230, 209), W/2, 1375, ease((t-1.6)/.4))
    return np.uint8(np.clip(f, 0, 255))
# --- video ---
nf = [round(s[2][-1][0]*FPS) for s in SHOTS]; starts = np.cumsum([0]+nf)/FPS; T1 = starts[-1]; TOTAL = T1+END
enc = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-c:v','libx264','-crf','17','-preset','medium','-vf','scale=out_color_matrix=bt709:out_range=tv','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',OUT+'.v.mp4'], stdin=subprocess.PIPE)
n = 0
for (name, box, tm, gm, rgb), k in zip(SHOTS, nf):
    t0 = tm[0][1]; want = [int(round((np.interp(i/FPS, *zip(*tm))-t0)*60)) for i in range(k)]
    fix = SignPatch(box) if name == '8029' else None; i = 0; last = None
    for j, fr in enumerate(decode(name, box, t0, tm[-1][1])):
        while i < k and want[i] == j:
            f = grade(fix(fr) if fix else fr, gm, rgb)
            if MARCA: f = f.astype(np.float32); watermark(f, n/FPS, T1); f = np.uint8(np.clip(f, 0, 255))
            enc.stdin.write(f.tobytes()); i += 1; n += 1; last = f
        if i == k: break
    while i < k: enc.stdin.write(last.tobytes()); i += 1; n += 1
for i in range(round(END*FPS)): enc.stdin.write(endcard(i/FPS).tobytes())
enc.stdin.close(); enc.wait()
# --- audio: sonido real de las tomas + colchon musical original que crece ---
SR = 48000; N = int(TOTAL*SR); mix = np.zeros((N, 2)); t = np.arange(N)/SR
def clip(name):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{SRC}/IMG_{name}.mov','-af','afftdn=nr=18:nf=-38','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout, np.float32)
hp = butter(2, 110, 'hp', fs=SR, output='sos')
for (name, _, tm, _, _), a, k in zip(SHOTS, starts, nf):
    L = int(k/FPS*SR); src = sosfilt(hp, clip(name)); hero = name in ('8043', '8044')
    if hero:  # sin estirar: el momento del pinchazo queda alineado con la imagen
        hit = (1.2, float(np.interp(1.2, *zip(*tm)))) if name == '8043' else (0, tm[0][1])
        s0 = int((hit[1]-hit[0])*SR)
    else: s0 = int(tm[0][1]*SR)
    seg = src[max(0, s0):s0+L]; seg = np.pad(seg, (0, L-len(seg)))
    fd = int(.03*SR); env = np.ones(L); env[:fd] = np.linspace(0, 1, fd); env[-fd:] = np.linspace(1, 0, fd)
    p = int(a*SR); mix[p:p+L] += (seg*env*(1.5 if hero else .3))[:, None]
rng = np.random.default_rng(3); pad = np.zeros((N, 2))
chords = [(0, [110, 164.8, 220, 246.9, 329.6]), (starts[3], [87.3, 174.6, 220, 261.6, 329.6]), (starts[5], [130.8, 196, 246.9, 329.6, 392]), (starts[6], [98, 196, 246.9, 293.7, 392])]
for q, (a, ns) in enumerate(chords):
    b = chords[q+1][0]+.35 if q+1 < len(chords) else T1+.15
    e = np.clip((t-a+.15)/.4, 0, 1)*np.clip((b-t)/.4, 0, 1)
    for f0 in ns:
        for ch in (0, 1):
            for det in (-.4, .35):
                ph = rng.random()*6.28; f1 = f0*(1+det*.004*(1 if ch else -1))
                pad[:, ch] += e*sum(np.sin(2*np.pi*f1*h*t+ph*h)/h**1.7 for h in (1, 2, 3, 4))
pad *= (.12+.88*np.clip(t/T1, 0, 1)**1.6)[:, None]; pad /= np.abs(pad).max()
mix += pad*.3
bell = np.zeros(N)
for d, f0, g in ((0, 392, 1), (0, 587.3, .6), (.12, 784, .5), (1.25, 987.8, .35)):  # acento con el logo
    u = t-T1-.08-d; ok = u > 0
    bell[ok] += g*np.exp(-u[ok]*2.4)*(np.sin(2*np.pi*f0*u[ok])+.25*np.sin(2*np.pi*f0*2.01*u[ok])*np.exp(-u[ok]*4))*np.clip(u[ok]/.006, 0, 1)
mix += (bell*.3)[:, None]; mix[-int(.5*SR):] *= np.linspace(1, 0, int(.5*SR))[:, None]
print('pico', np.abs(mix).max(), 'cortes', starts.round(2), 'total', TOTAL)
mix *= .8 / np.abs(mix).max()
wavfile.write(OUT+'.wav', SR, np.float32(np.clip(mix, -1, 1)))
subprocess.run(['ffmpeg','-v','error','-y','-i',OUT+'.v.mp4','-i',OUT+'.wav','-c:v','copy','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',OUT], check=True)
import os; os.remove(OUT+'.v.mp4'); os.remove(OUT+'.wav')
