#!/usr/bin/env python3
"""Arma los 4 Reels de desayuno de Survival Bistro Bar con ffmpeg.

Uso:  RAW=/ruta/a/los/MOV python3 build.py [1 2 3 4]
Lee reels.json (tomas + textos) y deja en entregas/:
  SurvivalBistro_Desayuno-RN_Textos_9x16.mp4 y ..._Limpia_9x16.mp4
y en portadas/ la portada de cada Reel.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get("RAW", os.path.join(HERE, "raw"))
W, H, FPS = 1080, 1920, 30
A = lambda *p: os.path.join(HERE, "assets", *p)

SAND = (242, 230, 209)
TURQ = (47, 167, 199)
NAVY = (13, 45, 77)


def font(name, size, wght):
    f = ImageFont.truetype(A(name), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)); print(r.stderr[-3000:]); sys.exit(1)
    return r


# ---------- texto ----------
def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split(" "):
            t = (line + " " + w).strip()
            if d.textlength(t, font=f) <= maxw or not line:
                line = t
            else:
                out.append(line); line = w
        out.append(line)
    return out


def text_png(path, items):
    """items: lista de {txt, y, size, style, color, align} -> PNG 1080x1920 transparente."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(shadow)
    for it in items:
        style = it.get("style", "title")
        size = it.get("size", 66)
        if style == "title":
            f = font("Montserrat.ttf", size, 700)
        elif style == "body":
            f = font("Montserrat.ttf", size, 500)
        elif style == "italic":
            f = font("MontserratItalic.ttf", size, 600)
        elif style == "brand":
            f = font("Cinzel.ttf", size, 600)
        col = tuple(it.get("color", (255, 255, 255)))
        lines = wrap(d, it["txt"], f, it.get("maxw", 900))
        lh = int(size * 1.22)
        y = it["y"]
        if it.get("anchor") == "bottom":
            y -= lh * len(lines)
        for ln in lines:
            tw = d.textlength(ln, font=f)
            x = (W - tw) / 2
            if it.get("pill"):
                pad = int(size * 0.45)
                d.rounded_rectangle([x - pad, y - pad * 0.35, x + tw + pad, y + lh + pad * 0.15 - size * 0.12],
                                    radius=int(lh * 0.5), fill=tuple(it["pill"]))
            else:
                ds.text((x, y + 3), ln, font=f, fill=(0, 0, 0, 200))
            d.text((x, y), ln, font=f, fill=col)
            y += lh
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    out = Image.alpha_composite(shadow, img)
    out.save(path)


