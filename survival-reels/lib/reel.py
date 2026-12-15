"""Motor de edición para los Reels de Survival Bistro Bar.

Compositor por fotogramas: cada toma (video o foto) produce fotogramas 1080x1920,
se aplican transiciones y gráficos en numpy, y se codifica con ffmpeg.
El audio se arma aparte (sonido original + música + efectos) y se mezcla al final.
"""
import glob
import json
import math
import os
import subprocess
import functools

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:  # pragma: no cover
    pass

W, H, FPS, SR = 1080, 1920, 30, 48000
SCRATCH = os.environ.get("SURVIVAL_RAW", "/tmp/claude-0/s/150278790859/scratchpad")
RAW = os.path.join(SCRATCH, "raw")
FONTS = os.path.expanduser("~/.fonts")
SFX_DIR = "/root/.claude/plugins/cache/hyperframes/hyperframes/0.10.41/skills/media-use/audio/assets/sfx"

# Paleta de la guía de marca de Survival
AZUL = (13, 45, 77)        # #0D2D4D azul profundo
TURQ = (47, 167, 199)      # #2FA7C7 turquesa
ARENA = (242, 230, 209)    # #F2E6D1 arena suave
GRIS = (214, 221, 227)     # #D6DDE3 gris claro
MADERA = (217, 182, 140)   # #D9B68C madera clara
BLANCO = (255, 255, 255)
NEGRO = (8, 10, 14)


# ---------------------------------------------------------------- fuentes ---
def font(name, size):
    """name: 'cinzel-600', 'montserrat-700', 'montserrat-400-italic'..."""
    parts = name.split("-")
    fam, w = parts[0], parts[1]
    st = parts[2] if len(parts) > 2 else "normal"
    return _font(os.path.join(FONTS, f"{fam}-{w}-{st}.ttf"), size)


@functools.lru_cache(maxsize=256)
def _font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- fuentes de material ---
def find(name):
    """Busca un archivo descargado por su nombre original (p. ej. 'IMG_4310' o 'DSC05958')."""
    hits = []
    for p in glob.glob(os.path.join(RAW, "*")):
        b = os.path.basename(p)
        stem = os.path.splitext(b)[0]
        if stem.endswith("_" + name) or b.endswith("_" + name):
            hits.append(p)
    # preferir video sobre foto cuando el nombre coincide en ambos
    hits.sort(key=lambda p: (not p.lower().endswith((".mov", ".mp4")), len(p)))
    if not hits:
        raise FileNotFoundError(name)
    return hits[0]


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout
    return float(out.strip())


# ---------------------------------------------------------------- easing ---
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def back_out(x, s=1.7):
    x = clamp(x) - 1
    return x * x * ((s + 1) * x + s) + 1


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- tomas ---
class VideoShot:
    """Toma de video. start: segundo en el original. dur: duración en el reel.
    speed < 1 = cámara lenta (los originales son de 60 fps), > 1 = acelerado.
    zoom: (z0, z1) acercamiento progresivo; center: (cx, cy) en 0..1 del encuadre.
    audio: usar el sonido original (solo si speed == 1)."""

    kind = "video"

    def __init__(self, name, start=0.0, dur=2.0, speed=1.0, zoom=(1.0, 1.0), center=(0.5, 0.5),
                 audio=False, gain=1.0, grade=None, flip=False, ease=True, center_end=None):
        self.src = find(name)
        self.name = name
        self.start, self.dur, self.speed = start, dur, speed
        self.zoom, self.center, self.center_end = zoom, center, center_end or center
        self.audio, self.gain, self.grade, self.flip, self.ease = audio, gain, grade, flip, ease

    def frames(self, grade):
        g = self.grade if self.grade is not None else grade
        zmax = max(self.zoom)
        dec = 1.0 if zmax <= 1.02 else min(2.0, zmax)
        dw, dh = int(W * dec) // 2 * 2, int(H * dec) // 2 * 2
        n = int(round(self.dur * FPS))
        vf = [f"setpts=(PTS-STARTPTS)/{self.speed}", f"fps={FPS}",
              f"scale={dw}:{dh}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={dw}:{dh}"]
        if g:
            vf.append(g)
        if self.flip:
            vf.append("hflip")
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{self.start:.3f}", "-i", self.src, "-t", f"{self.dur * self.speed + 0.5:.3f}",
               "-vf", ",".join(vf), "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=dw * dh * 3 * 4)
        last = None
        for i in range(n):
            buf = p.stdout.read(dw * dh * 3)
            if len(buf) == dw * dh * 3:
                last = np.frombuffer(buf, np.uint8).reshape(dh, dw, 3)
            fr = last
            u = i / max(1, n - 1)
            e = ease_in_out(u) if self.ease else u
            z = lerp(self.zoom[0], self.zoom[1], e)
            cx = lerp(self.center[0], self.center_end[0], e)
            cy = lerp(self.center[1], self.center_end[1], e)
            yield crop_zoom(fr, z / dec * (dw / W), cx, cy)
        p.stdout.close()
        p.kill()


