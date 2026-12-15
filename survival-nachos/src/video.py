"""Edición con ffmpeg: segmentos (velocidad, zoom, reversa), textos y ensamblado."""
import hashlib
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "fonts")
WORK = os.environ.get("NACHOS_WORK", "/tmp/claude-0/s/409559949017/scratchpad/nachos")
HQ = os.path.join(WORK, "hq")
CACHE = os.path.join(WORK, "segs")
os.makedirs(CACHE, exist_ok=True)

# Paleta de Survival Bistro Bar (guía de marca)
AZUL = (13, 45, 77)
TURQUESA = (47, 167, 199)
ARENA = (242, 230, 209)
GRIS = (214, 221, 227)
MADERA = (217, 182, 140)
BLANCO = (255, 255, 255)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(" ".join(cmd) + "\n" + r.stderr[-3000:])
    return r


def seg(clip, t_in, dur, speed=1.0, z0=1.0, z1=None, ox=0.5, oy=0.5, reverse=False):
    """Un plano: `dur` s de salida, desde `t_in` del clip a `speed`x.

    z0→z1: zoom (1 = encuadre completo) animado a lo largo del plano.
    ox, oy: hacia dónde se ancla el recorte cuando hay zoom (0..1).
    reverse: el plano se reproduce al revés (rebobinado).
    """
    z1 = z0 if z1 is None else z1
    key = json.dumps([clip, t_in, dur, speed, z0, z1, ox, oy, reverse])
    out = os.path.join(CACHE, hashlib.md5(key.encode()).hexdigest()[:12] + ".mp4")
    if os.path.exists(out):
        return out
    src_d = dur * speed
    f = [f"trim=start={t_in}:duration={src_d + 0.05:.4f}", "setpts=PTS-STARTPTS"]
    if speed > 1.5:  # menos fotogramas antes de invertir/acelerar
        f.append(f"fps={min(60, FPS * speed):.3f}")
    if reverse:
        f.append("reverse")
    f += [f"setpts=PTS/{speed}", f"fps={FPS}"]
    if z0 != 1 or z1 != 1:
        z = f"({z0}+({z1}-{z0})*min(t/{dur},1))"
        f.append(f"scale=w='2*trunc({W / 2}*{z})':h='2*trunc({H / 2}*{z})':eval=frame:flags=bicubic")
        f.append(f"crop={W}:{H}:'(iw-{W})*{ox}':'(ih-{H})*{oy}'")
    f.append(f"trim=duration={dur},format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HQ, f"{clip}.mov"), "-vf", ",".join(f),
         "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-r", str(FPS), out])
    return out


def concat(paths, out):
    lst = out + ".txt"
    with open(lst, "w") as fh:
        for p in paths:
            fh.write(f"file '{p}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
    return out


def xfade_chain(items, out):
    """items: [(path, dur, transition_to_next or None, tdur)]"""
    inputs, fl = [], []
    for p, *_ in items:
        inputs += ["-i", p]
    prev, acc = "[0:v]", items[0][1]
    for i in range(1, len(items)):
        tr, td = items[i - 1][2], items[i - 1][3]
        lab = f"[v{i}]"
        if tr:
            fl.append(f"{prev}[{i}:v]xfade=transition={tr}:duration={td}:offset={acc - td:.4f}{lab}")
            acc += items[i][1] - td
        else:
            fl.append(f"{prev}[{i}:v]concat=n=2:v=1:a=0{lab}")
            acc += items[i][1]
        prev = lab
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fl), "-map", prev,
         "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-r", str(FPS), out])
    return out, acc


