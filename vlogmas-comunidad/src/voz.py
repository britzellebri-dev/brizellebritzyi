"""Voz en off en español con Kokoro (voz ef_dora) → vo/v1..v7.wav (24 kHz).
Uso: python3 src/voz.py RUTA_MODELOS   (carpeta con kokoro-v1.0.onnx y voices-v1.0.bin)"""
import json, sys, wave
import numpy as np
from kokoro_onnx import Kokoro

d = sys.argv[1]
k = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin")
for ln in json.load(open("lines.json")):
    a, sr = k.create(ln["text"], voice="ef_dora", speed=ln.get("speed", 1.1), lang="es")
    nz = np.where(np.abs(a) > .01)[0]; a = a[max(0, nz[0] - 600): nz[-1] + 1200]  # recorta silencios
    with wave.open(f"vo/{ln['id']}.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    print(ln["id"], round(len(a) / sr, 2), "s")
