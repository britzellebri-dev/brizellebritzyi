"""Builds index.html (scene hosts, voice, sound effects, music) and compositions/captions.html
from assets/vo/words.json. Scenes in compositions/*.html are hand-written; this file only writes those two.
Run:  python3 tools/build.py"""
import json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = json.load(open(os.path.join(HERE, 'assets/vo/words.json')))
DUR = 60.0

SCENES = [  # id, start, duration
    ('hook', 0.0, 8.21), ('goose', 8.21, 4.07), ('meta', 12.28, 4.34), ('linkedin', 16.62, 5.25), ('tiktok', 21.87, 3.87),
    ('stabilo', 25.74, 6.05), ('cheetos', 31.79, 4.74), ('haagen', 36.53, 4.22), ('babybel', 40.75, 4.02),
    ('starbucks', 44.77, 3.8), ('northface', 48.57, 3.43), ('cierre', 52.0, 8.0),
]
# sound effects: (file, start, volume) — each peak lands a frame after what it belongs to (whoosh/pop peak ~0.15 s in)
CUTS = [8.21, 12.28, 16.62, 21.87, 25.74, 31.79, 36.53, 40.75, 44.77, 48.57, 52.0]
FX = [('pop', 0.62, .5), ('pop', 2.3, .7), ('whoosh', 3.34, .55), ('whoosh', 5.77, .5), ('pop', 6.24, .7), ('impact-bass-1', 7.24, .4)]
FX += [('whoosh' if k % 2 else 'whoosh-short', round(c - .14, 2), .6) for k, c in enumerate(CUTS)]
FX += [
    ('pop', 9.22, .45), ('pop', 9.52, .45), ('pop', 10.97, .6),                       # Goose: hearts, tiles, RED SOCIAL
    ('pop', 13.27, .6), ('pop', 14.55, .45),                                           # Meta: 37 lands, gift
    ('pop', 17.99, .5), ('pop', 18.94, .45), ('pop', 19.89, .45), ('pop', 20.47, .45),   # LinkedIn: tab + coins + cards
    ('pop', 22.77, .45), ('pop', 23.17, .45), ('pop', 23.47, .45), ('pop', 23.77, .45), ('impact-bass-1', 23.92, .4),   # TikTok stats, +210 %
    ('pop', 27.27, .5), ('pop', 28.82, .5), ('pop', 29.17, .45), ('pop', 29.37, .45), ('pop', 30.22, .65),   # Stabilo
    ('impact-bass-1', 32.22, .35), ('pop', 34.27, .6),                                 # Cheetos: mic lands, tag
    ('sparkle', 37.99, .45),                                                          # Häagen-Dazs ornaments
    ('pop', 42.61, .65), ('sparkle', 42.77, .35),                                      # Babybel price
    ('pop', 47.35, .5),                                                               # Starbucks: Black Coffee
    ('pop', 49.75, .4), ('pop', 50.02, .4),                                           # North Face puffs
    ('pop', 53.76, .65),                                                              # FUERA jumps out
    ('riser', 51.59, .3), ('impact-bass-1', 54.97, .7),                               # build into the logo
]
FXDUR = {'whoosh': .57, 'whoosh-short': .57, 'pop': .72, 'impact-bass-1': 2.1, 'sparkle': 1.8, 'riser': 3.5}

hosts = '\n'.join(
    f'      <div id="{i}" data-composition-id="{i}" data-composition-src="compositions/{i}.html" data-start="{s}" data-duration="{d}" '
    f'data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>' for i, s, d in SCENES)
vo = '\n'.join(
    f'      <audio id="vo-{k}" src="assets/vo/{k}.wav" data-start="{W["starts"][k]}" data-duration="{W["dur"][k]}" data-track-index="3" data-volume="1"></audio>'
    for k in W['starts'])
# effects never overlap on one lane: give each a lane after the last one that is still sounding
lanes, fx = [], []
for n, (f, s, v) in enumerate(sorted(FX, key=lambda x: x[1])):
    d = FXDUR[f]
    ln = next((j for j, e in enumerate(lanes) if e <= s), None)
    if ln is None: lanes.append(0); ln = len(lanes) - 1
    lanes[ln] = s + d
    fx.append(f'      <audio id="fx{n:02d}" src="assets/sfx/{f}.mp3" data-start="{s}" data-duration="{d}" data-track-index="{5 + ln}" data-volume="{v}"></audio>')
fx = '\n'.join(fx)

