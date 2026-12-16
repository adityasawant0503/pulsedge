# Voice audition takes with paced delivery: per-phrase speed + deliberate pauses (slower on the reveal lines).
# usage: venv/bin/python -I voices.py <models_dir> <out_dir>
import sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M, OUT = sys.argv[1], sys.argv[2]
k = Kokoro(M + "/kokoro-v1.0.onnx", M + "/voices-v1.0.bin")

# (text, speed, pause after in s)
AUDITION = [  # Part 1 opening: same lines for every voice so they compare fairly
    ("Your FD is growing.", 1.0, 0.32),
    ("So why is it buying less?", 0.92, 0.65),
    ("One lakh, at six and a half percent.", 1.02, 0.28),
    ("Then... tax takes a bite.", 0.9, 0.0),
]
PART2 = [  # Part 2 opening: used under the music beds
    ("Your FD lost to your kitchen.", 0.98, 0.32),
    ("So how do people fight back?", 0.92, 0.75),
    ("One: shrink the tax bite.", 0.95, 0.38),
    ("PPF interest, for example, is tax-free.", 1.0, 0.0),
]

def trim(x, sr, thr=0.012):
    i = np.where(np.abs(x) > thr)[0]
    if not len(i): return x
    return x[max(0, i[0] - int(.02 * sr)): min(len(x), i[-1] + int(.07 * sr))]

def take(lines, voice, name):
    out = []; sr = 24000
    for text, spd, pause in lines:
        a, sr = k.create(text, voice=voice, speed=spd, lang="en-us")
        out += [trim(np.asarray(a, np.float32), sr), np.zeros(int(pause * sr), np.float32)]
    y = np.concatenate(out)
    sf.write(f"{OUT}/{name}.wav", y, sr)
    print(name, round(len(y) / sr, 2), "s")

for v in ["af_heart", "af_bella", "am_michael"]:
    take(AUDITION, v, "aud-" + v)
take(PART2, "af_heart", "p2-af_heart")
