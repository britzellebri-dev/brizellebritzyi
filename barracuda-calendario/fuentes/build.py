#!/usr/bin/env python3
"""Arma los 3 carruseles de Barracuda Gastrobar (1080x1350, 4:5) a partir de carruseles.json.

Uso:  FOTOS=/carpeta/con/las/fotos/originales python3 build.py
Cada foto se busca por su nombre (p. ej. HM1A1058) dentro de FOTOS.
Colores y letras: guía «Estilo de marca Barracuda» (negro profundo, rojo Barracuda,
arena cálida, gris piedra, cobre suave; solo Montserrat, sin cursiva).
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
NEGRO = (13, 13, 13)
ROJO = (199, 61, 48)
ARENA = (230, 215, 198)
PIEDRA = (167, 158, 149)
COBRE = (184, 115, 74)
BLANCO = (255, 255, 255)


def A(*p):
    return os.path.join(HERE, "assets", *p)


def font(name, size, wght=None):
    f = ImageFont.truetype(A(name), size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


TIT = lambda s: font("Montserrat.ttf", s, 700)
TXT = lambda s: font("Montserrat.ttf", s, 500)
ACC = lambda s: font("Montserrat.ttf", int(s * .86), 500)


def foto(key):
    fs = [f for f in glob.glob(os.path.join(FOTOS, "*")) if key in os.path.basename(f)]
    if not fs:
        sys.exit(f"No encuentro la foto {key} en {FOTOS}")
    return ImageOps.exif_transpose(Image.open(fs[0])).convert("RGB")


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


def block(d, x, y, text, f, fill, maxw, lh=1.18, align="left", shadow=None, star=False):
    """Escribe un bloque de texto (con asterisco rojo final opcional, motivo de la marca)."""
    lines = wrap(d, text, f, maxw)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        xx = x if align == "left" else (W - tw) / 2
        if shadow is not None:
            shadow.text((xx, y + 3), ln, font=f, fill=(0, 0, 0, 200))
        d.text((xx, y), ln, font=f, fill=fill)
        if star and i == len(lines) - 1:
            d.text((xx + tw + 4, y - f.size * 0.08), "*", font=f, fill=ROJO)
        y += int(f.size * lh)
    return y


def grad(img, top, bottom, color, alpha_max, reverse=False):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for yy in range(top, bottom):
        t = (yy - top) / max(1, bottom - top)
        a = t if not reverse else 1 - t
        gd.line([(0, yy), (W, yy)], fill=color + (int(alpha_max * a ** 1.4),))
    return Image.alpha_composite(img, g)


def logo(img, x, y, w, claro=False):
    lg = Image.open(A("logo_color.png" if claro else "logo_dark.png")).convert("RGBA")
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    img.alpha_composite(lg, (int(x), int(y)))


def counter(d, n, total, claro=False):
    f = TXT(26)
    t = f"{n}/{total}"
    tw = d.textlength(t, font=f)
    x0, y0 = W - 60 - tw - 28, 52
    d.rounded_rectangle([x0, y0, W - 60, y0 + 46], radius=23,
                        fill=(NEGRO + (180,)) if not claro else (NEGRO + (255,)))
    d.text((x0 + 14, y0 + 8), t, font=f, fill=ARENA)


def desliza(d, y, oscuro=True):
    f = TIT(30)
    t = "Desliza  →"
    tw = d.textlength(t, font=f)
    d.rounded_rectangle([W - 64 - tw - 52, y, W - 64, y + 64], radius=32,
                        fill=(ARENA + (240,)) if oscuro else (NEGRO + (255,)))
    d.text((W - 64 - tw - 26, y + 15), t, font=f, fill=NEGRO if oscuro else ARENA)


def capas(im):
    return (Image.new("RGBA", im.size, (0, 0, 0, 0)), Image.new("RGBA", im.size, (0, 0, 0, 0)))


# ---------- tipos de lámina ----------
def lam_portada(s, n, total):
    im = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1)).convert("RGBA")
    im = grad(im, 0, s.get("grad", 660), NEGRO, 235, reverse=True)
    im = grad(im, 1060, H, NEGRO, 170)
    sh, tx = capas(im)
    d, ds = ImageDraw.Draw(tx), ImageDraw.Draw(sh)
    logo(tx, 56, 48, 210)
    y = 250
    if s.get("antetitulo"):
        y = block(d, 64, y, s["antetitulo"].upper(), TIT(28), ARENA, 900, shadow=ds) + 12
    y = block(d, 64, y, s["titulo"], TIT(s.get("size", 80)), BLANCO, 950, 1.08, shadow=ds, star=True)
    if s.get("sub"):
        block(d, 64, y + 14, s["sub"], ACC(44), ARENA, 900, shadow=ds)
    desliza(d, H - 128)
    return im, sh, tx


def lam_foto(s, n, total):
    im = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1)).convert("RGBA")
    pos = s.get("texto", "abajo")
    if pos == "abajo":
        im = grad(im, s.get("grad", 740), H, NEGRO, 245)
    else:
        im = grad(im, 0, s.get("grad", 580), NEGRO, 240, reverse=True)
    sh, tx = capas(im)
    d, ds = ImageDraw.Draw(tx), ImageDraw.Draw(sh)
    counter(d, n, total)
    ft = TIT(s.get("size", 62))
    fb = TXT(34)
    fn = ACC(96)
    lines_t = wrap(d, s["titulo"], ft, 940)
    lines_b = wrap(d, s.get("texto_largo", ""), fb, 930) if s.get("texto_largo") else []
    hb = (int(fn.size * 1.05) if s.get("num") else 0) + len(lines_t) * int(ft.size * 1.08) + \
         (18 + len(lines_b) * int(fb.size * 1.3) if lines_b else 0)
    y = H - 88 - hb if pos == "abajo" else 140
    if s.get("num"):
        d.text((60, y - 22), s["num"], font=fn, fill=ROJO)
        y += int(fn.size * 1.05)
    y = block(d, 64, y, s["titulo"], ft, BLANCO, 940, 1.08, shadow=ds)
    if lines_b:
        block(d, 64, y + 18, s["texto_largo"], fb, ARENA, 930, 1.3, shadow=ds)
    return im, sh, tx


def lam_carta(s, n, total):
    """Lámina negra con la lista real de la carta (nombre + ingredientes principales)."""
    bg = Image.new("RGBA", (W, H), NEGRO + (255,))
    d = ImageDraw.Draw(bg)
    if s.get("foto"):
        ph = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1), W, 330)
        bg.paste(ph, (0, 0))
        bg = grad(bg, 120, 330, NEGRO, 255)
        d = ImageDraw.Draw(bg)
    counter(d, n, total)
    y = 250
    y = block(d, 64, y, s["titulo"], TIT(s.get("size", 58)), BLANCO, 950, 1.08, star=True) + 4
    if s.get("sub"):
        y = block(d, 64, y, s["sub"], ACC(36), ARENA, 950) + 6
    d.line([(64, y + 8), (220, y + 8)], fill=ROJO, width=3)
    y += 34
    fnm, fin = TIT(35), TXT(29)
    items = s["items"]
    half = (len(items) + 1) // 2
    colw = (W - 128 - 40) // 2
    y0 = y
    for i, (nm, ing) in enumerate(items):
        col = 0 if i < half else 1
        if i == half:
            y = y0
        x = 64 + col * (colw + 40)
        d.text((x, y), nm.upper(), font=fnm, fill=ARENA)
        y = block(d, x, y + 46, ing, fin, PIEDRA, colw, 1.3) + 26
    if s.get("pie"):
        block(d, 64, H - 92, s["pie"], ACC(30), COBRE, 950)
    return bg, None, None


def lam_cierre(s, n, total):
    bg = Image.new("RGBA", (W, H), ARENA + (255,))
    d = ImageDraw.Draw(bg)
    if s.get("foto"):
        ph = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1), 540, 540)
        m = Image.new("L", (540, 540), 0)
        ImageDraw.Draw(m).ellipse([0, 0, 539, 539], fill=255)
        bg.paste(ph, ((W - 540) // 2, 120), m)
        d.ellipse([(W - 540) // 2 - 7, 113, (W + 540) // 2 + 7, 667], outline=ROJO, width=4)
        y = 720
    else:
        y = 260
    counter(d, n, total, claro=True)
    y = block(d, 0, y, s["titulo"], TIT(s.get("size", 60)), NEGRO, 920, 1.1, align="center")
    if s.get("texto_largo"):
        y = block(d, 0, y + 10, s["texto_largo"], ACC(38), NEGRO, 880, 1.3, align="center")
    if s.get("acciones"):
        fa = TIT(30)
        acts = s["acciones"]
        widths = [d.textlength(a, font=fa) + 56 for a in acts]
        gap = 22
        x = (W - sum(widths) - gap * (len(acts) - 1)) / 2
        yy = y + 36
        for a, w in zip(acts, widths):
            d.rounded_rectangle([x, yy, x + w, yy + 64], radius=32, fill=NEGRO)
            d.text((x + 28, yy + 15), a, font=fa, fill=ARENA)
            x += w + gap
    logo(bg, (W - 230) / 2, H - 172, 230, claro=True)
    return bg, None, None


def lam_collage(s, n, total):
    """Portada arena con título arriba y 4 fotos en cuadrícula."""
    bg = Image.new("RGBA", (W, H), ARENA + (255,))
    d = ImageDraw.Draw(bg)
    logo(bg, 56, 44, 190, claro=True)
    y = 200
    if s.get("antetitulo"):
        y = block(d, 64, y, s["antetitulo"].upper(), TIT(27), ROJO, 900) + 8
    y = block(d, 64, y, s["titulo"], TIT(s.get("size", 70)), NEGRO, 950, 1.08, star=True)
    if s.get("sub"):
        y = block(d, 64, y + 6, s["sub"], ACC(40), COBRE, 900)
    top = y + 30
    gap, m = 18, 64
    cw = (W - 2 * m - gap) // 2
    ch = (H - 150 - top - gap) // 2
    for i, f in enumerate(s["fotos"][:4]):
        ph = crop(foto(f["foto"]), f.get("fx", .5), f.get("fy", .5), f.get("zoom", 1), cw, ch)
        mk = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(mk).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=24, fill=255)
        bg.paste(ph, (m + (i % 2) * (cw + gap), top + (i // 2) * (ch + gap)), mk)
    desliza(d, H - 112, oscuro=False)
    return bg, None, None


def pieza_saludo(s, n, total):
    """Foto a sangre + título grande + frase + logo. texto: arriba | abajo."""
    im = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1)).convert("RGBA")
    arriba = s.get("texto", "abajo") == "arriba"
    if arriba:
        im = grad(im, 0, s.get("grad", 700), NEGRO, 235, reverse=True)
        im = grad(im, 1080, H, NEGRO, 190)
    else:
        im = grad(im, s.get("grad", 640), H, NEGRO, 245)
        im = grad(im, 0, 260, NEGRO, 150, reverse=True)
    sh, tx = capas(im)
    d, ds = ImageDraw.Draw(tx), ImageDraw.Draw(sh)
    ft, fb = TIT(s.get("size", 108)), TXT(38)
    lt, lb = wrap(d, s["titulo"], ft, 950), wrap(d, s.get("sub", ""), fb, 900)
    alto = len(lt) * int(ft.size * 1.02) + 24 + len(lb) * int(fb.size * 1.3)
    y = 210 if arriba else H - 96 - alto
    y = block(d, 64, y, s["titulo"], ft, BLANCO, 950, 1.02, shadow=ds, star=True)
    if s.get("sub"):
        block(d, 64, y + 24, s["sub"], fb, ARENA, 900, 1.3, shadow=ds)
    logo(tx, 60, 56, 220) if not arriba else logo(tx, 60, 56, 220)
    return im, sh, tx


def pieza_bingo(s, n, total):
    bg = Image.new("RGBA", (W, H), ARENA + (255,))
    d = ImageDraw.Draw(bg)
    logo(bg, 60, 52, 200, claro=True)
    y = block(d, 60, 186, s["titulo"], TIT(66), NEGRO, 960, 1.06, star=True)
    y = block(d, 60, y + 8, s["sub"], TXT(33), NEGRO, 940, 1.3)
    top, gap, lado = y + 26, 14, (W - 120 - 28) // 3
    alto = (H - 60 - top - 2 * gap) // 3
    for i, t in enumerate(s["casillas"]):
        x, yy = 60 + (i % 3) * (lado + gap), top + (i // 3) * (alto + gap)
        centro = i == 4
        d.rounded_rectangle([x, yy, x + lado, yy + alto], radius=22, fill=(ROJO if centro else BLANCO) + (255,))
        f = TIT(31)
        ls = wrap(d, t, f, lado - 44)
        ty = yy + (alto - len(ls) * 39) / 2 - 2
        for ln in ls:
            d.text((x + (lado - d.textlength(ln, font=f)) / 2, ty), ln, font=f, fill=BLANCO if centro else NEGRO)
            ty += 39
    return bg, None, None


def pieza_lista(s, n, total):
    """Foto arriba y lista «etiqueta a…» debajo."""
    bg = Image.new("RGBA", (W, H), NEGRO + (255,))
    ph = crop(foto(s["foto"]), s.get("fx", .5), s.get("fy", .5), s.get("zoom", 1), W, 520).convert("RGBA")
    bg.paste(ph, (0, 0))
    bg = grad(bg, 260, 520, NEGRO, 255)
    bg = grad(bg, 0, 200, NEGRO, 150, reverse=True)
    d = ImageDraw.Draw(bg)
    logo(bg, 60, 52, 200)
    y = block(d, 60, 430, s["titulo"], TIT(60), BLANCO, 990, 1.06, star=True) + 24
    paso = (H - 60 - y) // len(s["items"])
    for t in s["items"]:
        d.line([(60, y), (W - 60, y)], fill=PIEDRA + (110,), width=2)
        f = TXT(37)
        ls = wrap(d, t, f, 940)
        block(d, 60, y + (paso - len(ls) * 47) / 2, t, f, ARENA, 940, 1.27)
        y += paso
    return bg, None, None


def corona(d, cx, cy, w, col):
    h = w * .62
    x0, x1, yb = cx - w / 2, cx + w / 2, cy + h / 2
    yt = cy - h / 2
    d.polygon([(x0, yt + h * .22), (cx - w * .25, yt + h * .58), (cx, yt), (cx + w * .25, yt + h * .58),
               (x1, yt + h * .22), (x1 - w * .07, yb - h * .2), (x0 + w * .07, yb - h * .2)], fill=col)
    d.rounded_rectangle([x0 + w * .07, yb - h * .14, x1 - w * .07, yb], radius=6, fill=col)
    r = w * .055
    for x, yy in ((x0, yt + h * .2), (cx, yt), (x1, yt + h * .2)):
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=col)


def pieza_sebuscan(s, n, total):
    bg = Image.new("RGBA", (W, H), ARENA + (255,))
    d = ImageDraw.Draw(bg)
    d.rectangle([36, 36, W - 36, H - 36], outline=NEGRO, width=6)
    f = TIT(150)
    d.text(((W - d.textlength("SE BUSCAN", font=f)) / 2, 84), "SE BUSCAN", font=f, fill=NEGRO)
    block(d, 0, 268, "Vistos por última vez camino a tu casa", TXT(38), NEGRO, 940, align="center")
    cw = 296
    for i, (nm, pista) in enumerate(s["reyes"]):
        x = 78 + i * (cw + 18)
        d.rounded_rectangle([x, 360, x + cw, 860], radius=20, fill=NEGRO)
        corona(d, x + cw / 2, 490, 180, (COBRE, ROJO, ARENA)[i])
        fn = TIT(38)
        d.text((x + (cw - d.textlength(nm, font=fn)) / 2, 588), nm, font=fn, fill=BLANCO)
        fp, yy = TXT(29), 652
        for ln in wrap(d, pista, fp, cw - 36):
            d.text((x + (cw - d.textlength(ln, font=fp)) / 2, yy), ln, font=fp, fill=ARENA)
            yy += 38
    y = block(d, 0, 905, "Recompensa", TIT(66), ROJO, 940, align="center")
    block(d, 0, y + 4, s["recompensa"], TXT(38), NEGRO, 860, 1.3, align="center")
    logo(bg, (W - 230) / 2, H - 186, 230, claro=True)
    return bg, None, None


def render(s, n, total):
    fn = {"collage": lam_collage, "portada": lam_portada, "foto": lam_foto,
          "carta": lam_carta, "cierre": lam_cierre,
          "saludo": pieza_saludo, "bingo": pieza_bingo, "lista": pieza_lista, "sebuscan": pieza_sebuscan}[s["tipo"]]
    im, sh, tx = fn(s, n, total)
    if sh is not None:
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    if tx is not None:
        im = Image.alpha_composite(im, tx)
    return im.convert("RGB")


if __name__ == "__main__":
    cfg = json.load(open(os.path.join(HERE, "carruseles.json")))
    solo = os.environ.get("SOLO")
    for c in cfg:
        if solo and solo != c["carpeta"]:
            continue
        out = os.path.join(HERE, c["carpeta"])
        os.makedirs(out, exist_ok=True)
        total = len(c["laminas"])
        for i, s in enumerate(c["laminas"], 1):
            p = os.path.join(out, s.get("archivo") or f"{c['prefijo']}_{i:02d}.jpg")
            render(s, i, total).save(p, quality=93, subsampling=0)
        print("listo:", c["carpeta"], total, "láminas")
