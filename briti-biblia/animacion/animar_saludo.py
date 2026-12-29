"""Prueba animada del saludo de Briti (1080x1920, 24 fps), hecha a partir de laminas/poses/01_saludando.png.

  python3 animar_saludo.py                 -> sin voz; la boca sigue el guion
  python3 animar_saludo.py voz.wav         -> la boca sigue la grabación y el audio se mezcla
  python3 animar_saludo.py --cuadros 30,90 -> guarda cuadros sueltos para revisar

Requiere: pip install opencv-python-headless scipy pillow numpy, y ffmpeg.
"""
import sys, os, subprocess, tempfile
from multiprocessing import get_context
import numpy as np, cv2
from scipy import ndimage as nd
from scipy.io import wavfile
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); LAM = os.path.join(AQUI, '..', 'laminas')
W, H, FPS, SR = 1080, 1920, 24, 48000
ESC, CX, SUELO = 1.5, 540, 1590          # escala del personaje y posición de los pies
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))

# ---------- guion: (inicio, fin, texto, sílabas) ----------
GUION = [(0.95, 2.75, '¡Hola, hola, destellitos!', [(.0,.2),(.2,.42),(.6,.8),(.8,1.0),(1.15,1.3),(1.3,1.45),(1.45,1.6),(1.6,1.8)]),
         (3.15, 4.25, 'Soy Briti…', [(.0,.35),(.45,.7),(.7,1.0)]),
         (4.75, 6.35, '¿Listos para descubrir?', [(.0,.2),(.2,.42),(.5,.65),(.65,.8),(.9,1.05),(1.05,1.2),(1.2,1.55)])]
DUR = 9.0

