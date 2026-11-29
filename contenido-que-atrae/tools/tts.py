# Voz en off con Kokoro (voz ef_dora). Uso: python3 -I tools/tts.py <carpeta-modelos-kokoro>
import sys, json, os, wave, numpy as np
from kokoro_onnx import Kokoro
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = sys.argv[1]
k = Kokoro(os.path.join(m, "kokoro-v1.0.onnx"), os.path.join(m, "voices-v1.0.bin"))
lines = json.load(open(os.path.join(ROOT, "assets/vo/lines.json")))
only = sys.argv[2:]
for l in lines:
    if only and l["id"] not in only: continue
    a, sr = k.create(l["text"], voice=l.get("voice", "ef_dora"), speed=l["speed"], lang="es")
    # recorta silencios al principio y al final
    idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - 800): idx[-1] + 2400]
    w = wave.open(os.path.join(ROOT, "assets/vo", l["id"] + ".wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
    print(l["id"], round(len(a) / sr, 2), "termina en", round(l["at"] + len(a) / sr, 2))
