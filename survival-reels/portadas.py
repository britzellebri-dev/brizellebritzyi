"""Portadas 1080x1920 para los cinco reels. El texto queda en la franja central
(zona que se ve también en la cuadrícula 3:4 del perfil)."""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
from reel import *  # noqa

OUT = os.path.join(os.path.dirname(__file__), "entregas")
G = "eq=contrast=1.05:saturation=1.06,unsharp=5:5:0.35"
logo_w = np.asarray(Image.open(os.path.join(os.path.dirname(__file__), "assets", "logo_white.png")))


def photo(name, z=1.0, c=(0.5, 0.5)):
    return next(iter(PhotoShot(name, 1, zoom=(z, z), center=c).frames(G))).copy()


def save(fr, name):
    Image.fromarray(fr).save(os.path.join(OUT, name + "_portada.jpg"), quality=93)


def small_logo(fr, y=H * 0.9):
    blend(fr, logo_w, W / 2, y, scale=0.2, alpha=0.95)


# 1 — interrogatorio: pantalla dividida
top = photo("HM1A0084", 1.0, (0.5, 0.45))[H // 4: H // 4 + H // 2]
bot = photo("DSC07129", 1.0, (0.5, 0.55))[H // 4: H // 4 + H // 2]
fr = np.concatenate([top, bot])
fr = (fr.astype(np.float32) * vignette(0.6, 2.0)).astype(np.uint8)
fr[H // 2 - 4: H // 2 + 4] = TURQ
blend(fr, text_img("¿HAMBURGUESA", "montserrat-800", 96, BLANCO, box=AZUL + (245,), pad=(34, 14), radius=16), W / 2,
      H * 0.43)
blend(fr, text_img("o MOFONGO?", "montserrat-800", 104, BLANCO, box=TURQ + (250,), pad=(34, 14), radius=16), W / 2,
      H * 0.57)
blend(fr, text_img("EL INTERROGATORIO", "montserrat-700", 34, BLANCO, tracking=10, shadow=8), W / 2, H * 0.355)
small_logo(fr)
save(fr, "01_Interrogatorio_Gastronomico")

# 2 — la mesa de los $100
fr = photo("DSC05937", 1.0, (0.5, 0.45))
fr = apply_gradient(fr, gradient(0.0, 0.0, 0.5))
band = np.zeros((470, W, 4), np.uint8)
band[..., :3] = AZUL
band[..., 3] = 205
blend(fr, band, W / 2, H * 0.36)
blend(fr, text_img("LA MESA DE LOS", "montserrat-700", 48, ARENA, tracking=10), W / 2, H * 0.285)
blend(fr, text_img("$100", "cinzel-700", 230, BLANCO, shadow=8), W / 2, H * 0.365)
blend(fr, text_img("¿Qué pedirías tú?", "montserrat-500-italic", 52, BLANCO), W / 2, H * 0.45)
small_logo(fr)
save(fr, "02_La_Mesa_de_los_100")

# 3 — detrás de cada plato
fr = photo("DSC07159", 1.0, (0.5, 0.55))
fr = (fr.astype(np.float32) * vignette(0.55, 2.0)).astype(np.uint8)
fr = apply_gradient(fr, gradient(0.6, 0.3, 0.55))
fr[:150] = 0
fr[H - 150:] = 0
blend(fr, text_img("Detrás de", "cinzel-600", 96, BLANCO, shadow=10), W / 2, H * 0.25)
blend(fr, text_img("cada plato", "cinzel-700", 118, BLANCO, shadow=10), W / 2, H * 0.315)
blend(fr, text_img("La cocina del chef Damián Hernández", "montserrat-400-italic", 42, ARENA, shadow=8), W / 2,
      H * 0.375)
blend(fr, logo_w, W / 2, H * 0.84, scale=0.2, alpha=0.95)
save(fr, "03_Detras_de_cada_Plato")

# 4 — un día en Survival
fr = photo("IMG_4307", 1.0, (0.5, 0.45))
fr = apply_gradient(fr, gradient(0.5, 0.6, 0.6))
blend(fr, text_img("Así se vive", "montserrat-500-italic", 66, ARENA, shadow=10), W / 2, H * 0.40)
blend(fr, text_img("un día en", "montserrat-500-italic", 66, ARENA, shadow=10), W / 2, H * 0.445)
blend(fr, text_img("SURVIVAL", "cinzel-700", 150, BLANCO, shadow=12), W / 2, H * 0.52)
blend(fr, text_img("DEL DÍA AL ATARDECER", "montserrat-700", 34, BLANCO, tracking=10, shadow=8), W / 2, H * 0.585)
small_logo(fr)
save(fr, "04_Un_Dia_en_Survival")

# 5 — mándaselo
fr = photo("DSC05906", 1.0, (0.5, 0.45))
fr = apply_gradient(fr, gradient(0.0, 0.45, 0.4))
blend(fr, text_img("Mándaselo", "montserrat-800", 120, BLANCO, box=TURQ + (250,), pad=(40, 16), radius=20), W / 2,
      H * 0.44)
blend(fr, text_img("a quien te debe", "montserrat-800", 84, BLANCO, shadow=12), W / 2, H * 0.525)
blend(fr, text_img("una salida", "montserrat-800", 84, AZUL, box=ARENA + (250,), pad=(34, 12), radius=18), W / 2,
      H * 0.59)
small_logo(fr)
save(fr, "05_Mandaselo_a_Quien_Te_Debe_Una_Salida")
print("portadas listas")
