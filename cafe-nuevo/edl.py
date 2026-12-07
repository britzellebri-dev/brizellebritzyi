"""Edit decision list for "Café nuevo" (20 s, 9:16, 30 fps). Cuts land on the 120 bpm grid (every 0.5 s).

Each shot: (id, source, src_in, src_out, dur_out, zoom_from, zoom_to, x_center, temp_k, ambient_gain)
 - source: clip name in RAW (IMG_xxxx.MOV) or a photo (IMG_xxxx.jpg, converted from HEIC)
 - speed is (src_out - src_in) / dur_out; clips are 60 fps so slow motion stays smooth
 - x_center: horizontal framing (0..1) when the source is wider than 9:16 (photos)
 - temp_k: colour temperature for the warm grade (lower = warmer); the cloudy clips get more warmth
"""

FPS = 30
DUR = 20.0

SHOTS = [
    # 0-3 s  HOOK: the cup in her hand, slow motion, slow push-in
    ("s01_taza",        "IMG_7581.MOV", 0.00, 1.78, 3.0, 1.00, 1.12, .5, 5600, .25),
    # 3-7 s  ARRIVAL: the drive (sped up), the stand, the drive-thru sign, the window
    ("s02_camino",      "IMG_7375.MOV", 0.30, 3.30, 1.0, 1.06, 1.10, .5, 6000, .15),
    ("s03_llegada",     "IMG_7375.MOV", 6.55, 7.85, 1.0, 1.04, 1.12, .5, 6000, .15),
    ("s04_servicarro",  "IMG_7378.MOV", 0.00, 1.60, 1.0, 1.00, 1.08, .5, 5800, .25),
    ("s05_ventanilla",  "IMG_7575.MOV", 0.00, 0.60, 1.0, 1.02, 1.08, .5, 5400, .30),
    # 7-13 s  THE COFFEE: espresso machines + drink at the window, the latte menu, new iced lattes, seasonal drinks
    ("s06_barra",       "IMG_7576.MOV", 0.00, 2.40, 2.0, 1.00, 1.10, .5, 5300, .45),
    ("s07_menu_latte",  "IMG_7573.MOV", 11.0, 13.5, 1.5, 1.04, 1.10, .5, 5300, .30),
    ("s08_nuevo_foto",  "IMG_7578.jpg", 0.00, 1.00, 1.0, 1.00, 1.07, .42, 5400, 0),
    ("s09_temporada",   "IMG_7574.MOV", 0.00, 1.75, 1.5, 1.00, 1.07, .5, 5400, .30),
    # 13-17 s  THE EXPERIENCE: fresh-baked sign, "Pa' picar" at the window, the handwritten "New" list
    ("s10_horneados",   "IMG_7572.MOV", 0.00, 1.10, 1.5, 1.02, 1.08, .5, 5300, .30),
    ("s11_pa_picar",    "IMG_7576.MOV", 5.60, 7.60, 1.5, 1.00, 1.08, .5, 5300, .30),
    ("s12_new_foto",    "IMG_7577.jpg", 0.00, 1.00, 1.0, 1.00, 1.06, .62, 5400, 0),
    # 17-20 s  CLOSE: leaving past the SALIDA sign under the evening sky
    ("s13_salida",      "IMG_7580.MOV", 1.30, 3.70, 3.0, 1.00, 1.07, .5, 5500, .25),
]

# On-screen text: (start, end, small italic line, bold line, emoji or None, y of the block top)
TEXTS = [
    (0.15, 2.85, "creo que acabo de encontrar", "mi nuevo spot\nfavorito de café", "2615", 330),
    (3.20, 6.85, "está en Aguada y tiene", "servicarro", "1f697", 330),
    (7.15, 10.4, "lattes, frappés", "y batidas", "2615", 330),
    (10.55, 12.85, "y algo nuevo", "de temporada", "2728", 330),
    (13.15, 16.85, "recién horneados", "pa' picar", "1f924", 330),
    (17.35, 19.95, None, "Definitivamente,\nvuelvo.", "1f90e", 300),
]
LOCATION = (17.75, 19.95, "Pa'Llevar Coffee Shop · Aguada")  # name from the signs, town from Bri

# Light flashes (white dip) on the section changes, and the whooshes that go with them
FLASHES = [3.0, 7.0, 13.0, 17.0]
SHUTTERS = [10.5, 16.0]  # the two stills are photos: a soft shutter click
