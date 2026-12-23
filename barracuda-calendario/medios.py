"""Prepara web/img y web/reels.  Uso: python3 medios.py CARPETA_FOTOS CARPETA_REELS"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from posts import P, RES
FOTOS, REELS = sys.argv[1:3]
os.makedirs("web/img", exist_ok=True); os.makedirs("web/reels", exist_ok=True); os.makedirs("fotos-finales", exist_ok=True)
POSTER = {"Sonidos-de-la-barra": .6, "Manos": 1.0, "pulpo": 1.0}
def corte(im, r, fx=.5, fy=.5):
    w, h = im.size; cw, ch = (w, w / r) if w / h < r else (h * r, h)
    x, y = min(max(fx * w - cw / 2, 0), w - cw), min(max(fy * h - ch / 2, 0), h - ch)
    return im.crop((int(x), int(y), int(x + cw), int(y + ch)))
def mini(im, sid): corte(im, 1, .5, .42 if im.height > im.width * 1.5 else .5).resize((400, 400), Image.LANCZOS).save(f"web/img/{sid}-t.jpg", quality=80)
def hacer(p):
    sid, (k, *a) = p["d"], p["src"].split(":")
    if k == "reel":
        f = f"{REELS}/{a[0]}.mp4"
        if not os.path.exists(f): return print("FALTA", a[0])
        if not os.path.exists(f"web/reels/{sid}.mp4"):
            subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-vf","scale=720:1280","-c:v","libx264","-preset","medium","-crf","25","-maxrate","3500k","-bufsize","7M","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",f"web/reels/{sid}.mp4"], check=True)
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(POSTER.get(a[0], 1.2)),"-i",f,"-frames:v","1","-vf","scale=720:1280","-q:v","3",f"web/img/{sid}.jpg"], check=True)
        mini(Image.open(f"web/img/{sid}.jpg"), sid)
    elif k == "car":
        for i, f in enumerate(sorted(glob.glob(f"fuentes/{a[0]}/*.jpg")), 1):
            im = Image.open(f); im.save(f"web/img/{sid}-{i}.jpg", quality=86)
            if i == 1: mini(im, sid)
    elif k in ("pieza", "flyer"):
        im = Image.open(f"fuentes/{'piezas' if k == 'pieza' else 'flyers'}/{a[0]}.jpg"); im.save(f"web/img/{sid}.jpg", quality=88); mini(im, sid)
    else:
        im = Image.open(glob.glob(f"{FOTOS}/*{a[0]}*")[0]).convert("RGB")
        im = corte(im, 1 if len(a) > 3 else .8, float(a[1]), float(a[2])); im = im.resize((1080, round(1080 * im.height / im.width)), Image.LANCZOS)
        im.save(f"fotos-finales/{sid}_{a[0]}.jpg", quality=94); im.save(f"web/img/{sid}.jpg", quality=88); mini(im, sid)
with ThreadPoolExecutor(3) as ex: list(ex.map(hacer, P + RES))
