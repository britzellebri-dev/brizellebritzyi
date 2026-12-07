"""Edit decision list for "Café nuevo" v2 (20 s, 9:16, 30 fps): more menu, a post-gym protein section,
an AI voice (Kokoro ef_dora, at Bri's request) and the effect styles from her Drive folder
("Efectos de videos": Polaroid drop, iPhone Notes, highlighter, sticker pop).

Shot kinds
 - clip:     (id, "clip", source, src_in, src_out, dur, zoom_from, zoom_to, temp_k, ambient_gain)
 - photo:    (id, "photo", source, crop_box, dur, zoom_from, zoom_to, temp_k)       Ken Burns on a crop
 - polaroid: (id, "polaroid", source, square_box, dur, caption, temp_k)            Polaroid drop
crop boxes are (x0, y0, x1, y1) in the photo's own pixels (after EXIF rotation).
"""

FPS = 30
DUR = 20.0

SHOTS = [
    # 0-2.5  HOOK
    ("s01_taza",       "clip", "IMG_7581.MOV", 0.00, 1.78, 2.50, 1.00, 1.12, 5600, .25),
    # 2.5-5  ARRIVAL (Aguada, servicarro)
    ("s02_camino",     "clip", "IMG_7375.MOV", 0.30, 2.55, 0.75, 1.06, 1.10, 6000, .15),
    ("s04_servicarro", "clip", "IMG_7378.MOV", 0.00, 1.60, 1.00, 1.00, 1.08, 5800, .25),
    ("s05_ventanilla", "clip", "IMG_7575.MOV", 0.00, 0.60, 0.75, 1.02, 1.08, 5400, .30),
    # 5-7.5  COFFEE: machines + drink, the new iced lattes as a Polaroid
    ("s06_barra",      "clip", "IMG_7576.MOV", 0.00, 1.70, 1.25, 1.00, 1.08, 5300, .45),
    ("s08_nuevo_pola", "polaroid", "IMG_7578.jpg", (900, 2150, 2460, 3710), 1.25, "iced lattes nuevos", 5400),
    # 7.5-14  POST-GYM: the batidas board, the Batida Proteína (iPhone Notes), Power Cookies (Polaroid + sticker)
    ("s16_batidas",    "clip", "IMG_7573.MOV", 0.00, 2.20, 1.50, 1.04, 1.12, 5300, .30),
    ("s14_proteina",   "photo", "IMG_7579.jpg", (1530, 1204, 3130, 4048), 3.50, 1.00, 1.07, 5400),
    ("s15_cookies",    "polaroid", "IMG_7577.jpg", (1730, 390, 3250, 1910), 1.50, "power cookies", 5400),
    # 14-17  PA' PICAR
    ("s10_horneados",  "clip", "IMG_7572.MOV", 0.00, 1.00, 1.00, 1.02, 1.08, 5300, .30),
    ("s11_pa_picar",   "clip", "IMG_7576.MOV", 5.60, 7.40, 1.25, 1.00, 1.08, 5300, .30),
    ("s09_temporada",  "clip", "IMG_7574.MOV", 0.00, 1.00, 0.75, 1.00, 1.06, 5400, .30),
    # 17-20  CLOSE
    ("s13_salida",     "clip", "IMG_7580.MOV", 1.30, 3.70, 3.00, 1.00, 1.07, 5500, .25),
]

# Voice-over (AI voice, vo/<id>.wav) start times
VO = {"v1": 0.10, "v2": 2.60, "v3": 5.10, "v4": 7.55, "v5": 10.65, "v7": 14.05, "v8": 17.35}

# Caption cards: (start, end, small italic line, bold line, emoji, y)
TEXTS = [
    (2.65, 4.95, "mi nuevo spot favorito", "con servicarro", "1f697", 330),
    (5.05, 7.35, "lattes, iced lattes", "y frappés", "2615", 250),
    (14.10, 16.90, "recién horneados", "pa' picar", "1f924", 330),
    (17.35, 19.95, None, "Definitivamente,\nvuelvo.", "1f90e", 300),
]
# HOOK (0-2.5 s): punch-in on the cup, flash, two-beat kinetic text synced to the voice
HOOK = ((0.08, "si vas al gym en Aguada..."), (1.55, "guarda\neste café", "2615"), 2.45)
HOOK_ZOOM = "(1.04+0.34*exp(-t/0.13)+0.08*t/2.5)"   # starts at 1.38, snaps in, then a slow push

LOCATION = (17.75, 19.95, "Pa'Llevar Coffee Shop · Aguada")

# Highlighter title for the protein section, with a 💪 sticker pop
GYM_TITLE = (7.55, 8.95, "¿después del gym?", "batida de proteína", "proteína")
GYM_STICKER = 7.75

# iPhone Notes card typed over the protein photo (every line is read off the FROZEN COFFEE & BATIDAS menu)
NOTES = (9.0, 12.45, "Post-gym 💪", [
    "Batida Proteína · 16 oz · $6",
    "vainilla · chocolate · choco coco",
    "cappuccino · coco · peanut butter",
    "cookies & cream",
    "+ avena · guineo · almond butter",
    "leches: oat · almond · coco",
])
NOTES_TYPING = (9.15, 12.1)

# Sticker on the Power Cookies Polaroid (words printed on the poster)
COOKIE_STICKER = (12.85, 13.95, "100% veganas · gluten free")

FLASHES = [0.0, 2.5, 7.5, 14.0, 17.0]
