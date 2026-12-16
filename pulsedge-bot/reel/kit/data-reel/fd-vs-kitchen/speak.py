# Paced voiceover: each phrase has its own speed and the pause after it; slower on reveals, a beat before punchlines.
# usage: venv/bin/python -I speak.py <models_dir> audio/vo.wav af_heart
import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M, out, voice = sys.argv[1], sys.argv[2], sys.argv[3]
k = Kokoro(M + "/kokoro-v1.0.onnx", M + "/voices-v1.0.bin")
# one list per scene: (text, speed, pause after the phrase); LINE_GAP = pause after the scene
LINES = [
 [("Your FD is growing.", 1.0, .32), ("So why is it buying less?", .92, 0)],
 [("One lakh in an FD, at six and a half percent.", 1.02, .22), ("A year later: six thousand five hundred more.", .98, 0)],
 [("Then... tax takes a bite.", .9, .3), ("You keep about four and a half thousand.", .95, 0)],
 [("Meanwhile, food prices rose nine percent.", 1.0, .22), ("Onions more than doubled.", .94, .25), ("Same groceries: about nine thousand more.", .96, 0)],
 [("Your money grew.", .96, .35), ("Your groceries... grew faster.", .88, 0)],
 [("So how do you beat this?", .94, .3), ("Part two is next. Follow PulsEdge, so you don't miss it.", 1.0, 0)],
]
LINE_GAP = [.5, .3, .32, .4, .45, 0]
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
json.dump({"lines": timing, "audio": round(pos, 3), "end": round(pos + 1.3, 2)}, open(out.replace(".wav", "-timing.json"), "w"), indent=1)
for t in timing: print(t)
print("total", round(pos, 2))
