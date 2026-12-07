"""Render the picture: each shot -> graded 1080x1920/30 intermediate, then concat, flashes, grain, vignette, text.
    python3 render_video.py RAW_DIR WORK_DIR
RAW_DIR holds the original IMG_xxxx.MOV clips and the photos converted to IMG_xxxx.jpg."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from edl import SHOTS, TEXTS, LOCATION, FLASHES, FPS, DUR

HERE = os.path.dirname(os.path.abspath(__file__))
RAW, WORK = sys.argv[1], sys.argv[2]
os.makedirs(f"{WORK}/shots", exist_ok=True); os.makedirs(f"{WORK}/text", exist_ok=True)
W, H = 1080, 1920
BIG_W, BIG_H = 2 * W, 2 * H  # zoom at 2x for sub-pixel-smooth push-ins

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-3000:]); sys.exit(1)

GRADE = ("colortemperature=temperature={t}:mix=0.7,"
         "eq=contrast=1.05:saturation=1.10:brightness=0.005,"
         "curves=all='0/0.03 0.25/0.23 0.5/0.5 0.75/0.77 1/0.97'")

# ---------- 1. shots ----------
for (sid, src, a, b, d, z0, z1, xc, temp, _amb) in SHOTS:
    out = f"{WORK}/shots/{sid}.mp4"
    if os.path.exists(out) and os.environ.get("REUSE"): continue
    n = int(round(d * FPS))
    zoom = f"({z0}+({z1}-{z0})*(t/{d})*(t/{d})*(3-2*t/{d}))"  # eased push-in
    if src.endswith(".jpg"):
        inp = ["-loop", "1", "-framerate", str(FPS), "-t", str(d), "-i", f"{RAW}/{src}"]
        pre = f"scale=-2:{BIG_H},"
        speed = ""
    else:
        sp = (b - a) / d
        inp = ["-ss", str(a), "-t", str(b - a + 0.2), "-i", f"{RAW}/{src}"]
        pre = f"setpts=(PTS-STARTPTS)/{sp:.5f},fps={FPS},scale={BIG_W}:{BIG_H},"
        speed = ""
    vf = (pre +
          f"scale=w='trunc(iw*{zoom}/2)*2':h=-2:eval=frame:flags=bicubic,"
          f"crop={BIG_W}:{BIG_H}:x='max(0,min(iw-{BIG_W},iw*{xc}-{BIG_W}/2))':y='(ih-{BIG_H})/2',"
          f"scale={W}:{H}:flags=lanczos," + GRADE.format(t=temp) + (",eq=gamma=1.10:saturation=1.08" if sid == "s13_salida" else "") + ",format=yuv420p")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inp, "-vf", vf, "-frames:v", str(n),
         "-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "14", out])
    print("shot", sid, n, "frames")

with open(f"{WORK}/shots.txt", "w") as f:
    for s in SHOTS: f.write(f"file 'shots/{s[0]}.mp4'\n")
run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{WORK}/shots.txt",
     "-c", "copy", f"{WORK}/cut.mp4"])

# ---------- 2. text cards (full-frame transparent PNGs) ----------
SEMI = f"{HERE}/fonts/Poppins-SemiBold.ttf"; ITAL = f"{HERE}/fonts/PlayfairDisplay-Italic.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def emoji_img(code, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), chr(int(code, 16)), font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(im.width * size / im.height), size), Image.LANCZOS)

def card(path, small, bold, emo, y0, big=False):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    fi = ImageFont.truetype(ITAL, 58); fb = ImageFont.truetype(ITAL if big else SEMI, 96 if big else 84)
    y = y0; items = []
    if small:
        w = d.textlength(small, font=fi); items.append(("t", small, fi, (W - w) / 2, y, (247, 240, 228, 255))); y += 82
    lines = bold.split("\n")
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=fb)
        e = emoji_img(emo, 78) if (emo and i == len(lines) - 1) else None
        tw = w + (e.width + 18 if e else 0)
        x = (W - tw) / 2
        items.append(("t", ln, fb, x, y, (255, 255, 255, 255)))
        if e: items.append(("e", e, None, x + w + 18, y + (14 if not big else 22), None))
        y += 128 if big else 100
    # soft shadow for legibility on any background
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for k, a, f, x, yy, c in items:
        if k == "t": sd.text((x, yy + 4), a, font=f, fill=(20, 12, 6, 190))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sp = scrim.load()
    top, bot = y0 - 170, y + 150
    import math
    for yy in range(max(0, top), min(H, bot)):
        u = (yy - top) / (bot - top); a = int(120 * math.sin(math.pi * u) ** 1.2)
        for xx in range(W): sp[xx, yy] = (15, 10, 6, a)
    sh = Image.alpha_composite(scrim, sh)
    out = Image.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 0)), sh)
    d = ImageDraw.Draw(out)
    for k, a, f, x, yy, c in items:
        if k == "t": d.text((x, yy), a, font=f, fill=c)
        else: out.alpha_composite(a, (int(x), int(yy)))
    out.save(path)

for i, (a, b, small, bold, emo, y0) in enumerate(TEXTS):
    card(f"{WORK}/text/t{i}.png", small, bold, emo, y0, big=(small is None))
# location tag under the closing line
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
f = ImageFont.truetype(SEMI, 34); txt = LOCATION[2].upper()
pin = emoji_img("1f4cd", 36); w = d.textlength(txt, font=f) + 5 * (len(txt) - 1)
x = (W - w - pin.width - 14) / 2; y = 590
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
xx = x + pin.width + 14
for ch in txt: sd.text((xx, y + 3), ch, font=f, fill=(20, 12, 6, 200)); xx += d.textlength(ch, font=f) + 5
sh = sh.filter(ImageFilter.GaussianBlur(6)); lay = Image.alpha_composite(lay, sh); d = ImageDraw.Draw(lay)
lay.alpha_composite(pin, (int(x), y + 2)); xx = x + pin.width + 14
for ch in txt: d.text((xx, y), ch, font=f, fill=(232, 216, 181, 255)); xx += d.textlength(ch, font=f) + 5
lay.save(f"{WORK}/text/loc.png")

# ---------- 3. finishing: flashes, grain, vignette (clean version), then text ----------
fl = "+".join(f"0.55*exp(-pow((T-{t})/0.09,2))" for t in FLASHES)
finish = (f"color=c=0xFFF4E2:s={W}x{H}:r={FPS}:d={DUR}[w];"
          f"[w]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*min(1,{fl})'[wf];"
          f"[0:v][wf]overlay=format=auto,vignette=angle=PI/5.5,noise=alls=5:allf=t,"
          f"fade=t=out:st={DUR-0.35}:d=0.35:color=0x0F0F0F,format=yuv420p[v]")
run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", f"{WORK}/cut.mp4", "-filter_complex", finish,
     "-map", "[v]", "-t", str(DUR), "-c:v", "libx264", "-preset", "slow", "-crf", "15", f"{WORK}/clean.mp4"])

inputs = ["-i", f"{WORK}/clean.mp4"]; fc = []; last = "0:v"
cards = [(a, b, f"{WORK}/text/t{i}.png") for i, (a, b, *_r) in enumerate(TEXTS)] + [(LOCATION[0], LOCATION[1], f"{WORK}/text/loc.png")]
for i, (a, b, p) in enumerate(cards):
    inputs += ["-loop", "1", "-framerate", str(FPS), "-t", str(DUR), "-i", p]
    fin, fout = 0.28, 0.22
    fc.append(f"[{i+1}:v]format=rgba,fade=t=in:st={a}:d={fin}:alpha=1,fade=t=out:st={b-fout}:d={fout}:alpha=1[c{i}]")
    # gentle rise: 26 px up while fading in
    fc.append(f"[{last}][c{i}]overlay=x=0:y='if(lt(t,{a}),26,if(lt(t,{a+0.45}),26*pow(1-(t-{a})/0.45,3),0))':"
              f"enable='between(t,{a},{b})'[o{i}]")
    last = f"o{i}"
fc.append(f"[{last}]format=yuv420p[v]")
run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc),
     "-map", "[v]", "-t", str(DUR), "-c:v", "libx264", "-preset", "slow", "-crf", "15", f"{WORK}/textos.mp4"])
print("video done")
