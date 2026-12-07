"""Render the picture for "Café nuevo" v2.
    python3 render_video.py RAW_DIR WORK_DIR        (REUSE=1 keeps shots already rendered)
RAW_DIR holds the original IMG_xxxx.MOV clips and the photos converted to IMG_xxxx.jpg.
Output: WORK/clean.mp4 (no text) and WORK/textos.mp4 (captions, Notes card, highlighter, stickers)."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
from edl import (SHOTS, TEXTS, LOCATION, HOOK, HOOK_ZOOM, GYM_TITLE, GYM_STICKER, NOTES, COOKIE_STICKER, FLASHES, FPS, DUR)

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, WORK = sys.argv[1], sys.argv[2]
for d in ("shots", "ov"): os.makedirs(f"{WORK}/{d}", exist_ok=True)
W, H = 1080, 1920
BIG_W, BIG_H = 2 * W, 2 * H
F = lambda n: f"{HERE}/fonts/{n}"
SEMI, ITAL = F("Poppins-SemiBold.ttf"), F("PlayfairDisplay-Italic.ttf")
INTER, INTER_B = F("Inter-Regular.otf"), F("Inter-Bold.otf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
GRADE = ("colortemperature=temperature={t}:mix=0.7,eq=contrast=1.05:saturation=1.10:brightness=0.005,"
         "curves=all='0/0.03 0.25/0.23 0.5/0.5 0.75/0.77 1/0.97'")

def run(cmd, inp=None):
    r = subprocess.run(cmd, input=inp, capture_output=True)
    if r.returncode: print(r.stderr.decode()[-3000:]); sys.exit(1)

def ease_out_back(u, s=1.6):
    u = min(max(u, 0), 1) - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
def smooth(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)

def encode_frames(frames_iter, n, out, temp, extra=""):
    p = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", GRADE.format(t=temp) + extra + ",format=yuv420p",
                          "-frames:v", str(n), "-c:v", "libx264", "-preset", "medium", "-crf", "14", out], stdin=subprocess.PIPE)
    for im in frames_iter: p.stdin.write(im.convert("RGB").tobytes())
    p.stdin.close(); p.wait()

def load_photo(name): return ImageOps.exif_transpose(Image.open(f"{RAW}/{name}")).convert("RGB")

# ---------- polaroid geometry (shared by the shot and its caption) ----------
PW, PIMG, PM, PB = 860, 760, 50, 200  # card width, image size, side/top margin, bottom margin
PH = PM + PIMG + PB
PCX, PCY = 540, 930
def pol_angle(sid): return -4.0 if "nuevo" in sid else 3.5

def polaroid_frames(sid, src, box, dur):
    photo = load_photo(src); sq = photo.crop(box).resize((PIMG, PIMG), Image.LANCZOS)
    bg = photo.resize((W, int(photo.height * W / photo.width)), Image.LANCZOS)
    bg = bg.crop((0, (bg.height - H) // 2, W, (bg.height - H) // 2 + H)) if bg.height >= H else bg.resize((W, H))
    bg = bg.filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (237, 227, 209)), 0.72)
    rng = np.random.default_rng(3)
    grain = Image.fromarray((rng.normal(0, 5, (H, W, 1)).repeat(3, 2) + 128).clip(0, 255).astype(np.uint8))
    bg = Image.blend(bg, grain, 0.06)
    card = Image.new("RGBA", (PW, PH), (251, 249, 245, 255)); card.paste(sq, (PM, PM))
    ImageDraw.Draw(card).rectangle((PM, PM, PM + PIMG - 1, PM + PIMG - 1), outline=(225, 220, 210, 255), width=2)
    shadow = Image.new("RGBA", (PW + 120, PH + 120), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle((60, 70, 60 + PW, 70 + PH), fill=(40, 28, 18, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    end_a = pol_angle(sid); n = int(round(dur * FPS))
    for i in range(n):
        t = i / FPS; u = ease_out_back(t / 0.45)
        dy = (1 - u) * -1500; ang = end_a + (1 - smooth(t / 0.45)) * (-14 if end_a < 0 else 14)
        frame = bg.copy().convert("RGBA")
        sh = shadow.rotate(ang, resample=Image.BICUBIC, expand=True)
        frame.alpha_composite(sh, (int(PCX - sh.width / 2 + 10), int(PCY + dy - sh.height / 2 + 18)))
        c = card.rotate(ang, resample=Image.BICUBIC, expand=True)
        frame.alpha_composite(c, (int(PCX - c.width / 2), int(PCY + dy - c.height / 2)))
        yield frame

def photo_frames(src, box, dur, z0, z1):
    photo = load_photo(src); x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    n = int(round(dur * FPS))
    for i in range(n):
        z = z0 + (z1 - z0) * smooth(i / max(1, n - 1)); w, h = (x1 - x0) / z, (y1 - y0) / z
        yield photo.transform((W, H), Image.EXTENT, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), Image.BICUBIC)

# ---------- 1. shots ----------
for s in SHOTS:
    sid, kind = s[0], s[1]; out = f"{WORK}/shots/{sid}.mp4"
    if os.path.exists(out) and os.environ.get("REUSE"): continue
    if kind == "clip":
        _, _, src, a, b, d, z0, z1, temp, _amb = s
        n = int(round(d * FPS)); sp = (b - a) / d
        zoom = HOOK_ZOOM if sid == "s01_taza" else f"({z0}+({z1}-{z0})*(t/{d})*(t/{d})*(3-2*t/{d}))"
        vf = (f"setpts=(PTS-STARTPTS)/{sp:.5f},fps={FPS},scale={BIG_W}:{BIG_H},"
              f"scale=w='trunc(iw*{zoom}/2)*2':h=-2:eval=frame:flags=bicubic,"
              f"crop={BIG_W}:{BIG_H}:x='(iw-{BIG_W})/2':y='(ih-{BIG_H})/2',scale={W}:{H}:flags=lanczos,"
              + GRADE.format(t=temp) + (",eq=gamma=1.10:saturation=1.08" if sid == "s13_salida" else "") + ",format=yuv420p")
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", str(a), "-t", str(b - a + 0.2), "-i", f"{RAW}/{src}",
             "-vf", vf, "-frames:v", str(n), "-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "14", out])
    elif kind == "photo":
        _, _, src, box, d, z0, z1, temp = s
        encode_frames(photo_frames(src, box, d, z0, z1), int(round(d * FPS)), out, temp)
    else:
        _, _, src, box, d, _cap, temp = s
        encode_frames(polaroid_frames(sid, src, box, d), int(round(d * FPS)), out, temp)
    print("shot", sid)

with open(f"{WORK}/shots.txt", "w") as f:
    for s in SHOTS: f.write(f"file 'shots/{s[0]}.mp4'\n")
run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/shots.txt",
     "-c", "copy", f"{WORK}/cut.mp4"])

fl = "+".join(f"0.55*exp(-pow((T-{t})/0.09,2))" for t in FLASHES)
finish = (f"color=c=0xFFF4E2:s={W}x{H}:r={FPS}:d={DUR}[w];"
          f"[w]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*min(1,{fl})'[wf];"
          f"[0:v][wf]overlay=format=auto,vignette=angle=PI/5.5,noise=alls=5:allf=t,"
          f"fade=t=out:st={DUR-0.35}:d=0.35:color=0x0F0F0F,format=yuv420p[v]")
run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", f"{WORK}/cut.mp4", "-filter_complex", finish,
     "-map", "[v]", "-t", str(DUR), "-c:v", "libx264", "-preset", "slow", "-crf", "15", f"{WORK}/clean.mp4"])
print("clean done")

# ---------- 2. overlay layers ----------
def emoji_img(code_or_char, size):
    ch = code_or_char if not all(c in "0123456789abcdef" for c in code_or_char) else chr(int(code_or_char, 16))
    im = Image.new("RGBA", (180, 180), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20, 20), ch, font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    im = im.crop(im.getbbox()); return im.resize((int(im.width * size / im.height), size), Image.LANCZOS)

def scrim_and_shadow(items, top, bot):
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a = np.zeros((H, W), np.uint8)
    for yy in range(max(0, top), min(H, bot)):
        u = (yy - top) / (bot - top); a[yy, :] = int(120 * math.sin(math.pi * u) ** 1.2)
    arr = np.zeros((H, W, 4), np.uint8); arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3] = 15, 10, 6, a
    scrim = Image.fromarray(arr, "RGBA")
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for k, txt, f, x, y, c in items:
        if k == "t": sd.text((x, y + 4), txt, font=f, fill=(20, 12, 6, 190))
    return Image.alpha_composite(scrim, sh.filter(ImageFilter.GaussianBlur(10)))

def card(small, bold, emo, y0, big=False):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    fi = ImageFont.truetype(ITAL, 58); fb = ImageFont.truetype(ITAL if big else SEMI, 96 if big else 84)
    y = y0; items = []
    if small:
        w = d.textlength(small, font=fi); items.append(("t", small, fi, (W - w) / 2, y, (247, 240, 228, 255))); y += 82
    lines = bold.split("\n")
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=fb); e = emoji_img(emo, 78) if (emo and i == len(lines) - 1) else None
        x = (W - w - (e.width + 18 if e else 0)) / 2
        items.append(("t", ln, fb, x, y, (255, 255, 255, 255)))
        if e: items.append(("e", e, None, x + w + 18, y + (22 if big else 14), None))
        y += 128 if big else 100
    out = scrim_and_shadow(items, y0 - 170, y + 150); dd = ImageDraw.Draw(out)
    for k, a, f, x, yy, c in items:
        if k == "t": dd.text((x, yy), a, font=f, fill=c)
        else: out.alpha_composite(a, (int(x), int(yy)))
    return out

def location_layer(txt):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = ImageFont.truetype(SEMI, 34); txt = txt.upper(); pin = emoji_img("1f4cd", 36)
    w = sum(d.textlength(ch, font=f) + 5 for ch in txt) - 5; x = (W - w - pin.width - 14) / 2; y = 590
    lay.alpha_composite(pin, (int(x), y + 2)); xx = x + pin.width + 14
    for ch in txt: d.text((xx, y), ch, font=f, fill=(232, 216, 181, 255)); xx += d.textlength(ch, font=f) + 5
    return lay

CARDS = [(a, b, card(s, bo, e, y, big=(s is None))) for (a, b, s, bo, e, y) in TEXTS]
CARDS.append((LOCATION[0], LOCATION[1], location_layer(LOCATION[2])))

def fade_rise(t, a, b, fin=0.28, fout=0.22):
    if t < a or t > b: return 0, 0
    al = min(1, (t - a) / fin, (b - t) / fout); dy = 26 * (1 - (t - a) / 0.45) ** 3 if t - a < 0.45 else 0
    return max(0, al), dy

def with_alpha(im, al):
    if al >= 1: return im
    r = im.copy(); r.putalpha(r.getchannel("A").point(lambda v: int(v * al))); return r

# hook: small italic question, then a big bold answer that pops in with a bounce
(h1_t, h1), (h2_t, h2, h2_e), h_end = HOOK
fh1 = ImageFont.truetype(SEMI, 60); fh2 = ImageFont.truetype(SEMI, 108)
_d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
HY = 200
H1_ITEMS = [("t", h1, fh1, (W - _d.textlength(h1, font=fh1)) / 2, HY, (232, 216, 181, 255))]
H2 = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); h2d = ImageDraw.Draw(H2); h2_items = []
lines = h2.split("\n"); yy = 0
for i, ln in enumerate(lines):
    e = emoji_img(h2_e, 96) if i == len(lines) - 1 else None
    w = h2d.textlength(ln, font=fh2); x = (W - w - (e.width + 20 if e else 0)) / 2
    h2_items.append((ln, x, yy, e, w)); yy += 128
H2S = Image.new("RGBA", H2.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(H2S)
for ln, x, y, e, w in h2_items: sd.text((x, y + 5), ln, font=fh2, fill=(20, 12, 6, 200))
H2 = Image.alpha_composite(H2S.filter(ImageFilter.GaussianBlur(10)), H2); h2d = ImageDraw.Draw(H2)
for ln, x, y, e, w in h2_items:
    h2d.text((x, y), ln, font=fh2, fill=(255, 255, 255, 255))
    if e: H2.alpha_composite(e, (int(x + w + 20), int(y + 18)))
H_BASE = scrim_and_shadow(H1_ITEMS, HY - 200, HY + 110 + 300 + 150)
_hd = ImageDraw.Draw(H_BASE); _hd.text(H1_ITEMS[0][3:5], h1, font=fh1, fill=H1_ITEMS[0][5])
def hook_layer(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a1 = min(1, (t - h1_t) / 0.15, (h_end - t) / 0.12)
    if a1 <= 0: return lay
    s1 = ease_out_back((t - h1_t) / 0.3, 2.0)
    base = with_alpha(H_BASE, a1)
    if s1 < 0.999:
        sc = base.resize((int(W * s1), int(H * s1)), Image.LANCZOS) if s1 > 0.05 else None
        if sc: lay.alpha_composite(sc, (int((W - sc.width) / 2), int(HY + 40 - (HY + 40) * s1)))
    else: lay.alpha_composite(base)
    if t >= h2_t:
        s2 = ease_out_back((t - h2_t) / 0.32, 2.4)
        if s2 > 0.05:
            im = with_alpha(H2, a1).resize((max(1, int(W * s2)), max(1, int(330 * s2))), Image.LANCZOS)
            lay.alpha_composite(im, (int((W - im.width) / 2), int(HY + 95 + 165 - im.height / 2)))
    return lay

# gym title with highlighter
g_a, g_b, g_small, g_bold, g_word = GYM_TITLE
fi = ImageFont.truetype(ITAL, 58); fb = ImageFont.truetype(SEMI, 84); dd0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
GY = 300; g_w = dd0.textlength(g_bold, font=fb); g_x = (W - g_w) / 2
pre = g_bold[: g_bold.index(g_word)]; hx0 = g_x + dd0.textlength(pre, font=fb); hx1 = hx0 + dd0.textlength(g_word, font=fb)
g_items = [("t", g_small, fi, (W - dd0.textlength(g_small, font=fi)) / 2, GY, (247, 240, 228, 255)),
           ("t", g_bold, fb, g_x, GY + 82, (255, 255, 255, 255))]
G_BASE = scrim_and_shadow(g_items, GY - 170, GY + 82 + 100 + 150)
def gym_layer(t):
    lay = G_BASE.copy(); d = ImageDraw.Draw(lay)
    u = smooth((t - (g_a + 0.3)) / 0.4)
    if u > 0:  # highlighter stroke grows left to right behind the word
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
        hd.rounded_rectangle((hx0 - 10, GY + 82 + 46, hx0 - 10 + (hx1 - hx0 + 20) * u, GY + 82 + 104), 14, fill=(200, 169, 106, 235))
        lay.alpha_composite(hl)
    d.text(g_items[0][3:5], g_small, font=fi, fill=g_items[0][5])
    d.text((g_x, GY + 82), g_bold, font=fb, fill=(255, 255, 255, 255))
    return lay

def sticker(img, outline=10):
    a = np.array(img.getchannel("A")); m = Image.fromarray(((a > 40) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * outline + 1))
    base = Image.new("RGBA", (img.width, img.height), (255, 255, 255, 0)); base.putalpha(m)
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); sh.putalpha(m.point(lambda v: v * 90 // 255)); sh = sh.filter(ImageFilter.GaussianBlur(6))
    out = Image.new("RGBA", (img.width + 20, img.height + 20), (0, 0, 0, 0))
    out.alpha_composite(sh, (12, 16)); out.alpha_composite(base, (10, 10)); out.alpha_composite(img, (10, 10)); return out

def pad(im, p): o = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); o.alpha_composite(im, (p, p)); return o
MUSCLE = sticker(pad(emoji_img("1f4aa", 120), 14), 12)

def pop_scale(t, t0):
    u = (t - t0) / 0.35
    if u < 0: return 0
    return ease_out_back(u, 2.2)

def paste_scaled(lay, im, cx, cy, s, ang=0):
    if s <= 0.01: return
    r = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if ang: r = r.rotate(ang, resample=Image.BICUBIC, expand=True)
    lay.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))

# iPhone Notes card
n_a, n_b, n_title, n_lines = NOTES
NX0, NY0, NW = 80, 930, 920
fT, fL, fN = ImageFont.truetype(INTER_B, 50), ImageFont.truetype(INTER, 37), ImageFont.truetype(INTER, 34)
YEL = (227, 164, 0, 255)
NH = 110 + 80 + len(n_lines) * 56 + 40
from edl import NOTES_TYPING
TOTAL_CH = sum(len(l) for l in n_lines)
def notes_layer(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    al = min(1, (t - n_a) / 0.25, (n_b - t) / 0.2); slide = 60 * (1 - smooth((t - n_a) / 0.35))
    y0 = NY0 + slide
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((NX0 + 6, y0 + 14, NX0 + NW + 6, y0 + NH + 14), 38, fill=(30, 20, 10, 110))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((NX0, y0, NX0 + NW, y0 + NH), 38, fill=(255, 255, 255, 250))
    d.text((NX0 + 40, y0 + 34), "‹ Notas", font=fN, fill=YEL)
    d.text((NX0 + NW - 40 - d.textlength("Listo", font=ImageFont.truetype(INTER_B, 34)), y0 + 34), "Listo",
           font=ImageFont.truetype(INTER_B, 34), fill=YEL)
    tt = n_title.replace(" 💪", ""); d.text((NX0 + 40, y0 + 110), tt, font=fT, fill=(28, 28, 30, 255))
    lay.alpha_composite(emoji_img("1f4aa", 48), (int(NX0 + 40 + d.textlength(tt, font=fT) + 14), int(y0 + 116)))
    ta, tb = NOTES_TYPING; k = int(TOTAL_CH * min(1, max(0, (t - ta) / (tb - ta))))
    y = y0 + 110 + 82; caret = None
    for ln in n_lines:
        s = ln[:max(0, min(len(ln), k))]; k -= len(ln)
        col = (28, 28, 30, 255) if not ln.startswith("Batida") else (28, 28, 30, 255)
        font = ImageFont.truetype(INTER_B, 37) if ln.startswith("Batida") else fL
        if s: d.text((NX0 + 40, y), s, font=font, fill=col)
        if 0 < len(s) < len(ln) or (k <= 0 and caret is None and len(s) == len(ln)): caret = (NX0 + 40 + d.textlength(s, font=font), y)
        if k <= 0: break
        y += 56
    if caret and int(t * 3) % 2 == 0: d.rectangle((caret[0] + 3, caret[1] + 4, caret[0] + 6, caret[1] + 44), fill=YEL)
    return with_alpha(lay, max(0, al))

# Power Cookies sticker pill
c_a, c_b, c_txt = COOKIE_STICKER
fp = ImageFont.truetype(SEMI, 40); tw = dd0.textlength(c_txt, font=fp)
PILL = Image.new("RGBA", (int(tw + 70), 86), (0, 0, 0, 0))
ImageDraw.Draw(PILL).rounded_rectangle((0, 0, PILL.width - 1, 85), 43, fill=(200, 169, 106, 255))
ImageDraw.Draw(PILL).text((35, 16), c_txt, font=fp, fill=(255, 255, 255, 255))
PILL = sticker(PILL, 8)

# Polaroid captions (Playfair italic, rotated with the card once it has landed)
POL_CAPS = []
t0 = 0.0
for s in SHOTS:
    if s[1] == "polaroid":
        lay = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); fc = ImageFont.truetype(ITAL, 60)
        dl.text(((PW - dl.textlength(s[5], font=fc)) / 2, PM + PIMG + 52), s[5], font=fc, fill=(58, 46, 37, 255))
        r = lay.rotate(pol_angle(s[0]), resample=Image.BICUBIC, expand=True)
        full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); full.alpha_composite(r, (int(PCX - r.width / 2), int(PCY - r.height / 2)))
        POL_CAPS.append((t0 + 0.5, t0 + s[4] - 0.05, full))
    t0 += s[5] if s[1] == "clip" else s[4]

# ---------- 3. render overlay frames ----------
N = int(DUR * FPS)
for i in range(N):
    t = i / FPS; lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t <= h_end: lay.alpha_composite(hook_layer(t))
    for a, b, im in CARDS:
        al, dy = fade_rise(t, a, b)
        if al > 0:
            tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tmp.alpha_composite(with_alpha(im, al), (0, int(dy))); lay.alpha_composite(tmp)
    if g_a <= t <= g_b:
        al, dy = fade_rise(t, g_a, g_b); tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tmp.alpha_composite(with_alpha(gym_layer(t), al), (0, int(dy))); lay.alpha_composite(tmp)
        paste_scaled(lay, with_alpha(MUSCLE, al), 905, GY + 20, pop_scale(t, GYM_STICKER), 12)
    if n_a <= t <= n_b: lay.alpha_composite(notes_layer(t))
    for a, b, im in POL_CAPS:
        if a <= t <= b: lay.alpha_composite(with_alpha(im, min(1, (t - a) / 0.25, (b - t) / 0.15)))
    if c_a <= t <= c_b:
        paste_scaled(lay, with_alpha(PILL, min(1, (c_b - t) / 0.15)), 650, 1500, pop_scale(t, c_a), -5)
    lay.save(f"{WORK}/ov/{i:04d}.png", compress_level=1)
print("overlay frames done")

run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", f"{WORK}/clean.mp4", "-framerate", str(FPS),
     "-i", f"{WORK}/ov/%04d.png", "-filter_complex", "[0:v][1:v]overlay=format=auto,format=yuv420p[v]",
     "-map", "[v]", "-t", str(DUR), "-c:v", "libx264", "-preset", "slow", "-crf", "15", f"{WORK}/textos.mp4"])
print("video done")
