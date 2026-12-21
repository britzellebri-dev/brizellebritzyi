#!/usr/bin/env python3
"""Arma los 3 carruseles de Survival Bistro Bar (1080x1350, 4:5) a partir de carruseles.json.

Uso:  FOTOS=/carpeta/con/las/fotos/originales python3 build.py
Cada foto se busca por su nombre (p. ej. HM1A0086) dentro de FOTOS.
"""
import glob, json, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
FOTOS = os.environ.get("FOTOS", os.path.join(HERE, "fotos"))
W, H = 1080, 1350
NAVY = (13, 45, 77)
TURQ = (47, 167, 199)
SAND = (242, 230, 209)
WOOD = (217, 182, 140)
WHITE = (255, 255, 255)


def A(*p):
    return os.path.join(HERE, "assets", *p)


def font(name, size, wght):
    f = ImageFont.truetype(A(name), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def foto(key):
    fs = [f for f in glob.glob(os.path.join(FOTOS, "*")) if key in os.path.basename(f)]
    if not fs:
        sys.exit(f"No encuentro la foto {key} en {FOTOS}")
    im = ImageOps.exif_transpose(Image.open(fs[0])).convert("RGB")
    return im


def crop(im, fx=0.5, fy=0.5, zoom=1.0, w=W, h=H):
    """Recorta a w:h centrando en (fx, fy) (fracciones de la foto); zoom>1 acerca."""
    r = w / h
    iw, ih = im.size
    cw, ch = (iw, iw / r) if iw / ih < r else (ih * r, ih)
    cw, ch = cw / zoom, ch / zoom
    x = min(max(fx * iw - cw / 2, 0), iw - cw)
    y = min(max(fy * ih - ch / 2, 0), ih - ch)
    out = im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((w, h), Image.LANCZOS)
    return ImageEnhance.Contrast(ImageEnhance.Color(out).enhance(1.04)).enhance(1.03)


def wrap(d, text, f, maxw):
    lines = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            t = (line + " " + word).strip()
            if d.textlength(t, font=f) <= maxw or not line:
                line = t
            else:
                lines.append(line); line = word
        lines.append(line)
    return lines


def block(d, x, y, text, f, fill, maxw, lh=1.18, align="left", shadow=None):
    """Escribe un bloque de texto; devuelve la y final."""
    size = f.size
    for ln in wrap(d, text, f, maxw):
        tw = d.textlength(ln, font=f)
        xx = x if align == "left" else (W - tw) / 2
        if shadow is not None:
            shadow.text((xx, y + 3), ln, font=f, fill=(0, 0, 0, 190))
        d.text((xx, y), ln, font=f, fill=fill)
        y += int(size * lh)
    return y


def grad(img, top, bottom, color, alpha_max, reverse=False):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for yy in range(top, bottom):
        t = (yy - top) / max(1, bottom - top)
        a = t if not reverse else 1 - t
        gd.line([(0, yy), (W, yy)], fill=color + (int(alpha_max * a ** 1.5),))
    return Image.alpha_composite(img, g)


def logo(img, x, y, w, color=False):
    lg = Image.open(A("logo_color.png" if color else "logo_white.png")).convert("RGBA")
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    img.alpha_composite(lg, (int(x), int(y)))


def counter(d, n, total, dark=False):
    f = font("Montserrat.ttf", 26, 600)
    t = f"{n}/{total}"
    tw = d.textlength(t, font=f)
    x0, y0 = W - 60 - tw - 28, 52
    d.rounded_rectangle([x0, y0, W - 60, y0 + 46], radius=23,
                        fill=(NAVY + (190,)) if not dark else (SAND + (230,)))
    d.text((x0 + 14, y0 + 8), t, font=f, fill=WHITE if not dark else NAVY)


# ---------- tipos de lámina ----------
def lam_portada(s, n, total):
    im = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1)).convert("RGBA")
    im = grad(im, 0, 640, NAVY, 235, reverse=True)
    im = grad(im, 1080, H, NAVY, 160)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    tx = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(tx), ImageDraw.Draw(sh)
    logo(tx, 60, 56, 150)
    y = 230
    if s.get("antetitulo"):
        y = block(d, 64, y, s["antetitulo"].upper(), font("Montserrat.ttf", 30, 700), SAND, 900, shadow=ds) + 14
    y = block(d, 64, y, s["titulo"], font("Montserrat.ttf", s.get("size", 82), 800), WHITE, 940, 1.08, shadow=ds)
    if s.get("sub"):
        block(d, 64, y + 18, s["sub"], font("MontserratItalic.ttf", 38, 500), SAND, 900, shadow=ds)
    # "Desliza"
    f = font("Montserrat.ttf", 30, 700)
    t = "Desliza  →"
    tw = d.textlength(t, font=f)
    d.rounded_rectangle([W - 64 - tw - 52, H - 128, W - 64, H - 64], radius=32, fill=SAND + (240,))
    d.text((W - 64 - tw - 26, H - 112), t, font=f, fill=NAVY)
    return im, sh, tx


