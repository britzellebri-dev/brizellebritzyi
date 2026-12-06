"""Builds subtitulos.ass and subtitulos_es.srt from lines.json, vo/words.json and timing.json (when each line starts)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, 'lines.json'))); W = json.load(open(os.path.join(HERE, 'vo/words.json'))); T = json.load(open(os.path.join(HERE, 'timing.json')))
cues = []
for line in L:
    toks = line['text'].split(); ws = W[line['id']]; t0 = T[line['id']]
    assert len(toks) == len(ws), (line['id'], len(toks), len(ws))
    groups, cur = [], []                          # phrases between punctuation, long ones split in balanced halves
    for i, tok in enumerate(toks):
        cur.append(i)
        if tok[-1] in ',.:?!' or i == len(toks) - 1: groups.append(cur); cur = []
    merged = []
    for g in groups:
        if merged and len(' '.join(toks[j] for j in merged[-1] + g)) <= 22: merged[-1] = merged[-1] + g
        else: merged.append(g)
    groups, out = merged, []
    for g in groups:
        txt = lambda ids: ' '.join(toks[j] for j in ids)
        if len(txt(g)) <= 30 or len(g) < 4: out.append(g); continue
        best = min(range(2, len(g) - 1), key=lambda k: abs(len(txt(g[:k])) - len(txt(g[k:]))) + (8 if toks[g[k - 1]].lower() in ('y', 'el', 'la', 'de', 'su', 'sus', 'con', 'un', 'una', 'para', 'que') else 0))
        out += [g[:best], g[best:]]
    for k, g in enumerate(out):
        a = t0 + max(0, ws[g[0]][1]); b = t0 + ws[g[-1]][2] + .15
        if k + 1 < len(out): b = min(b, t0 + ws[out[k + 1][0]][1])
        cues.append((a, b, ' '.join(toks[j] for j in g).replace('veinte dólares', '20 dólares')))
def ts(t, sep): h, r = divmod(t, 3600); m, s = divmod(r, 60); return f'{int(h)}:{int(m):02d}:{s:05.2f}' if sep == 'ass' else f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}'
head = open(os.path.join(HERE, 'ass_head.txt')).read()
with open(os.path.join(HERE, 'subtitulos.ass'), 'w') as f:
    f.write(head)
    for a, b, x in cues: f.write(f'Dialogue: 0,{ts(a, "ass")},{ts(b, "ass")},Sub,,0,0,0,,{{\\fad(80,80)}}{x}\n')
with open(os.path.join(HERE, 'subtitulos_es.srt'), 'w') as f:
    for i, (a, b, x) in enumerate(cues, 1): f.write(f'{i}\n{ts(a, "srt")} --> {ts(b, "srt")}\n{x}\n\n')
print(len(cues), 'cues')