index = f'''<!doctype html>
<html lang="es" data-composition-variables='[
  {{"id":"marcaHook","type":"string","label":"Marca del hook","default":"Domino\\u0027s","maxLength":14}},
  {{"id":"leccion1","type":"string","label":"Lección 1","default":"Tu marca tiene","maxLength":20}},
  {{"id":"leccion2","type":"string","label":"Lección 2","default":"que vivir…","maxLength":20}},
  {{"id":"leccion3","type":"string","label":"Lección (palabra que salta)","default":"FUERA","maxLength":8}},
  {{"id":"leccion4","type":"string","label":"Lección 4","default":"del anuncio.","maxLength":20}},
  {{"id":"cta","type":"string","label":"Botón final","default":"Síguenos","maxLength":14}},
  {{"id":"cta2","type":"string","label":"Texto bajo el botón","default":"Noticias de marketing cada semana","maxLength":40}}
]'>
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0E1222; }}
      #root {{ width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <!-- Noticias de marketing en 1 minuto · vertical 1080×1920, 60 s. Hook (Domino's) + 10 noticias + lección y cierre Tambor Media. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920"></div>
      <div id="progress" data-composition-id="progress" data-composition-src="compositions/progress.html" data-start="0" data-duration="{DUR}" data-track-index="4" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
{vo}
      <audio id="music" src="assets/audio/music.wav" data-start="0" data-duration="{DUR}" data-track-index="9" data-volume="1"></audio>
{fx}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w').write(index)

# ---- captions: lines v2..v8 only (the hook and the lesson carry their own big type) ----
HI = {'Goose:', 'citas', 'red', 'social.', 'Meta,', '37', '%', 'redes.', 'LinkedIn', 'monetización:', 'TikTok,', 'rosa', '210', '%.',
      'Stabilo', 'baloncesto', '1999.', 'Nostalgia', 'Cheetos', 'micrófono', 'gratis', 'Häagen-Dazs', 'adornos', 'navideños',
      'Babybel', 'lujo:', '195', 'euros.', 'Starbucks', 'BEAMS', 'negro.', 'North', 'Face', 'acolchada,'}
SPLIT = {'v2': [2, 4, 2, 3, 2], 'v3': [2, 3, 2, 4], 'v4': [2, 3, 1, 1, 2, 3], 'v5': [2, 3, 4], 'v6': [2, 3, 1, 2, 2],
         'v7': [2, 2, 4, 2, 3], 'v8': [1, 3, 3, 2, 3], 'v9': [3, 4, 2], 'v10': [2, 2, 2, 2, 3], 'v11': [4, 3, 1, 3]}  # words per caption group
groups = []
for line, sizes in SPLIT.items():
    ws = [w for w in W['words'] if w['line'] == line]
    assert sum(sizes) == len(ws), (line, len(ws))
    k = 0
    for n in sizes: groups.append(ws[k:k + n]); k += n
html, js = [], []
for gi, g in enumerate(groups):
    s = round(max(0.0, g[0]['start'] - .05), 3)
    nxt = groups[gi + 1][0]['start'] - .05 if gi + 1 < len(groups) else g[-1]['end'] + .4
    e = round(min(nxt, g[-1]['end'] + .45), 3)
    spans = []
    for wi, w in enumerate(g):
        t = w['text'].replace('%', '%')
        cls = 'w hi' if w['text'] in HI else 'w'
        spans.append(f'<span class="{cls}" id="cp{gi}-{wi}">{t}</span>')
        js.append(f'tl.fromTo("#cp{gi}-{wi}", {{ scale: 1.35, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: .14, ease: "back.out(2.5)" }}, {round(w["start"], 3)});')
    text = ' '.join(spans).replace('</span> <span class="w" id="cp', '</span> <span class="w" id="cp')
    chars = sum(len(w['text']) for w in g) + len(g) - 1
    fs = int(min(84, 780 / (chars * .74)))   # Archivo Black caps run about .74 em per character
    html.append(f'    <div id="cg{gi}" class="clip grp" data-start="{s}" data-duration="{round(e - s, 3)}" style="font-size:{fs}px">{text}</div>')
    js.append(f'tl.to("#cg{gi}", {{ opacity: 0, duration: .08, ease: "power2.in" }}, {round(e - .09, 3)});')

captions = '''<template>
  <style>
    #root { position: absolute; inset: 0; overflow: visible; pointer-events: none; }
    .grp { position: absolute; left: 0; right: 0; top: 1100px; height: 140px; text-align: center; font-family: "Archivo Black", sans-serif;
           font-size: 80px; line-height: 140px; text-transform: uppercase; color: #fff; overflow: visible; }
    .w { display: inline-block; -webkit-text-stroke: 18px #111; paint-order: stroke fill; }
    .w.hi { color: #FFD84D; }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-overflow>
''' + '\n'.join(html) + '''
  </div>
  <script>
    const tl = gsap.timeline({ paused: true });
''' + '\n'.join('    ' + l for l in js) + '''
    window.__timelines["captions"] = tl;
  </script>
</template>
'''
open(os.path.join(HERE, 'compositions/captions.html'), 'w').write(captions)
print(len(groups), 'caption groups;', [' '.join(w['text'] for w in g) for g in groups])