def logo_png(path, y=1430, w=330):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lg = Image.open(A("logo_white.png"))
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = lg.split()[3]
    blk = Image.new("RGBA", lg.size, (0, 0, 0, 150)); blk.putalpha(a.point(lambda v: v * 0.6))
    sh.paste(blk, ((W - w) // 2, y + 3), blk)
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    img.paste(lg, ((W - w) // 2, y), lg)
    Image.alpha_composite(sh, img).save(path)


# ---------- tomas ----------
GRADE = ("eq=contrast=1.05:saturation=1.07:gamma=0.98,"
         "colorbalance=rm=0.02:bm=-0.02:rh=0.015:bh=-0.015,unsharp=5:5:0.35")


def render_shot(s, out):
    src = os.path.join(RAW, s["clip"] + ".MOV")
    if not os.path.exists(src):
        src = src[:-4] + ".mov"
    sp = s.get("speed", 1.0)
    dur = (s["out"] - s["in"]) / sp
    n = max(1, round(dur * FPS))
    z0, z1 = s.get("z", [1.0, 1.0]) if isinstance(s.get("z"), list) else [s.get("z", 1.0)] * 2
    cx, cy = s.get("cx", 0.5), s.get("cy", 0.5)
    grade = s.get("grade", "")
    vf = (f"trim={s['in']}:{s['out']},setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
          f"scale=1620:2880:flags=lanczos,"
          f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{cx}':y='(ih-ih/zoom)*{cy}'"
          f":d=1:s={W}x{H}:fps={FPS},{GRADE}{(',' + grade) if grade else ''},setsar=1,format=yuv420p")
    vol = s.get("vol", 0)
    if s.get("mute"):
        af = f"anullsrc=r=48000:cl=stereo,atrim=0:{dur}"
        ain = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        amap = ["-map", "1:a"]
        af_full = ["-filter:a:0", f"atrim=0:{dur}"]
    else:
        tempo = ""
        t = sp
        while t < 0.5:
            tempo += "atempo=0.5,"; t /= 0.5
        if t != 1.0:
            tempo += f"atempo={t},"
        af = (f"atrim={s['in']}:{s['out']},asetpts=PTS-STARTPTS,{tempo}"
              f"highpass=f=60,volume={vol}dB,aresample=48000,aformat=channel_layouts=stereo,"
              f"apad,atrim=0:{dur},afade=t=in:d=0.03,afade=t=out:st={max(0, dur - 0.04)}:d=0.04")
        ain, amap, af_full = [], ["-map", "0:a:0"], ["-af", af]
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src] + ain + [
        "-map", "0:v:0"] + amap + ["-vf", vf] + af_full + [
        "-frames:v", str(n), "-t", f"{n / FPS:.4f}",
        "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-c:a", "pcm_s16le", "-ar", "48000", out]
    run(cmd)
    return n / FPS


def build(num, reel, tmp):
    print(f"Reel {num}: {reel['titulo']}")
    parts, t = [], 0.0
    only_cover = os.environ.get("SOLO_PORTADAS")
    for i, s in enumerate(reel["tomas"]):
        p = os.path.join(tmp, f"r{num}_{i:02d}.mov")
        d = (max(1, round((s["out"] - s["in"]) / s.get("speed", 1.0) * FPS)) / FPS
             if only_cover else render_shot(s, p))
        s["_t0"], s["_t1"] = t, t + d
        t += d
        parts.append(p)
    total = t
    name = f"SurvivalBistro_Desayuno-R{num}"
    out_l = os.path.join(HERE, "entregas", f"{name}_Limpia_9x16.mp4")
    if only_cover:
        return cover(num, reel, tmp, name, out_l)
    lst = os.path.join(tmp, f"r{num}.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    base = os.path.join(tmp, f"r{num}_base.mov")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

    # textos: tiempos relativos a la toma ("toma": idx, "t0"/"t1" opcionales) o absolutos
    ovs = []
    for j, tx in enumerate(reel["textos"]):
        if "toma" in tx:
            sh = reel["tomas"][tx["toma"]]
            t0 = sh["_t0"] + tx.get("t0", 0)
            t1 = sh["_t0"] + tx["t1"] if "t1" in tx else (
                reel["tomas"][tx["hasta"]]["_t1"] if "hasta" in tx else sh["_t1"])
        else:
            t0, t1 = tx["t0"], tx.get("t1", total)
        png = os.path.join(tmp, f"r{num}_tx{j}.png")
        if tx.get("logo"):
            logo_png(png, tx.get("y", 1430), tx.get("w", 330))
        else:
            text_png(png, tx["items"])
        ovs.append((png, t0, min(t1, total)))

    audio = (f"[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,"
             f"afade=t=in:d=0.15,afade=t=out:st={total - 0.35:.3f}:d=0.35[a]")
    vfade = f"fade=t=out:st={total - 0.3:.3f}:d=0.3"
    out_t = os.path.join(HERE, "entregas", f"{name}_Textos_9x16.mp4")
    enc = ["-c:v", "libx264", "-crf", "17", "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p",
           "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    run(["ffmpeg", "-v", "error", "-y", "-i", base, "-filter_complex",
         f"[0:v]{vfade}[v];{audio}", "-map", "[v]", "-map", "[a]"] + enc + [out_l])

    ins, fc, last = ["-i", base], [], "[0:v]"
    for k, (png, t0, t1) in enumerate(ovs):
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{total:.3f}", "-i", png]
        fi = 0.18
        fc.append(f"[{k + 1}:v]format=rgba,fade=t=in:st={t0:.3f}:d={fi}:alpha=1,"
                  f"fade=t=out:st={max(t0, t1 - fi):.3f}:d={fi}:alpha=1[o{k}]")
        fc.append(f"{last}[o{k}]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[v{k}]")
        last = f"[v{k}]"
    fc.append(f"{last}{vfade}[v]")
    fc.append(audio)
    run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
         "-t", f"{total:.3f}"] + enc + [out_t])

    cover(num, reel, tmp, name, out_l)
    print(f"  {total:.1f} s -> {out_t}")
    return total


def cover(num, reel, tmp, name, out_l):
    """Portada 1080x1920; el título va dentro del recorte 3:4 de la cuadrícula (y 240–1680)."""
    pc = reel["portada"]
    sh = reel["tomas"][pc["toma"]]
    fr = os.path.join(tmp, f"r{num}_cover.png")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{sh['_t0'] + pc.get('t', 0):.3f}", "-i", out_l,
         "-frames:v", "1", fr])
    bg = Image.open(fr).convert("RGBA")
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for yy in range(0, 900):
        gd.line([(0, yy), (W, yy)], fill=(8, 28, 48, int(150 * (1 - yy / 900) ** 1.6)))
    bg = Image.alpha_composite(bg, grad)
    tp = os.path.join(tmp, f"r{num}_covtx.png")
    text_png(tp, pc["items"])
    bg = Image.alpha_composite(bg, Image.open(tp))
    bg.convert("RGB").save(os.path.join(HERE, "portadas", f"{name}_Portada.jpg"), quality=93)


if __name__ == "__main__":
    cfg = json.load(open(os.path.join(HERE, "reels.json")))
    want = sys.argv[1:] or [str(i + 1) for i in range(len(cfg))]
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as tmp:
        for i, reel in enumerate(cfg):
            if str(i + 1) in want:
                build(i + 1, reel, tmp)
