# Light score for the FD story reel: soft major-key plucks + warm pad, a pop on each number, a snip for the tax bite,
# a soft "coin" chime for +6,500, ticks under the count-ups, whooshes on scene changes. Ducked under the voice, -14 LUFS.
# usage: python3 -I sound.py audio/vo-timing.json audio/vo.wav audio/mix.wav
import json, subprocess, sys
import numpy as np
tj, vo_path, out = sys.argv[1:4]
T = json.load(open(tj)); L = T["lines"]; END = T["end"]; SR = 48000
N = int(END * SR); rng = np.random.default_rng(11)
vo = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", vo_path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                                  capture_output=True, check=True).stdout, dtype=np.float32).astype(np.float64)
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def add(buf, sig, t0, g=1.0):
    i = int(t0 * SR)
    if i < 0: sig, i = sig[-i:], 0
    j = min(N, i + len(sig)); buf[i:j] += g * sig[:j - i]
tt = lambda d: np.arange(int(d * SR)) / SR
t = np.arange(N) / SR
music, sfx = np.zeros(N), np.zeros(N)
def pluck(f, d=0.5):
    x = tt(d); return (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x) + 0.12 * np.sin(6 * np.pi * f * x)) * np.exp(-x / 0.16) * np.clip(x / 0.004, 0, 1)
# 104 bpm eighth-note plucks over C - Am - F - G, one chord per bar
BEAT = 60 / 104; prog = [[261.63, 329.63, 392.0], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66]]
k = 0
while k * BEAT / 2 < END - 1.0:
    t0 = k * BEAT / 2; bar = int(t0 / (4 * BEAT)) % 4; ch = prog[bar]
    f = ch[[0, 1, 2, 1][k % 4]] * (2 if k % 8 >= 4 else 1)
    add(music, pluck(f), t0, 0.22 if k % 2 == 0 else 0.14); k += 1
# warm pad following the chords, plus a soft bass note per bar
pad = np.zeros(N)
for b in range(int(END / (4 * BEAT)) + 1):
    a = b * 4 * BEAT; ch = prog[b % 4]; x = tt(4 * BEAT + 0.3)
    env = np.clip(x / 0.4, 0, 1) * np.clip((4 * BEAT + 0.3 - x) / 0.4, 0, 1)
    sig = sum(np.sin(2 * np.pi * f * x) for f in ch) * env * 0.05 + 0.12 * np.sin(2 * np.pi * ch[0] / 2 * x) * env
    add(pad, sig, a)
music += pad
music *= np.clip((END - t) / 1.2, 0, 1) * np.clip(t / 0.05, 0, 1)
def pop(f0=900, d=0.12):
    x = tt(d); return np.sin(2 * np.pi * (f0 * x - 0.5 * 2500 * x * x)) * np.exp(-x / 0.03)
def snip():
    x = tt(0.07); return band(rng.standard_normal(len(x)), 2500, 9000) * np.exp(-x / 0.012)
def chime(f=1318.5, d=0.9):
    x = tt(d); return (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * 2.01 * f * x)) * np.exp(-x / 0.25)
def whoosh(d=0.35):
    x = tt(d); return band(rng.standard_normal(len(x)), 400, 6000) * np.sin(np.pi * x / d) ** 2
def tick(f=1800):
    x = tt(0.04); return np.sin(2 * np.pi * f * x) * np.exp(-x / 0.008)
c = lambda l, i: L[l]["chunks"][i]
for ln in L[1:]: add(sfx, whoosh(), ln["start"] - 0.3, 0.22)            # scene changes
add(sfx, pop(700), c(0, 1), 0.5)                                         # "?"
add(sfx, chime(), c(1, 1) + 0.1, 0.35)                                   # +6,500
for j in range(9): add(sfx, tick(1700 + 30 * j), c(1, 1) + 0.1 + 0.09 * j, 0.10)
add(sfx, snip(), c(2, 0) + 0.55, 0.7); add(sfx, snip(), c(2, 0) + 0.63, 0.6)   # tax bite
add(sfx, pop(600), c(2, 0) + 0.75, 0.45)                                 # -2,028 label
add(sfx, pop(1000), c(3, 1), 0.45)                                       # onions x2
for j in range(10): add(sfx, tick(1500 + 40 * j), c(3, 2) - 0.3 + 0.1 * j, 0.10)   # price count-up
add(sfx, pop(650), c(4, 1) + 0.15, 0.55)                                 # still short
w = int(0.03 * SR); e = np.sqrt(np.convolve(vo ** 2, np.ones(w) / w, "same"))
speak = np.clip(e / 0.02, 0, 1); kk = int(0.15 * SR); speak = np.convolve(speak, np.ones(kk) / kk, "same")
duck = 1 - 0.55 * np.clip(speak, 0, 1)
mix = vo + 0.30 * music * duck + 0.34 * sfx
mix /= max(1e-9, np.abs(mix).max()) / 0.9
raw = out.replace(".wav", "-raw.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", raw], input=mix.tobytes(), check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", out], check=True)
print("ok", round(len(mix) / SR, 2), "s")