def mascara(sh, pts, suave):
    m = np.zeros(sh, np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    return cv2.GaussianBlur(m.astype(np.float32)/255, (0, 0), suave)

def preparar():
    im = np.array(Image.open(f'{LAM}/poses/01_saludando.png').convert('RGB')).astype(np.float32)
    h, w = im.shape[:2]; mn = im.min(2); Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    alas = np.maximum(mascara((h, w), [(30,395),(75,400),(82,440),(98,468),(100,492),(140,512),(172,512),(170,545),(150,553),(85,562),(30,520)], 1),
                      mascara((h, w), [(480,390),(395,408),(332,455),(352,480),(362,500),(385,522),(480,530)], 1))
    # fondo: claro y sin color; se protegen cara, medallón y bolsita
    claro = np.where(alas > .3, ~nd.binary_fill_holes(mn < 243), (mn > 208) & (im.max(2)-mn < 36))
    for x0, y0, x1, y1 in ((190,456,332,662), (300,535,344,640), (125,560,215,645)): claro[y0:y1, x0:x1] = False
    claro[((X-258)/122)**2+((Y-318)/122)**2 < 1] = False
    et, k = nd.label(claro); tam = nd.sum(claro, et, range(k+1))
    fondo = tam[et] > 25; fondo &= claro
    solido = nd.binary_opening(~fondo, iterations=2)
    izq = [(158,737),(170,732),(200,732),(214,738),(220,751),(235,753),(238,761),(238,778),(236,795),(236,818),(240,826),(240,845),(234,852),(226,856),(180,858),(133,856),(127,845),(126,831),(132,829),(134,815),(141,803),(149,792),(146,775),(148,757),(153,752)]
    der = [(275,738),(288,732),(318,732),(330,737),(336,752),(345,757),(347,775),(345,788),(353,800),(361,812),(364,829),(369,831),(368,845),(365,855),(320,858),(270,855),(258,850),(253,843),(253,820),(257,812),(255,790),(253,778),(253,761),(257,752),(268,751)]
    tenis = np.clip(mascara((h, w), izq, .7)+mascara((h, w), der, .7), 0, 1)
    solido &= ~((Y > 750) & (tenis < .5))
    d = nd.distance_transform_edt(solido)
    a = np.clip((d-.6)/2.2, 0, 1)*np.clip((250-mn)/90, 0, 1); a[d > 4.5] = 1
    a = np.where(Y > 728, np.maximum(tenis, np.where(Y < 752, a, 0)), a)
    # alas y burbujas: translúcidas
    tras = alas.copy()
    for cx, cy in ((168, 126), (339, 119)): tras = np.maximum(tras, ss(47, 43, np.hypot(X-cx, Y-cy)))
    dw = nd.distance_transform_edt(nd.binary_fill_holes(nd.binary_closing(mn < 247, iterations=2)))
    at = np.clip(dw/3, 0, 1)*np.clip(.5+(253-mn)/170, 0, 1)
    a = a*(1-tras)+at*tras
    col = np.clip((im-255*(1-a[..., None]))/np.maximum(a[..., None], .06), 0, 255)
    rgba = np.dstack([col*a[..., None], a*255])     # premultiplicado
    # brazo que saluda, en su propia capa
    brazo_m = mascara((h, w), [(88,436),(137,424),(146,446),(165,462),(160,500),(120,505),(98,488),(90,452)], 1.1)
    brazo_m *= 1-ss(140, 162, X)*ss(440, 455, Y)
    brazo = rgba*brazo_m[..., None]
    # lo que tapaba: se reconstruye con el lado contrario (audífono y ala), reflejado
    esp = cv2.remap(rgba, (518.-X).astype(np.float32), Y, cv2.INTER_LINEAR, borderValue=0)
    quita = mascara((h, w), [(50,340),(140,340),(142,452),(128,462),(100,484),(88,470),(50,470)], 2.)
    quita *= 1-ss(130, 142, X)*ss(425, 440, Y)
    cuerpo = rgba*(1-quita[..., None])+esp*quita[..., None]
    # mano nítida, tomada de la referencia oficial
    ref = np.array(Image.open(f'{AQUI}/../referencia/briti_referencia-oficial.png').convert('RGB')).astype(np.float32)
    mm = mascara(ref.shape[:2], [(848,540),(868,520),(873,519),(877,508),(887,492),(895,480),(905,471),(917,467),(930,469),(938,476),(941,487),(952,482),(967,481),(978,486),(988,496),(998,507),(1001,520),(1000,538),(994,552),(980,564),(962,574),(945,583),(933,588),(933,597),(920,610),(910,615),(902,613),(880,594),(861,570)], .8)
    mano = np.dstack([ref*.95*mm[..., None], mm*255])
    # cara con los ojos cerrados: piel reconstruida
    base = np.clip(im, 0, 255).astype(np.uint8); ojos = np.zeros((h, w), np.uint8)
    for sg, cx in ((1, 186), (-1, 328)):
        cv2.ellipse(ojos, (cx, 338), (49, 41), 0, 0, 360, 255, -1); cv2.ellipse(ojos, (cx-sg*30, 314), (22, 27), 0, 0, 360, 255, -1)
    tono = np.median(base[300:335, 245:270].reshape(-1, 3), 0); base[(base[..., 1] < 165) & (ojos == 0)] = tono
    piel = cv2.inpaint(base, ojos, 5, cv2.INPAINT_TELEA).astype(np.float32); piel = cv2.GaussianBlur(piel, (0, 0), 5)
    piel += np.random.RandomState(0).normal(0, 3, (h, w, 1))
    parpado = np.dstack([piel, cv2.GaussianBlur(ojos.astype(np.float32), (0, 0), 1.6)])
    parpado[..., :3] *= parpado[..., 3:]/255
    return [z.astype(np.float32) for z in (cuerpo, brazo, mano, parpado)]

def gira(x, y, px, py, ang, peso=1.):
    """Mapa inverso de un giro de `ang` grados (positivo = horario) alrededor de (px,py)."""
    t = np.deg2rad(ang)*peso; c, s = np.cos(t), np.sin(t); dx, dy = x-px, y-py
    return px+c*dx+s*dy, py-s*dx+c*dy

def aplasta(y, cy, h, H, s):
    d = y-cy; ad = np.abs(d)
    r = np.where(ad < s*h, ad/np.maximum(s, .02), h+(ad-s*h)*(H-h)/np.maximum(H-s*h, 1e-3))
    return cy+np.sign(d)*np.where(ad < H, r, ad)

def boca_guion(t):
    v = 0.
    for a, _, _, sil in GUION:
        for k, (i, f) in enumerate(sil):
            if a+i <= t < a+f: v = max(v, np.sin(np.pi*(t-a-i)/(f-i))*(1 if k % 2 == 0 else .75))
    return v
def habla(t): return any(a <= t < b for a, b, *_ in GUION)

def rebote(t):  # 0 -> 1 con rebote suave
    return 0. if t <= 0 else 1-np.exp(-7*t)*np.cos(11*t)

def cuadro(t, cuerpo, brazo, mano, parpado, boca):
    """Capa RGBA premultiplicada de Briti en 1080x1920."""
    Yo, Xo = np.mgrid[0:H, 0:W].astype(np.float32)
    # salto de entrada y aplastamiento al caer
    if t < .7: alto = 900*(1-t/.7)**1.0*-1+ 520*np.sin(np.pi*min(t/.7, 1)); 
    else: alto = 0
    dy = -alto; est = 1.
    if t >= .7: est = 1-.09*np.exp(-6*(t-.7))*np.cos(15*(t-.7))
    elif t > .3: est = 1.04
    br = np.sin(2*np.pi*t/2.6)*.006; est += br
    anima = ss(4.7, 5.0, t)*(1-ss(6.3, 6.7, t))
    dy += -14*abs(np.sin(np.pi*(t-4.75)/.55))*anima          # saltitos en «¿listos…?»
    ey, ex = ESC*est, ESC*(1+(1-est)*.7)
    y = (Yo-SUELO-dy)/ey+853; x = (Xo-CX)/ex+247
    x, y = gira(x, y, 247, 853, 1.3*np.sin(2*np.pi*t/3.1), 1)
    gx, gy = x.copy(), y.copy()
    # cabeza
    inc = 4.5*np.sin(2*np.pi*(t-.9)/1.8)*ss(.9, 1.2, t)*(1-ss(2.7, 3.0, t))
    inc += -5*ss(3.0, 3.35, t)*(1-ss(4.4, 4.75, t))+5*ss(4.75, 5.1, t)*(1-ss(6.6, 7.0, t))+1.2*np.sin(2*np.pi*t/3.7)
    pc = ss(486, 436, y); x, y = gira(x, y, 258, 462, inc, pc)
    # antenas, con retraso
    vib = 5*np.sin(2*np.pi*t*1.1)+9*np.exp(-3*max(t-.7, 0))*np.sin(14*(t-.7))*(t > .7)-inc*.8
    izq = ss(262, 246, x)
    x1, y1 = gira(x, y, 226, 186, vib, ss(188, 150, y)*izq)
    x, y = gira(x1, y1, 282, 172, -vib*.8+4*np.sin(2*np.pi*t*.9), ss(176, 140, y)*(1-izq))
    # coletas
    c = 5*np.sin(2*np.pi*t*1.3+.6)-inc*.6; v = ss(210, 225, y)*ss(325, 312, y)
    x, y = gira(x, y, 106, 262, c, ss(106, 82, x)*v); x, y = gira(x, y, 408, 262, c, ss(406, 432, x)*v)
    # alas
    al = 6*np.sin(2*np.pi*t*2.2); vA = ss(392, 410, y)
    x, y = gira(x, y, 112, 492, al, ss(104, 76, x)*vA*ss(566, 548, y))
    lado = ((x-335)*.75-(y-452)*.66)
    x, y = gira(x, y, 345, 470, -al, ss(8, 34, lado)*vA*ss(535, 522, y))
    # cola y bolsita
    x, y = gira(x, y, 150, 640, 6*np.sin(2*np.pi*t*.9), ss(128, 92, x)*ss(552, 575, y)*ss(745, 728, y))
    x, y = gira(x, y, 335, 480, 3*np.sin(2*np.pi*t*.8), ss(350, 400, x)*ss(525, 565, y)*ss(660, 645, y))
    # parpadeo
    pa = 0.
    for tb in (1.0, 2.9, 4.45, 6.75, 8.1): pa = max(pa, 1-ss(0, .11, abs(t-tb)))
    # boca: labio superior fijo
    ab = .2+.95*boca; u = (x-258)/37; lab = 387+12*np.clip(1-u*u, 0, 1); k = ss(1.15, .85, np.abs(u))
    b = y-lab; hh, HH = 25, 44
    r = np.where(b < ab*hh, b/ab, hh+(b-ab*hh)*(HH-hh)/(HH-ab*hh)); y = np.where((b > 0) & (b < HH), y+(lab+r-y)*k, y)
    out = cv2.remap(cuerpo, x.astype(np.float32), y.astype(np.float32), cv2.INTER_CUBIC, borderValue=0)
    if pa > .02:   # el párpado baja y termina en una línea de pestañas
        fx, fy = gira(gx, gy, 258, 462, inc, pc); g = np.zeros((H, W), np.float32); tapa = np.zeros((H, W), np.float32)
        caida = lambda u: 319+35*pa+(1-u*u)*(-18+29*pa)     # arco hacia arriba abierto, hacia abajo cerrado
        for sg, cx in ((1, 190), (-1, 324)):
            u = (fx-cx)/45; li = caida(u); tapa = np.maximum(tapa, ss(1.35, 1.2, np.abs(u))*(1 if pa > .97 else ss(1.5, -1.5, fy-li)))
            g = np.maximum(g, ss(3.6, 2.0, np.abs(fy-li))*ss(1.04, .95, np.abs(u)))
            for k in range(3):     # pestañas exteriores
                ux, uy = cx-sg*(43-k*9), caida((43-k*9)/45); vx, vy = -sg*(.85-.18*k), .5+.12*k
                p = (fx-ux)*vx+(fy-uy)*vy; q = np.abs((fx-ux)*vy-(fy-uy)*vx); g = np.maximum(g, ss(2.4, .8, q+p*.13)*ss(-1, 1, p)*ss(13, 11, p))
        pl = cv2.remap(parpado, fx.astype(np.float32), fy.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)*tapa[..., None]
        out = pl+out*(1-pl[..., 3:]/255); out = out*(1-g[..., None])+np.array([34, 18, 40, 255], np.float32)*g[..., None]
    # brazo que saluda
    sal = ss(.85, 1.1, t)*(1-ss(2.7, 3.0, t))+.8*ss(5.0, 5.2, t)*(1-ss(6.3, 6.7, t))
    ang = -5-sal*(11+13*np.sin(2*np.pi*(t-.9)/.6))
    bx, by = gira(gx, gy, 122, 484, ang, 1)
    cap = cv2.remap(brazo, bx.astype(np.float32), by.astype(np.float32), cv2.INTER_CUBIC, borderValue=0)
    giro = np.deg2rad(-33); c_, s_ = np.cos(giro)/.62, np.sin(giro)/.62; mx, my = bx-111, by-433
    mn_ = cv2.remap(mano, (890-(c_*mx-s_*my)).astype(np.float32), (562+s_*mx+c_*my).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    out = np.clip(out, 0, 255)
    for q in (np.clip(cap, 0, 255), mn_): out = q+out*(1-q[..., 3:]/255)
    return out, (inc, vib, dy, est)

def fondo_vertical():
    im = cv2.cvtColor(cv2.imread(f'{LAM}/07_mundo_claro-del-portal.png'), cv2.COLOR_BGR2RGB)
    im = cv2.GaussianBlur(im, (0, 0), 1.3)
    return cv2.resize(im, None, fx=1.86, fy=1.86, interpolation=cv2.INTER_CUBIC).astype(np.float32)

def brillo(img, x, y, r, f, col=(255, 214, 90)):
    x0, x1, y0, y1 = int(max(x-r*3, 0)), int(min(x+r*3, W)), int(max(y-r*3, 0)), int(min(y+r*3, H))
    if x1 <= x0 or y1 <= y0: return
    Y, X = np.mgrid[y0:y1, x0:x1]; g = np.exp(-((X-x)**2+(Y-y)**2)/(2*r*r))*f
    z = img[y0:y1, x0:x1]; z += (255-z)*(np.array(col)/255)*g[..., None]
def estrella(d, x, y, r, col, giro=0):
    d.polygon([(x+(r if i % 2 == 0 else r*.52)*np.sin(giro+i*np.pi/5), y-(r if i % 2 == 0 else r*.52)*np.cos(giro+i*np.pi/5)) for i in range(10)], fill=col)

def rotulo(txt, e):
    f = ImageFont.truetype(f'{AQUI}/fuentes/Baloo2-ExtraBold.ttf', int(82*e)); w = f.getlength(txt)
    im = Image.new('RGBA', (W, 200)); d = ImageDraw.Draw(im)
    d.text((W/2, 100), txt, font=f, anchor='mm', fill='white', stroke_width=max(1, int(11*e)), stroke_fill=(88, 13, 145)); return im

def componer(t, act, fondo, boca, logo):
    p = 1.0+.02*t/DUR; fh, fw = fondo.shape[:2]
    cw, ch = W/p, H/p; x0 = 620+18*np.sin(t*.3)-cw/2+0; y0 = fh-ch
    M = np.float32([[1/p, 0, x0], [0, 1/p, y0]])
    img = cv2.warpAffine(fondo, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
    capa, (inc, vib, dy, est) = cuadro(t, *act, boca)
    # sombra
    cerca = np.clip(1-abs(dy)/500, 0, 1)
    so = np.zeros((H, W), np.float32); cv2.ellipse(so, (CX, SUELO+2), (int(225*(.5+.5*cerca)), 30), 0, 0, 360, 1, -1)
    so = cv2.GaussianBlur(so, (0, 0), 15)*.5*cerca; img = img*(1-so[..., None])+np.array([60, 25, 70])*so[..., None]
    img = capa[..., :3]+img*(1-capa[..., 3:]/255)
    # las estrellas de las antenas se encienden en la última frase
    luz = .18+.6*ss(4.9, 5.7, t)*(1-.35*ss(7, 8, t))
    for (ax, ay, px, py, s) in ((168, 126, 226, 186, 1), (339, 119, 282, 172, -.8)):
        vv = vib*s+(4*np.sin(2*np.pi*t*.9) if s < 0 else 0); r = np.deg2rad(vv)
        qx, qy = px+np.cos(r)*(ax-px)-np.sin(r)*(ay-py), py+np.sin(r)*(ax-px)+np.cos(r)*(ay-py)
        r = np.deg2rad(inc); ux, uy = 258+np.cos(r)*(qx-258)-np.sin(r)*(qy-462), 462+np.sin(r)*(qx-258)+np.cos(r)*(qy-462)
        brillo(img, CX+(ux-247)*ESC, SUELO+dy+(uy-853)*ESC*est, 52, luz)
    img = np.clip(img, 0, 255).astype(np.uint8)
    im = Image.fromarray(img).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA')
    rng = np.random.RandomState(4)      # destellos lentos
    for _ in range(16):
        x, y, v, f, r = rng.uniform(40, W-40), rng.uniform(250, 1500), rng.uniform(18, 40), rng.uniform(0, 6.28), rng.uniform(8, 17)
        a = (.5+.5*np.sin(t*1.5+f))*(.35+.65*ss(4.9, 5.7, t))
        if abs(x-CX) > 330 or y < 500: estrella(d, x+14*np.sin(t*.7+f), y-v*t, r, (255, 233, 130, int(230*a)), t*.4+f)
    for a, b, txt, _ in GUION:
        fin = b+.35
        if a-.05 <= t < fin:
            e = .75+.25*min(rebote(t-a+.05), 1.12); r = rotulo(txt, e)
            if t > fin-.15: r.putalpha(r.getchannel('A').point(lambda v: int(v*(fin-t)/.15)))
            im.alpha_composite(r, (0, 1665))
    if t > 6.9:
        e = max(rebote(t-6.9), .01); w = int(440*e); L = logo.resize((w, max(1, int(w*logo.height/logo.width))), Image.LANCZOS)
        im.alpha_composite(L, (W//2-w//2, max(0, 215-L.height//2)))
    return im.convert('RGB')

def musica(n):
    """Caja de música y colchón suaves, melodía original."""
    out = np.zeros(n); rng = np.random.RandomState(1)
    def nota(t0, m, dur, v, tipo):
        i = int(t0*SR); k = min(int(dur*SR), n-i)
        if k <= 0: return
        t = np.arange(k)/SR; f = 440*2**((m-69)/12)
        if tipo == 'caja': s = (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*2*f*t)*np.exp(-5*t)+.12*np.sin(2*np.pi*4*f*t)*np.exp(-12*t))*np.exp(-3.2*t)
        else: s = (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*1.003*t))*np.minimum(1, t/.35)*np.minimum(1, (dur-t)/.5)
        s[:120] *= np.linspace(0, 1, min(120, k)); out[i:i+k] += s*v
    p = 60/104
    for c, ac in enumerate([(53, 57, 60), (55, 58, 62), (48, 52, 55), (53, 57, 60)]):
        for m in ac: nota(c*4*p, m, 4*p+.4, .035, 'col')
    for b, m in [(0,77),(1,81),(1.5,84),(2.5,81),(4,82),(5,79),(6,86),(7,82),(8,84),(8.5,82),(9.5,79),(10.5,76),(12,77),(12.5,81),(13,84),(14,89)]: nota(b*p, m, 1.8, .10, 'caja')
    for k, m in enumerate((84, 89, 93, 96)): nota(4.95+k*.11, m+0, 1.6, .06, 'caja')     # se encienden las estrellas
    for k, m in enumerate((89, 93, 101)): nota(6.9+k*.08, m, 1.8, .06, 'caja')            # logo
    i = int(.7*SR); t = np.arange(int(.18*SR))/SR; out[i:i+len(t)] += .16*np.sin(2*np.pi*(95*t-90*t*t))*np.exp(-22*t)
    k = int(.9*SR); out[-k:] *= np.linspace(1, 0, k)
    return out

def _cuadro(a): return np.asarray(componer(a[0], act, fon, a[1], logo)).tobytes()

if __name__ == '__main__':
    arg = sys.argv[1:]; sueltos = None; voz = None
    if '--cuadros' in arg: sueltos = [int(v) for v in arg[arg.index('--cuadros')+1].split(',')]
    elif arg: voz = arg[0]
    n = int(DUR*FPS); env = None; aud = musica(int(DUR*SR))
    if voz:
        tmp = tempfile.mktemp('.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', voz, '-ac', '1', '-ar', str(SR), '-af', 'silenceremove=start_periods=1:start_threshold=-45dB', '-c:a', 'pcm_s16le', tmp], check=True)
        v = wavfile.read(tmp)[1].astype(float)/32768; v *= .8/max(np.abs(v).max(), 1e-6)
        k = GUION[-1][1]-GUION[0][0]
        if len(v)/SR > DUR-GUION[0][0]-.3: sys.exit(f'La grabación dura {len(v)/SR:.1f} s; el máximo es {DUR-GUION[0][0]-.3:.1f} s.')
        # rótulos y gestos conservan su tiempo: conviene decir las frases con las pausas del guion
        i = int(GUION[0][0]*SR); pista = np.zeros(len(aud)); pista[i:i+len(v)] = v
        e = np.sqrt(nd.uniform_filter1d(pista**2, int(.05*SR))); env = np.clip(e/np.percentile(e[e > .01], 85), 0, 1)
        aud = aud*(1-.55*np.clip(nd.uniform_filter1d((e > .02).astype(float), int(.3*SR)), 0, 1))+pista
    boca = lambda t: float(env[min(int(t*SR), len(env)-1)]) if voz else boca_guion(t)
    def boca2(t):       # al terminar de hablar vuelve a la sonrisa abierta
        sonrie = ss(.0, .3, t)*(1-ss(.8, .95, t))+ss(6.5, 6.8, t)
        return max(boca(t), .82*sonrie, .1)
    act = preparar(); fon = fondo_vertical(); logo = Image.open(f'{LAM}/logo-briti.png').convert('RGBA')
    if sueltos:
        for q in sueltos: componer(q/FPS, act, fon, boca2(q/FPS), logo).save(f'{tempfile.gettempdir()}/briti_{q:03d}.png')
        sys.exit()
    wav = tempfile.mktemp('.wav'); wavfile.write(wav, SR, (np.clip(aud, -1, 1)*32000).astype(np.int16))
    sal = os.path.join(AQUI, 'briti_saludo_'+('con-voz' if voz else 'prueba-sin-voz')+'.mp4')
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
        '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-18:TP=-2', '-ar', '48000', '-movflags', '+faststart', '-shortest', sal], stdin=subprocess.PIPE)
    cv2.setNumThreads(1)
    with get_context('fork').Pool(os.cpu_count()) as p:
        for b in p.imap(_cuadro, [(q/FPS, boca2(q/FPS)) for q in range(n)], chunksize=2): ff.stdin.write(b)
    ff.stdin.close(); ff.wait(); print(sal)