class PhotoShot:
    """Foto con movimiento tipo Ken Burns. mode 'cover' llena el cuadro;
    'fit' coloca la foto entera sobre una versión desenfocada de sí misma."""

    kind = "photo"

    def __init__(self, name, dur=2.0, zoom=(1.0, 1.12), center=(0.5, 0.5), center_end=None, mode="cover",
                 grade=None, fit_scale=1.0, rotate=0.0):
        self.src = find(name)
        self.name = name
        self.dur, self.zoom, self.center = dur, zoom, center
        self.center_end = center_end or center
        self.mode, self.grade, self.fit_scale, self.rotate = mode, grade, fit_scale, rotate
        self.audio = False

    def _base(self, grade):
        key = (self.src, self.mode, self.grade or grade, self.fit_scale)
        if key in _photo_cache:
            return _photo_cache[key]
        im = ImageOps.exif_transpose(Image.open(self.src)).convert("RGB")
        if self.mode == "cover":
            s = max(W / im.width, H / im.height) * 1.6
            im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            arr = np.asarray(im)
        else:
            bg = im.copy()
            s = max(W / bg.width, H / bg.height)
            bg = bg.resize((int(bg.width * s) + 2, int(bg.height * s) + 2), Image.BILINEAR)
            bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
            bg = bg.filter(ImageFilter.GaussianBlur(40))
            bg = Image.blend(bg, Image.new("RGB", bg.size, (0, 0, 0)), 0.35)
            s2 = W / im.width * self.fit_scale
            fg = im.resize((int(im.width * s2), int(im.height * s2)), Image.LANCZOS)
            canvas = bg.copy()
            canvas.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
            canvas = canvas.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS)
            arr = np.asarray(canvas)
        g = self.grade if self.grade is not None else grade
        if g:
            arr = ffgrade(arr, g)
        _photo_cache[key] = arr
        return arr

    def frames(self, grade):
        arr = self._base(grade)
        ih, iw = arr.shape[:2]
        n = int(round(self.dur * FPS))
        base = max(W / iw, H / ih)  # escala para cubrir el cuadro
        for i in range(n):
            u = ease_in_out(i / max(1, n - 1))
            z = lerp(self.zoom[0], self.zoom[1], u)
            cx = lerp(self.center[0], self.center_end[0], u)
            cy = lerp(self.center[1], self.center_end[1], u)
            s = base * z
            # el punto (cx, cy) de la imagen va al centro del cuadro, sin salirse de los bordes
            vw, vh = W / s, H / s
            x0 = clamp(cx * iw - vw / 2, 0, iw - vw)
            y0 = clamp(cy * ih - vh / 2, 0, ih - vh)
            M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
            if self.rotate:
                R = cv2.getRotationMatrix2D((W / 2, H / 2), self.rotate * (u - 0.5), 1.0)
                M = (np.vstack([R, [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]]))[:2].astype(np.float32)
            yield cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_REFLECT)


class ColorShot:
    kind = "color"

    def __init__(self, color=AZUL, dur=1.0):
        self.color, self.dur, self.audio = color, dur, False

    def frames(self, grade):
        fr = np.zeros((H, W, 3), np.uint8)
        fr[:] = self.color
        for _ in range(int(round(self.dur * FPS))):
            yield fr


_photo_cache = {}


