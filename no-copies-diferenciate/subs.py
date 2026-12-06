"""Word-synced subtitles (ASS + SRT) from lines.json. Chunks of up to 4 words / 24 characters, broken at punctuation;
the word being said turns gold. v12 and v13 are left out: they are fully typeset on screen as giant type."""
import json
LS = json.load(open('lines.json')); SKIP = {'v12', 'v13'}
def ts(t, srt=False):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}' if srt else f'{h}:{m:02d}:{s:05.2f}'
# display text uses the script's punctuation (word boundaries drop it)
texts = {L['id']: L['text'].split() for L in LS}
for L in LS:
    if L['id'] in SKIP: continue
    toks = texts[L['id']]; i = 0
    for w in L['words']:
        if i < len(toks): w['d'] = toks[i]; i += 1
chunks = []
for L in LS:
    if L['id'] in SKIP: continue
    cur = []
    for w in L['words']:
        cur.append(w)
        txt = ' '.join(x.get('d', x['w']) for x in cur)
        if len(cur) >= 4 or len(txt) >= 20 or w.get('d', w['w'])[-1] in '.,:?!…»' or w is L['words'][-1]: chunks.append(cur); cur = []
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins ExtraBold,104,&H00ECF3F7,&H00ECF3F7,&H00121214,&H64000000,0,0,0,0,100,100,0,0,1,9,4,2,70,70,290,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev, srt = [], []
for n, ch in enumerate(chunks):
    a = ch[0]['s']; b = ch[-1]['e'] + .12
    if n + 1 < len(chunks): b = min(b + .3, chunks[n + 1][0]['s'])
    for j, w in enumerate(ch):
        s0 = a if j == 0 else w['s']; s1 = ch[j + 1]['s'] if j + 1 < len(ch) else b
        parts = [('{\\c&H008AC8E6&}' + x.get('d', x['w']) + '{\\c&H00ECF3F7&}') if k == j else x.get('d', x['w']) for k, x in enumerate(ch)]
        pop = '{\\fscx106\\fscy106\\t(0,90,\\fscx100\\fscy100)}' if j == 0 else ''
        ev.append(f'Dialogue: 0,{ts(s0)},{ts(s1)},Cap,,0,0,0,,{pop}' + ' '.join(parts))
    srt.append(f"{n + 1}\n{ts(a, True)} --> {ts(b, True)}\n{' '.join(x.get('d', x['w']) for x in ch)}\n")
open('subtitulos.ass', 'w').write(hdr + '\n'.join(ev) + '\n'); open('subtitulos_es.srt', 'w').write('\n'.join(srt))
print(len(chunks), 'chunks')
