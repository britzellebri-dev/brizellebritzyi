"""Voice: lines.json -> vo/<id>.wav with Kokoro (ef_dora), durations -> vo/dur.json.
   KOKORO=<dir with kokoro-v1.0.onnx and voices-v1.0.bin> python3 tts.py"""
import json, os, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.environ['KOKORO']
k = Kokoro(os.path.join(K, 'kokoro-v1.0.onnx'), os.path.join(K, 'voices-v1.0.bin'))
dur = {}
for L in json.load(open(os.path.join(HERE, 'lines.json'))):
    a, sr = k.create(L['text'], voice=L.get('voice', 'ef_dora'), speed=L.get('speed', 1.0), lang='es')
    sf.write(os.path.join(HERE, 'vo', L['id'] + '.wav'), a, sr); dur[L['id']] = round(len(a) / sr, 3)
json.dump(dur, open(os.path.join(HERE, 'vo/dur.json'), 'w'), indent=1); print(dur, sum(dur.values()))
