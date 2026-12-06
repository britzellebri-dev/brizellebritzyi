"""Extrae poses de la hoja de personaje y las deja en lienzo 887x1774 (pies abajo)."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

src = Image.open(sys.argv[1]).convert("RGBA")
a = np.asarray(src)
lab, _ = ndimage.label(ndimage.binary_dilation(a[..., 3] > 40, iterations=3))
POSES = {"walk2": (420, 900), "wave_cam": (990, 300)}  # un punto dentro de cada figura
for name, (x, y) in POSES.items():
    m = lab == lab[y, x]
    out = a.copy()
    out[..., 3] = np.where(m, out[..., 3], 0)
    fig = Image.fromarray(out)
    fig = fig.crop(fig.getbbox())
    s = 1774 / fig.height
    fig = fig.resize((round(fig.width * s), 1774), Image.LANCZOS)
    cw = max(887, fig.width)
    cv = Image.new("RGBA", (cw, 1774), (0, 0, 0, 0))
    cv.alpha_composite(fig, ((cw - fig.width) // 2, 0))
    cv.save(f"assets/pose_{name}.png")
    print(name, cv.size)