def crop_zoom(fr, z, cx, cy):
    h, w = fr.shape[:2]
    if abs(z - 1.0) < 1e-3 and w == W and h == H:
        return fr
    vw, vh = w / z, h / z
    x0 = clamp(cx * w - vw / 2, 0, w - vw)
    y0 = clamp(cy * h - vh / 2, 0, h - vh)
    s = W / vw
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def ffgrade(arr, vf):
    """Aplica un filtro de ffmpeg a una imagen (para que fotos y videos compartan la misma corrección)."""
    h, w = arr.shape[:2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-",
                        "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], input=np.ascontiguousarray(arr).tobytes(), capture_output=True)
    if p.returncode or not p.stdout:
        raise RuntimeError("ffgrade: " + p.stderr.decode()[-400:])
    return np.frombuffer(p.stdout, np.uint8).reshape(h, w, 3)


# ---------------------------------------------------------------- texto ---
@functools.lru_cache(maxsize=512)
def text_img(text, fname="montserrat-700", size=80, fill=BLANCO, stroke=0, stroke_fill=NEGRO, shadow=0.0,
             box=None, pad=(36, 20), radius=24, align="center", spacing=1.15, max_w=W - 140, tracking=0):
    """Devuelve un np.array RGBA con el texto (multilínea con \n o ajuste automático)."""
    f = font(fname, size)
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(" "), ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if _tw(f, t, tracking) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        lines.append(cur)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * spacing)
    tw = max(_tw(f, ln, tracking) for ln in lines) if lines else 0
    th = lh * len(lines) - int((asc + desc) * (spacing - 1))
    px, py = (pad if box else (0, 0))
    m = stroke + int(shadow * 2) + 4
    iw, ih = tw + 2 * px + 2 * m, th + 2 * py + 2 * m
    im = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle([m, m, iw - m, ih - m], radius=radius, fill=box)
    if shadow:
        sh = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        _draw_lines(sd, lines, f, m + px, m + py + int(shadow * 0.6), tw, lh, align, (0, 0, 0, 170), 0, None, tracking)
        sh = sh.filter(ImageFilter.GaussianBlur(shadow))
        im = Image.alpha_composite(sh, im)
        d = ImageDraw.Draw(im)
    _draw_lines(d, lines, f, m + px, m + py, tw, lh, align, fill, stroke, stroke_fill, tracking)
    return np.asarray(im)


def _tw(f, t, tracking):
    return int(f.getlength(t) + tracking * max(0, len(t) - 1))


