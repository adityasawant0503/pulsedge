# Paced voiceover: each phrase has its own speed and the pause after it; slower on reveals, a beat before punchlines.
# usage: venv/bin/python -I speak.py <models_dir> audio/vo.wav af_heart
import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M, out, voice = sys.argv[1], sys.argv[2], sys.argv[3]
k = Kokoro(M + "/kokoro-v1.0.onnx", M + "/voices-v1.0.bin")
# one list per scene: (text, speed, pause after the phrase); LINE_GAP = pause after the scene
LINES = [
 [("Your FD lost to your kitchen.", 1.0, .26), ("So how do people fight back?", .94, 0)],
 [("One: shrink the tax bite.", .99, .22), ("PPF interest, for example, is tax-free.", 1.03, .25), ("The catch? It's locked for fifteen years.", .98, 0)],
 [("Two: give money time.", .99, .22), ("Money you won't need for years", 1.05, .08), ("can take more risk, like stock index funds.", 1.05, .2), ("No fixed return. They can fall hard.", .96, 0)],
 [("Three: don't use one basket.", .99, .22), ("Keep some steady. Let some grow.", .97, 0)],
 [("Your mix depends on when you need the money.", .99, .25), ("Not advice. A registered adviser can help.", 1.04, .25), ("Follow PulsEdge.", 1.0, 0)],
]
LINE_GAP = [.4, .3, .3, .3, 0]
def trim(x, sr, thr=0.012):
    i = np.where(np.abs(x) > thr)[0]
    if not len(i): return x
    return x[max(0, i[0] - int(.02 * sr)): min(len(x), i[-1] + int(.07 * sr))]
SR = 24000; parts = []; timing = []; pos = 0.08
for li, line in enumerate(LINES):
    chunks = []; start = pos
    for text, spd, pause in line:
        a, SR = k.create(text, voice=voice, speed=spd, lang="en-us")
        a = trim(np.asarray(a, np.float32), SR)
        chunks.append(round(pos, 3)); parts.append((pos, a)); pos += len(a) / SR + pause
    timing.append({"start": round(start, 3), "end": round(pos, 3), "chunks": chunks}); pos += LINE_GAP[li]
y = np.zeros(int((pos + .1) * SR), np.float32)
for p, a in parts: i = int(p * SR); y[i:i + len(a)] += a
sf.write(out, y, SR)
json.dump({"lines": timing, "audio": round(pos, 3), "end": round(pos + 1.1, 2)}, open(out.replace(".wav", "-timing.json"), "w"), indent=1)
for t in timing: print(t)
print("total", round(pos, 2))