def lam_foto(s, n, total):
    im = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1)).convert("RGBA")
    pos = s.get("texto", "abajo")
    if pos == "abajo":
        im = grad(im, 760, H, NAVY, 245)
    else:
        im = grad(im, 0, 560, NAVY, 240, reverse=True)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    tx = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(tx), ImageDraw.Draw(sh)
    counter(d, n, total)
    ft = font("Montserrat.ttf", s.get("size", 60), 800)
    fb = font("Montserrat.ttf", 34, 500)
    fn = font("Cinzel.ttf", 92, 600)
    # altura del bloque para anclarlo abajo
    lines_t = wrap(d, s["titulo"], ft, 940)
    lines_b = wrap(d, s.get("texto_largo", ""), fb, 930) if s.get("texto_largo") else []
    hb = (int(fn.size * 1.0) if s.get("num") else 0) + len(lines_t) * int(ft.size * 1.08) + \
         (18 + len(lines_b) * int(fb.size * 1.3) if lines_b else 0)
    y = H - 90 - hb if pos == "abajo" else 130
    if s.get("num"):
        d.text((62, y - 14), s["num"], font=fn, fill=SAND)
        y += int(fn.size * 1.0)
    y = block(d, 64, y, s["titulo"], ft, WHITE, 940, 1.08, shadow=ds)
    if lines_b:
        block(d, 64, y + 18, s["texto_largo"], fb, SAND, 930, 1.3, shadow=ds)
    return im, sh, tx


def lam_cierre(s, n, total):
    bg = Image.new("RGBA", (W, H), SAND + (255,))
    d = ImageDraw.Draw(bg)
    # foto redonda arriba
    if s.get("foto"):
        ph = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1), 560, 560)
        m = Image.new("L", (560, 560), 0)
        ImageDraw.Draw(m).ellipse([0, 0, 559, 559], fill=255)
        bg.paste(ph, ((W - 560) // 2, 120), m)
        d.ellipse([(W - 560) // 2 - 6, 114, (W + 560) // 2 + 6, 686], outline=TURQ, width=5)
        y = 740
    else:
        y = 260
    counter(d, n, total, dark=True)
    y = block(d, 0, y, s["titulo"], font("Montserrat.ttf", s.get("size", 62), 800), NAVY, 920, 1.1, align="center")
    if s.get("texto_largo"):
        y = block(d, 0, y + 16, s["texto_largo"], font("Montserrat.ttf", 36, 500), NAVY, 880, 1.3,
                  align="center")
    # acciones
    if s.get("acciones"):
        fa = font("Montserrat.ttf", 30, 700)
        acts = s["acciones"]
        widths = [d.textlength(a, font=fa) + 56 for a in acts]
        gap = 22
        x = (W - sum(widths) - gap * (len(acts) - 1)) / 2
        yy = y + 44
        for a, w in zip(acts, widths):
            d.rounded_rectangle([x, yy, x + w, yy + 64], radius=32, fill=NAVY)
            d.text((x + 28, yy + 15), a, font=fa, fill=SAND)
            x += w + gap
    logo(bg, (W - 190) / 2, H - 150, 190, color=True)
    return bg, None, None


def lam_collage(s, n, total):
    """Portada clara (arena) con título arriba y 4 fotos en cuadrícula."""
    bg = Image.new("RGBA", (W, H), SAND + (255,))
    d = ImageDraw.Draw(bg)
    logo(bg, 60, 50, 150, color=True)
    y = 200
    if s.get("antetitulo"):
        y = block(d, 64, y, s["antetitulo"].upper(), font("Montserrat.ttf", 28, 700), TURQ, 900) + 10
    y = block(d, 64, y, s["titulo"], font("Montserrat.ttf", s.get("size", 74), 800), NAVY, 950, 1.08)
    if s.get("sub"):
        y = block(d, 64, y + 8, s["sub"], font("MontserratItalic.ttf", 36, 500), NAVY, 900)
    top = y + 34
    gap, m = 18, 64
    cw = (W - 2 * m - gap) // 2
    ch = (H - 150 - top - gap) // 2
    for i, f in enumerate(s["fotos"][:4]):
        ph = crop(foto(f["foto"]), f.get("fx", .5), f.get("fy", .5), f.get("zoom", 1), cw, ch)
        mk = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mk).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=28, fill=255)
        bg.paste(ph, (m + (i % 2) * (cw + gap), top + (i // 2) * (ch + gap)), mk)
    f = font("Montserrat.ttf", 30, 700)
    t = "Desliza  →"
    tw = d.textlength(t, font=f)
    d.rounded_rectangle([W - 64 - tw - 52, H - 112, W - 64, H - 48], radius=32, fill=NAVY)
    d.text((W - 64 - tw - 26, H - 96), t, font=f, fill=SAND)
    return bg, None, None


def render(s, n, total):
    fn = {"collage": lam_collage, "portada": lam_portada, "foto": lam_foto, "cierre": lam_cierre}[s["tipo"]]
    im, sh, tx = fn(s, n, total)
    if sh is not None:
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    if tx is not None:
        im = Image.alpha_composite(im, tx)
    return im.convert("RGB")


if __name__ == "__main__":
    cfg = json.load(open(os.path.join(HERE, "carruseles.json")))
    for c in cfg:
        out = os.path.join(HERE, c["carpeta"])
        os.makedirs(out, exist_ok=True)
        total = len(c["laminas"])
        for i, s in enumerate(c["laminas"], 1):
            p = os.path.join(out, f"{c['prefijo']}_{i:02d}.jpg")
            render(s, i, total).save(p, quality=93, subsampling=0)
        print("listo:", c["carpeta"], total, "láminas")
