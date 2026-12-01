"""Whisper check + word timings for subtitles -> vo/words.json. The words are the script's; Whisper gives the times
(when its word count differs, the line's speech span is shared out by word length)."""
import json, os, whisper
HERE = os.path.dirname(os.path.abspath(__file__)); m = whisper.load_model(os.environ.get('WM', 'small'))
out = {}
for L in json.load(open(os.path.join(HERE, 'lines.json'))):
    r = m.transcribe(os.path.join(HERE, 'vo', L['id'] + '.wav'), language='es', word_timestamps=True, temperature=0)
    ww = [w for s in r['segments'] for w in s['words']]; sw = L['text'].split()
    if len(ww) == len(sw): out[L['id']] = [[s, round(w['start'], 3), round(w['end'], 3)] for s, w in zip(sw, ww)]
    else:
        a, b = ww[0]['start'], ww[-1]['end']; n = sum(len(s) + 2 for s in sw); t = a; out[L['id']] = []
        for s in sw: d = (b - a) * (len(s) + 2) / n; out[L['id']].append([s, round(t, 3), round(t + d, 3)]); t += d
    print(L['id'], len(ww) == len(sw), '|', r['text'].strip())
json.dump(out, open(os.path.join(HERE, 'vo/words.json'), 'w'), ensure_ascii=False, indent=0)