def _draw_lines(d, lines, f, x0, y0, tw, lh, align, fill, stroke, stroke_fill, tracking):
    for i, ln in enumerate(lines):
        lw = _tw(f, ln, tracking)
        x = x0 + (tw - lw) / 2 if align == "center" else (x0 + tw - lw if align == "right" else x0)
        y = y0 + i * lh
        if tracking:
            for ch in ln:
                d.text((x, y), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
                x += f.getlength(ch) + tracking
        else:
            d.text((x, y), ln, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)


def blend(frame, rgba, x, y, alpha=1.0, scale=1.0, anchor="center"):
    """Pega un RGBA sobre el cuadro. (x, y) es el punto de anclaje en píxeles."""
    if alpha <= 0.003:
        return frame
    img = rgba
    if abs(scale - 1) > 1e-3:
        nw, nh = max(1, int(img.shape[1] * scale)), max(1, int(img.shape[0] * scale))
        img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    h, w = img.shape[:2]
    if anchor == "center":
        x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    elif anchor == "topleft":
        x0, y0 = int(round(x)), int(round(y))
    elif anchor == "top":
        x0, y0 = int(round(x - w / 2)), int(round(y))
    elif anchor == "bottom":
        x0, y0 = int(round(x - w / 2)), int(round(y - h))
    else:
        raise ValueError(anchor)
    FH, FW = frame.shape[:2]
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(FW, x0 + w), min(FH, y0 + h)
    if fx0 >= fx1 or fy0 >= fy1:
        return frame
    sub = img[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = sub[..., 3:4].astype(np.float32) / 255.0 * alpha
    region = frame[fy0:fy1, fx0:fx1, :3].astype(np.float32)
    frame[fy0:fy1, fx0:fx1, :3] = (region * (1 - a) + sub[..., :3].astype(np.float32) * a).astype(np.uint8)
    if frame.shape[2] == 4:  # destino con alfa: conservar la cobertura del lienzo
        fa = frame[fy0:fy1, fx0:fx1, 3:4].astype(np.float32)
        frame[fy0:fy1, fx0:fx1, 3:4] = np.maximum(fa, a * 255).astype(np.uint8)
    return frame


@functools.lru_cache(maxsize=8)
def vignette(strength=0.55, power=2.2):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    return (1 - strength * np.clip(r, 0, 1) ** power)[..., None].astype(np.float32)


@functools.lru_cache(maxsize=8)
def gradient(top=0.0, bottom=0.65, start=0.55, color=(0, 0, 0)):
    """Degradado oscuro vertical para que el texto se lea (alpha por fila)."""
    y = np.linspace(0, 1, H, dtype=np.float32)
    a = np.where(y < start, top * (1 - y / max(start, 1e-3)), bottom * ((y - start) / max(1 - start, 1e-3)))
    a = np.clip(a, 0, 1)
    return a[:, None, None]


def apply_gradient(frame, g, color=(0, 0, 0)):
    f = frame.astype(np.float32)
    f = f * (1 - g) + np.array(color, np.float32) * g
    return f.astype(np.uint8)


def flash(frame, amount, color=(255, 255, 255)):
    if amount <= 0:
        return frame
    f = frame.astype(np.float32)
    return (f * (1 - amount) + np.array(color, np.float32) * amount).astype(np.uint8)


def grain(frame, amount=6, seed=0):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (H // 2, W // 2, 1)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(frame.astype(np.float32) + n, 0, 255).astype(np.uint8)


def shake(frame, amp, seed):
    rng = np.random.default_rng(seed)
    dx, dy = rng.uniform(-amp, amp, 2)
    M = np.float32([[1.02, 0, dx - W * 0.01], [0, 1.02, dy - H * 0.01]])
    return cv2.warpAffine(frame, M, (W, H), borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- línea de tiempo ---
class Timeline:
    """shots: lista de (shot, transición_de_entrada, duración_transición).
    Transiciones: 'cut', 'fade' (fundido cruzado), 'black' (por negro), 'whip' (barrido),
    'flash' (destello), 'zoom' (empuje)."""

    def __init__(self, grade=""):
        self.items = []
        self.grade = grade
        self.fx = []  # funciones fx(frame, t, i) -> frame, en orden

    def add(self, shot, trans="cut", td=0.0):
        self.items.append((shot, trans, td))
        return self

    def layout(self):
        t, out = 0.0, []
        for i, (s, tr, td) in enumerate(self.items):
            if i > 0 and tr in ("fade", "whip", "zoom"):
                t -= td
            out.append((t, s, tr, td))
            t += s.dur
        return out, t

    @property
    def length(self):
        return self.layout()[1]

    def starts(self):
        return [st for st, *_ in self.layout()[0]]

    def render(self, out_path, audio_path=None, crf=17, preview=False, only=None):
        lay, total = self.layout()
        n = int(round(total * FPS))
        gens = {}
        cur = {}

        def get(idx, fi):
            # fi = índice de fotograma dentro de la toma
            if idx not in gens:
                gens[idx] = lay[idx][1].frames(self.grade)
                cur[idx] = (-1, None)
            k, fr = cur[idx]
            while k < fi:
                try:
                    fr = next(gens[idx])
                except StopIteration:
                    break
                k += 1
            cur[idx] = (k, fr)
            return fr

        sz = "540x960" if preview else f"{W}x{H}"
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if audio_path:
            cmd += ["-i", audio_path]
        cmd += ["-vf", f"scale={sz}:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast" if preview else "slow", "-crf", str(crf),
                "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(FPS)]
        if audio_path:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-movflags", "+faststart", out_path]
        enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        frames_iter = range(n) if only is None else only
        for f in frames_iter:
            t = f / FPS
            active = [(i, st) for i, (st, s, tr, td) in enumerate(lay) if st - 1e-6 <= t < st + s.dur - 1e-6]
            if not active:
                active = [(len(lay) - 1, lay[-1][0])]
            # liberar generadores ya terminados
            for k in list(gens):
                if k < active[0][0]:
                    try:
                        gens[k].close()
                    except Exception:
                        pass
                    del gens[k], cur[k]
            if len(active) == 1:
                i, st = active[0]
                frame = get(i, int(round((t - st) * FPS))).copy()
                # transiciones de corte con efecto (flash / black) se dibujan sobre la entrada
                _, s, tr, td = lay[i]
                if tr in ("flash", "black") and td > 0 and t - st < td:
                    u = (t - st) / td
                    frame = flash(frame, (1 - u) ** 2, (255, 255, 255) if tr == "flash" else (0, 0, 0))
            else:
                (ia, sta), (ib, stb) = active[0], active[-1]
                a = get(ia, int(round((t - sta) * FPS)))
                b = get(ib, int(round((t - stb) * FPS)))
                _, s, tr, td = lay[ib]
                u = clamp((t - stb) / td)
                frame = transition(a, b, tr, u)
            for fx in self.fx:
                frame = fx(frame, t)
            enc.stdin.write(np.ascontiguousarray(frame).tobytes())
        enc.stdin.close()
        enc.wait()
        return out_path

    def still(self, t, path):
        """Exporta un fotograma (para portadas y revisión)."""
        lay, total = self.layout()
        for i, (st, s, tr, td) in enumerate(lay):
            if st <= t < st + s.dur:
                fi = int(round((t - st) * FPS))
                for k, fr in enumerate(s.frames(self.grade)):
                    if k == fi:
                        frame = fr.copy()
                        break
                for fx in self.fx:
                    frame = fx(frame, t)
                Image.fromarray(frame).save(path, quality=95)
                return path


def transition(a, b, tr, u):
    if tr == "fade":
        e = ease_in_out(u)
        return (a.astype(np.float32) * (1 - e) + b.astype(np.float32) * e).astype(np.uint8)
    if tr == "whip":
        e = ease_in_out(u)
        off = int(e * W)
        out = np.empty_like(a)
        out[:, :W - off] = a[:, off:]
        out[:, W - off:] = b[:, :off]
        k = int(1 + 90 * math.sin(math.pi * u))
        if k > 2:
            out = cv2.blur(out, (k, 1))
        return out
    if tr == "zoom":
        e = ease_in_out(u)
        za = crop_zoom(a, 1 + 0.6 * e, 0.5, 0.5)
        zb = crop_zoom(b, 1.6 - 0.6 * e, 0.5, 0.5)
        m = (za.astype(np.float32) * (1 - e) + zb.astype(np.float32) * e)
        k = int(1 + 30 * math.sin(math.pi * u))
        m = cv2.GaussianBlur(m, (0, 0), k / 6) if k > 3 else m
        return m.astype(np.uint8)
    return b


# ---------------------------------------------------------------- audio ---
def load_audio(path, start=0.0, dur=None, speed=1.0):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", path]
    if dur is not None:
        cmd += ["-t", f"{dur * speed:.3f}"]
    af = []
    if abs(speed - 1) > 1e-3:
        af.append(f"atempo={speed}" if 0.5 <= speed <= 2 else "anull")
    cmd += (["-af", ",".join(af)] if af else []) + ["-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True)
    a = np.frombuffer(p.stdout, np.float32).reshape(-1, 2).copy()
    return a


def sfx(name):
    p = os.path.join(SFX_DIR, name + ".mp3")
    return load_audio(p)


class Mix:
    def __init__(self, length):
        self.n = int(length * SR) + SR
        self.buses = {}

    def bus(self, name):
        if name not in self.buses:
            self.buses[name] = np.zeros((self.n, 2), np.float32)
        return self.buses[name]

    def place(self, sig, t, gain=1.0, bus="fx", fade_in=0.0, fade_out=0.0, maxdur=None):
        b = self.bus(bus)
        s = sig.copy()
        if s.ndim == 1:
            s = np.stack([s, s], 1)
        if maxdur is not None:
            s = s[:int(maxdur * SR)]
        if fade_in > 0:
            k = min(len(s), int(fade_in * SR))
            s[:k] *= np.linspace(0, 1, k)[:, None]
        if fade_out > 0:
            k = min(len(s), int(fade_out * SR))
            s[len(s) - k:] *= np.linspace(1, 0, k)[:, None]
        i = int(t * SR)
        if i < 0:
            s, i = s[-i:], 0
        e = min(self.n, i + len(s))
        b[i:e] += s[:e - i] * gain

    def shot_audio(self, timeline, bus="orig", gain=1.0, fade=0.06):
        """Coloca el sonido original de las tomas de video marcadas con audio=True."""
        for st, s, tr, td in timeline.layout()[0]:
            if getattr(s, "audio", False) and s.kind == "video":
                a = load_audio(s.src, s.start, s.dur, 1.0)
                if len(a) == 0:
                    continue
                a = a[:int(s.dur * SR)]
                self.place(a, st, gain * s.gain, bus, fade, fade)

    def render(self, path, length, gains=None, duck=None, lufs=-14.0):
        gains = gains or {}
        out = np.zeros((self.n, 2), np.float32)
        for k, b in self.buses.items():
            g = gains.get(k, 1.0)
            if duck and k == duck[0]:
                env = envelope(self.buses.get(duck[1], np.zeros_like(b)), 0.12)
                g = g * (1 - duck[2] * np.clip(env / (env.max() + 1e-9) * 3, 0, 1))[:, None]
            out += b * g
        out = out[:int(length * SR)]
        # limitador suave
        out = np.tanh(out * 1.1) / 1.1
        raw = path + ".raw.wav"
        write_wav(raw, out)
        loudnorm(raw, path, lufs)
        os.remove(raw)
        return path


def envelope(sig, win=0.1):
    m = np.abs(sig).mean(1)
    k = int(win * SR)
    c = np.convolve(m, np.ones(k) / k, mode="same")
    return c


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", path],
                   input=a.astype(np.float32).tobytes(), check=True)


def loudnorm(src, dst, lufs=-14.0):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    af = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af + f",aresample={SR}", "-c:a", "pcm_s16le", dst], check=True)


def mux(video, audio, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
