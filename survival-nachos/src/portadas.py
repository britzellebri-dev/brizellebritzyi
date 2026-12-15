"""Portadas 1080x1920 (JPG) a partir de la versión limpia de cada reel.

El texto queda dentro de la zona segura del recorte 4:5 del feed de Instagram
(centro de la imagen), para que se lea también en la cuadrícula del perfil.
"""
import os

from PIL import Image

import video as V
from video import ARENA, AZUL, BLANCO, TURQUESA

OUT = os.path.join(V.HERE, "..", "entregas")
TMP = os.path.join(V.WORK, "build")

COVERS = {
    # reel: (segundo del fotograma, capas de texto)
    "01": (7.4, [dict(grad=(300, 1400, 150)),
                 dict(text="QUESO\nSOBRE QUESO", y=860, size=128, font="Poppins-Bold.ttf", color=BLANCO, ls=1.0, shadow_a=200),
                 dict(text="Nachos · Survival Bistro Bar", y=1110, size=44, color=AZUL, box=ARENA + (240,), maxw=900)]),
    "02": (3.3, [dict(grad=(300, 1400, 170)),
                 dict(text="LOS NACHOS\nQUE NO SE\nCOMPARTEN", y=860, size=118, font="Poppins-Bold.ttf", color=BLANCO, ls=1.0, shadow_a=200),
                 dict(text="(ni con tu familia)", y=1175, size=46, color=BLANCO, box=TURQUESA + (240,), maxw=900)]),
    "03": (0.6, [dict(grad=(300, 1400, 170)),
                 dict(text="NACHOS", y=850, size=170, font="Cinzel.ttf", var="Bold", color=ARENA, tracking=12, shadow_a=210),
                 dict(text="Survival Bistro Bar", y=990, size=62, font="PlayfairDisplay-Italic.ttf", color=BLANCO, shadow_a=210)]),
    "04": (2.0, [dict(grad=(300, 1400, 170)),
                 dict(text="¿CÓMO LLEGARON\nA TU MESA?", y=860, size=104, font="Poppins-Bold.ttf", color=BLANCO, ls=1.0, shadow_a=200),
                 dict(text="◀◀  REBOBINA", y=1135, size=48, font="DejaVuSans-Bold.ttf", color=BLANCO, box=(0, 0, 0, 160), tracking=2)]),
}


def main():
    for r, (t, items) in COVERS.items():
        src = os.path.join(OUT, f"SURVIVAL_NACHOS_REEL_{r}_LIMPIO.mp4")
        frame = os.path.join(TMP, f"cover_{r}.png")
        V.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-update", "1", frame])
        txt = V.text_png(os.path.join(TMP, f"cover_txt_{r}.png"), items)
        img = Image.alpha_composite(Image.open(frame).convert("RGBA"), Image.open(txt))
        out = os.path.join(OUT, f"SURVIVAL_NACHOS_REEL_{r}_PORTADA.jpg")
        img.convert("RGB").save(out, quality=92)
        print("ok", out)


if __name__ == "__main__":
    main()
