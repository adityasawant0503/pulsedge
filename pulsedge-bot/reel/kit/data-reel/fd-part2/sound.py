# Score for the FD story reel: lo-fi keys bed (80 bpm, Am9-Fmaj9-Cmaj9-Em11), the cleaned-up voice chain,
# and only a few quiet effects (soft whoosh on scene changes, a click on "The catch?", a low thud on "fall hard"). Part 2.
# Bed ducks under the voice; master at -14 LUFS.
# usage: python3 -I sound.py audio/vo-timing.json audio/vo.wav audio/mix.wav
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beds import *
tj, vo_path, out = sys.argv[1:4]
TJ = json.load(open(tj)); L = TJ["lines"]; END = TJ["end"]; N = int(END * SR)
VCHAIN = ("highpass=f=75,equalizer=f=220:t=q:w=1:g=2,equalizer=f=4200:t=q:w=1.4:g=1.5,"
          "deesser=i=0.35,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2")
v = load(vo_path, VCHAIN); v = np.pad(v, (0, max(0, N - len(v))))[:N]
vo = np.stack([v, v], 1) + .07 * conv(v, ir(.45, 5000))

bed = lofi(END)[:N]; bed *= .4 * rms(vo) / rms(bed)
fr = int(.01 * SR); m = N // fr; r = np.sqrt((vo[:m * fr, 0] ** 2).reshape(m, fr).mean(1))
on = (r > .02).astype(float); s = 0; env = np.zeros(m)
for i in range(m): s += (on[i] - s) * (.35 if on[i] > s else .025); env[i] = s
duck = 1 - .55 * np.interp(np.arange(N), np.arange(m) * fr, env)
n = np.arange(N); fade = np.minimum(1, n / (.3 * SR)) * np.minimum(1, (N - n) / (2.2 * SR))

sfx = np.zeros((N, 2))
def whoosh(d=.45):
    t = T(d); return noise(d, 300, 4000) * np.sin(np.pi * t / d) ** 2
def snip():
    t = T(.07); return noise(.07, 2500, 9000) * np.exp(-t / .012)
c = lambda l, i: L[l]["chunks"][i]
for ln in L[1:]: place(sfx, whoosh(), ln["start"] - .35, 0, .10)
place(sfx, snip(), c(1, 2) + .12, -.1, .3); place(sfx, snip(), c(1, 2) + .18, .1, .24)
place(sfx, kick(.6), c(2, 3) + 1.15, 0, .45)

mix = vo + bed * (duck * fade)[:, None] + sfx
tmp = out.replace(".wav", "-raw.wav"); save(tmp, mix)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", out], check=True)
print("ok", round(N / SR, 2), "s")
