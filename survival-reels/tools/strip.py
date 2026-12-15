"""Tira de fotogramas de varios clips para elegir puntos de entrada/salida.
Uso: python3 strip.py salida.jpg IMG_4310 IMG_4303 ... [--n 6]"""
import sys, subprocess, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))
from reel import find, duration
from PIL import Image, ImageDraw
args = sys.argv[1:]
n = 6
if "--n" in args:
    i = args.index("--n"); n = int(args[i + 1]); del args[i:i + 2]
out, names = args[0], args[1:]
rows = []
for nm in names:
    p = find(nm); d = duration(p)
    ims = []
    for k in range(n):
        t = d * (k + 0.5) / n
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", p, "-frames:v", "1", "-vf", "scale=-2:400", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        from io import BytesIO
        im = Image.open(BytesIO(r.stdout)).convert("RGB")
        ImageDraw.Draw(im).text((4, 4), f"{nm} {t:.1f}s", fill=(255, 255, 0))
        ims.append(im)
    w = sum(i.width for i in ims); row = Image.new("RGB", (w, 400))
    x = 0
    for i in ims: row.paste(i, (x, 0)); x += i.width
    rows.append(row)
S = Image.new("RGB", (max(r.width for r in rows), 400 * len(rows)))
for k, r in enumerate(rows): S.paste(r, (0, 400 * k))
S.save(out, quality=80)