# --------------------------------------------------------------- textos
def font(name, size, var=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if var:
        f.set_variation_by_name(var)
    return f


def _wrap(draw, text, fnt, maxw):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split(" "):
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=fnt) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def text_png(path, items):
    """items: lista de dicts {text, font, size, y, color, box, align, var, shadow, maxw, ls}.

    `y` es el centro vertical del bloque. `box`: color RGBA de la cápsula de fondo.
    """
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for it in [i for i in items if i.get("grad")]:
        y0, y1, a = it["grad"]  # degradado oscuro suave para legibilidad
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for y in range(y0, y1):
            u = (y - y0) / (y1 - y0)
            k = 1 - u if y0 == 0 else __import__("math").sin(__import__("math").pi * u)
            gd.line([(0, y), (W, y)], fill=(8, 22, 38, int(a * k ** 1.6)))
        img = Image.alpha_composite(img, g)
    items = [i for i in items if not i.get("grad")]
    for it in items:
        fnt = font(it.get("font", "Poppins-SemiBold.ttf"), it["size"], it.get("var"))
        d = ImageDraw.Draw(img)
        lines = _wrap(d, it["text"], fnt, it.get("maxw", 900))
        asc, desc = fnt.getmetrics()
        lh = int((asc + desc) * it.get("ls", 1.08))
        bh = lh * len(lines)
        y0 = int(it["y"] - bh / 2)
        widths = [d.textlength(l, font=fnt) for l in lines]
        x_c = it.get("x", W / 2)
        if it.get("box"):
            padx, pady = it.get("padx", 34), it.get("pady", 20)
            bw = max(widths)
            box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            bd = ImageDraw.Draw(box)
            bd.rounded_rectangle([x_c - bw / 2 - padx, y0 - pady, x_c + bw / 2 + padx, y0 + bh + pady - (lh - asc - desc) - desc * 0.25],
                                 radius=it.get("radius", 26), fill=it["box"])
            img = Image.alpha_composite(img, box)
            d = ImageDraw.Draw(img)
        if it.get("shadow", True) and not it.get("box"):
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            for i, l in enumerate(lines):
                sd.text((x_c - widths[i] / 2 + 2, y0 + i * lh + 4), l, font=fnt, fill=(0, 0, 0, it.get("shadow_a", 150)))
            sh = sh.filter(ImageFilter.GaussianBlur(it.get("blur", 9)))
            img = Image.alpha_composite(img, sh)
            d = ImageDraw.Draw(img)
        col = tuple(it.get("color", BLANCO)) + ((255,) if len(it.get("color", BLANCO)) == 3 else ())
        tracking = it.get("tracking", 0)
        for i, l in enumerate(lines):
            if tracking:
                tw = sum(d.textlength(ch, font=fnt) for ch in l) + tracking * (len(l) - 1)
                x = x_c - tw / 2
                for ch in l:
                    d.text((x, y0 + i * lh), ch, font=fnt, fill=col)
                    x += d.textlength(ch, font=fnt) + tracking
            else:
                d.text((x_c - widths[i] / 2, y0 + i * lh), l, font=fnt, fill=col)
    if any(it.get("logo") for it in items):
        pass
    img.save(path)
    return path


def finish(base, overlays, audio_wav, out, crf=18):
    """overlays: [(png, start, end, fade)] sobre `base`; mezcla `audio_wav`."""
    inputs = ["-i", base]
    for png, s, e, fd in overlays:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{e - s:.3f}", "-i", png]
    inputs += ["-i", audio_wav]
    fl, prev = [], "[0:v]"
    for i, (png, s, e, fd) in enumerate(overlays, start=1):
        dd = e - s
        fi = f"fade=in:st=0:d={fd}:alpha=1"
        fo = f",fade=out:st={max(0, dd - fd):.3f}:d={fd}:alpha=1" if fd else ""
        fl.append(f"[{i}:v]format=rgba,{fi if fd else 'null'}{fo},setpts=PTS+{s:.3f}/TB[o{i}]")
        fl.append(f"{prev}[o{i}]overlay=0:0:enable='between(t,{s:.3f},{e:.3f})':eof_action=pass[b{i}]")
        prev = f"[b{i}]"
    if not overlays:
        fl.append("[0:v]null[b0]")
        prev = "[b0]"
    a = len(overlays) + 1
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fl), "-map", prev, "-map", f"{a}:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-r", str(FPS), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out])
    return out


def loudnorm(path):
    """Normaliza a -14 LUFS / -1.5 dBTP (estándar Reels/TikTok) sin tocar la imagen."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = r.stderr[r.stderr.rfind("{"): r.stderr.rfind("}") + 1]
    m = json.loads(js)
    tmp = path + ".tmp.mp4"
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    run(["ffmpeg", "-v", "error", "-y", "-i", path, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af", af,
         "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", tmp])
    os.replace(tmp, path)
