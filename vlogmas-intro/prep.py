"""Recorta los fondos de las ilustraciones y guarda PNGs con transparencia en assets/."""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC = sys.argv[1]  # carpeta con las imagenes originales
OUT = "assets"

FILES = {
    "doll": "42ee5665-image.png",
    "pattern": "cbf0075d-image.jpg",
    "tree": "de28f4ce-image.jpg",
    "card": "f6cd63f6-image.jpg",
    "ornaments": "7727b531-image.jpg",
    "gifts": "82f0a905-image.jpg",
    "mug": "109263b0-image.jpg",
    "car": "118ded77-image.jpg",
    "bow": "b544c68a-image.jpg",
}


def cutout(img, tol, sat_guard=None, crop=None):
    """Quita el fondo conectado al borde cuyo color esta cerca del color de las esquinas."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w, _ = a.shape
    corners = np.concatenate([a[:8, :8].reshape(-1, 3), a[:8, -8:].reshape(-1, 3),
                              a[-8:, :8].reshape(-1, 3), a[-8:, -8:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(-1))
    near = dist < tol
    if sat_guard is not None:
        near |= sat_guard(a)
    lab, _ = ndimage.label(near)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    border = border[border > 0]
    mask = ~np.isin(lab, border)
    mask = ndimage.binary_opening(mask, iterations=1)
    mask = ndimage.binary_fill_holes(mask) if crop != "keep_holes" else mask
    m = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    out = img.convert("RGBA")
    out.putalpha(m)
    return out.crop(out.getbbox())


def main():
    load = lambda k: Image.open(f"{SRC}/{FILES[k]}")
    load("doll").crop(load("doll").getbbox()).save(f"{OUT}/doll.png")
    load("pattern").convert("RGB").save(f"{OUT}/pattern.png")
    cutout(load("tree"), 28, crop="keep_holes").save(f"{OUT}/tree.png")
    load("card").crop((62, 63, 710, 1019)).convert("RGBA").save(f"{OUT}/card.png")
    cutout(load("ornaments"), 40, crop="keep_holes").save(f"{OUT}/ornaments.png")
    cutout(load("gifts"), 22).save(f"{OUT}/gifts.png")
    cutout(load("mug"), 30).save(f"{OUT}/mug.png")
    # la sombra del carro es rosado-grisaceo: tambien se trata como fondo
    car = load("car").crop((100, 160, 640, 590))
    c = cutout(car, 30)
    al = np.asarray(c)[..., :3].astype(int)
    dark = (al.sum(-1) < 150)  # llantas negras: cortar justo debajo
    bottom = np.where(dark.any(1))[0].max() + 2
    c.crop((0, 0, c.width, bottom)).save(f"{OUT}/car.png")
    cutout(load("bow"), 25).save(f"{OUT}/bow.png")


if __name__ == "__main__":
    main()


def split_ornaments():
    """Separa las 3 esferas (sin hilos: los hilos se dibujan en la animacion)."""
    img = Image.open(f"{SRC}/{FILES['ornaments']}").convert("RGB")
    a = np.asarray(img).astype(np.float32)
    bg = np.median(a[:40, :40].reshape(-1, 3), axis=0)
    solid = np.sqrt(((a - bg) ** 2).sum(-1)) > 40
    solid = ndimage.binary_opening(solid, structure=np.ones((9, 9)))
    lab, n = ndimage.label(solid)
    sizes = ndimage.sum(solid, lab, range(1, n + 1))
    keep = np.argsort(sizes)[::-1][:4] + 1  # 3 esferas + rama
    for i, k in enumerate(keep):
        m = ndimage.binary_dilation(lab == k, iterations=4)
        if i < 3:  # esferas: casco convexo para conservar las franjas crema
            from scipy.spatial import ConvexHull
            from PIL import ImageDraw
            ys, xs = np.nonzero(m)
            pts = np.c_[xs, ys]
            hull = pts[ConvexHull(pts).vertices]
            hm = Image.new("L", img.size, 0)
            ImageDraw.Draw(hm).polygon([tuple(p) for p in hull], fill=255)
            hm = np.asarray(hm) > 0
            top, bot = ys.min(), ys.max()
            hm[: top + int(0.16 * (bot - top))] = False  # la tapa dorada conserva su forma
            m = m | hm
        alpha = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
        o = img.convert("RGBA"); o.putalpha(alpha)
        bb = o.getbbox(); print("orn", i, bb)
        o.crop(bb).save(f"{OUT}/orn{i}.png")


if __name__ == "__main__" and len(sys.argv) > 2:
    split_ornaments()
