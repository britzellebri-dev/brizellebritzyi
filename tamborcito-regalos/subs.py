"""Titles + word-synced subtitles -> titulos.ass (burned in) and subtitulos_es.srt (for upload).   python3 subs.py
Times come from the same timeline as mix.py and the scene (shot starts S, voice starts VO, vo/words.json)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
S = [0, 5.7, 10.0, 14.7, 17.7, 21.0, 25.35, 28.35, 31.9, 35.5, 39.15, 43.0, 46.55, 51.0, 57.5]
VO = {'h1': .5, 'h2': 3.1, 'h3': 5.85, 'c1': 46.75, 'c2': 51.25}
for i in range(10): VO[f'g{i + 1}'] = S[i + 2] + .15
WORDS = json.load(open(os.path.join(HERE, 'vo/words.json')))
GIFTS = [('AUDÍFONOS', 'INALÁMBRICOS', 'Para el que escucha música en todas partes'),
         ('PERFUME', '', 'Porque oler bien nunca pasa de moda'),
         ('RELOJ', '', 'Combina con cualquier ocasión'),
         ('CARTERA', 'DE BUENA CALIDAD', 'La usa prácticamente todos los días'),
         ('TENIS', 'CÓMODOS', 'Porque nunca están de más'),
         ('RECORTADORA', 'DE BARBA', 'Para mantener su estilo'),
         ('BOCINA', 'BLUETOOTH', 'Su música, a cualquier lugar'),
         ('POWER BANK', '', 'Porque siempre se queda sin batería'),
         ('HERRAMIENTA', 'MULTIUSO', 'Para el que siempre tiene algo que arreglar'),
         ('TERMO', 'O VASO TÉRMICO', 'Su café o bebida favorita, todo el día')]
INK, GOLD, CREAM = '&H000F0F0F', '&H006AA9C8', '&H00F2F5F7'
GW = '{\\c' + GOLD + '&\\3c' + INK + '&\\bord5}'
POP = r'{\fscx40\fscy40\t(0,160,\fscx112\fscy112)\t(160,280,\fscx100\fscy100)\fad(0,140)}'
SOFT = r'{\fscx85\fscy85\t(0,200,\fscx100\fscy100)\fad(120,140)}'

def ts(t): t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f'{h}:{m:02d}:{s:05.2f}'
def srt(t): ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
ev = []
def D(a, b, style, text, layer=0): ev.append(f'Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{text}')

# ---------- titles ----------
D(.45, 3.0, 'Title', POP + r'{\pos(540,360)}¿TODAVÍA NO SABES' + r'\N' + GW + 'QUÉ REGALARLE?')
D(3.15, 5.55, 'Title', POP + r'{\pos(540,360)}TAMBORCITO' + r'\N' + GW + 'AL RESCATE')
D(5.95, 9.95, 'Title', POP + r'{\pos(540,250)}10 REGALOS PARA HOMBRES' + r'\N' + GW + 'QUE NO FALLAN')
for i, (a, b, ph) in enumerate(GIFTS):
    s0, s1 = S[i + 2], S[i + 3]
    name = a + (r'\N' + GW + b if b else '')
    D(s0 + .62, s1 - .2, 'Name', POP + r'{\pos(540,' + ('420' if b else '450') + ')}' + name)
    D(s0 + .9, s1 - .2, 'Phrase', SOFT + r'{\pos(540,' + ('590' if b else '560') + ')}' + ph)
D(S[12] + .3, S[12] + 2.3, 'Title', POP + r'{\pos(540,300)}EL MEJOR REGALO' + r'\N' + 'NO ES EL MÁS CARO')
D(S[12] + 2.35, S[13] - .1, 'Title', POP + r'{\pos(540,300)}ES EL QUE' + r'\N' + GW + 'DE VERDAD VA A USAR')
D(S[13] + .4, 57.5, 'End', SOFT + r'{\pos(540,1010)}GUARDA ESTE VIDEO')
D(S[13] + 1.4, 57.5, 'Cta', SOFT + r'{\pos(540,1150)}y envíaselo a quien todavía' + r'\N' + 'no sabe qué regalar*')

# ---------- subtitles: chunks of up to 4 words, the spoken word in gold ----------
cues = []
for vid, t0 in sorted(VO.items(), key=lambda kv: kv[1]):
    if vid == 'c2': continue                                  # the end card already says it
    ws = WORDS[vid]; chunks, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) == 4 or re.search(r'[.,:!?¡¿]$', w[0]): chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for c in chunks:
        a, b = t0 + c[0][1], t0 + c[-1][2] + .12
        cues.append((a, b, ' '.join(w[0] for w in c)))
        for j, w in enumerate(c):
            wa = t0 + w[1] if j else a; wb = t0 + c[j + 1][1] if j + 1 < len(c) else b
            txt = ' '.join(('{\\c' + GOLD + '&}' + x[0] + '{\\c' + CREAM + '&}') if k == j else x[0] for k, x in enumerate(c))
            D(wa, wb, 'Sub', r'{\pos(540,1500)}' + txt.upper(), 1)

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,Poppins SemiBold,98,{INK},{INK},{CREAM},&H00000000,0,0,0,0,100,100,0,0,1,7,0,5,70,70,0,1
Style: Name,Poppins SemiBold,112,{INK},{INK},{CREAM},&H00000000,0,0,0,0,100,100,1,0,1,8,0,5,60,60,0,1
Style: Phrase,Playfair Display,58,{INK},{INK},{CREAM},&H00000000,0,1,0,0,100,100,0,0,1,5,0,5,90,90,0,1
Style: Sub,Poppins SemiBold,72,{CREAM},{CREAM},{INK},&H80000000,0,0,0,0,100,100,0,0,1,7,3,5,80,80,0,1
Style: End,Poppins SemiBold,76,{INK},{INK},{CREAM},&H00000000,0,0,0,0,100,100,2,0,1,0,0,5,80,80,0,1
Style: Cta,Playfair Display,58,{INK},{INK},{CREAM},&H00000000,0,1,0,0,100,100,0,0,1,0,0,5,110,110,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(os.path.join(HERE, 'titulos.ass'), 'w').write(head + '\n'.join(ev) + '\n')
cues.append((VO['c2'] + WORDS['c2'][0][1], VO['c2'] + WORDS['c2'][-1][2] + .12, ' '.join(w[0] for w in WORDS['c2'])))
with open(os.path.join(HERE, 'subtitulos_es.srt'), 'w') as f:
    for i, (a, b, x) in enumerate(cues, 1): f.write(f'{i}\n{srt(a)} --> {srt(b)}\n{x}\n\n')
print(len(ev), 'events,', len(cues), 'cues')
