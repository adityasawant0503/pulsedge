# Score for the RBI reel: low pulse + dark pad, impacts on the two key numbers, whooshes on scene changes,
# ticks under the count-ups, ducked under the voice and normalised to -14 LUFS.
# usage: python3 -I sound.py audio/vo-timing.json audio/vo.wav audio/mix.wav
import json, subprocess, sys
import numpy as np
tj, vo_path, out = sys.argv[1:4]
T = json.load(open(tj)); L = T["lines"]; END = T["end"]; SR = 48000
N = int(END * SR); rng = np.random.default_rng(7)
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
# heartbeat-style pulse every 0.6 s (100 bpm), drops out under the last line
def thump():
    x = tt(0.35); return np.sin(2 * np.pi * (48 * x + 70 * 0.025 * (1 - np.exp(-x / 0.025)))) * np.exp(-x / 0.16)
TH = thump(); end_pulse = L[-1]["start"] - 0.3
for k in range(int(END / 0.6) + 1):
    t0 = k * 0.6
    if t0 >= end_pulse: break
    add(music, TH, t0, 0.8); add(music, TH, t0 + 0.18, 0.4)
# pad: D minor drone, lifts to F major for the call to action
minor, major = [146.83, 174.61, 220.0], [174.61, 220.0, 261.63]
lift = t >= L[-1]["start"] - 0.25
pad = sum(np.where(~lift, np.sin(2 * np.pi * f * t), 0) for f in minor) + sum(np.where(lift, np.sin(2 * np.pi * f * t), 0) for f in major)
pad *= 0.045 * (0.75 + 0.25 * np.sin(2 * np.pi * 0.33 * t))
sub = 0.18 * np.sin(2 * np.pi * np.where(lift, 43.65, 36.71) * t)
music += pad + sub
music *= np.clip((END - t) / 1.0, 0, 1) * np.clip(t / 0.03, 0, 1)
def impact(d=1.3, g=1.0):
    x = tt(d); return g * (np.sin(2 * np.pi * (38 * x + 70 * 0.05 * (1 - np.exp(-x / 0.05)))) * np.exp(-x / 0.5)
                         + 0.5 * band(rng.standard_normal(len(x)), 40, 2500) * np.exp(-x / 0.12))
def whoosh(d=0.4):
    x = tt(d); return band(rng.standard_normal(len(x)), 300, 5000) * np.sin(np.pi * x / d) ** 2
def tick(f=1500):
    x = tt(0.05); return np.sin(2 * np.pi * f * x) * np.exp(-x / 0.012)
add(sfx, impact(1.2, 0.9), 0.0)                                  # cold open
add(sfx, impact(1.4, 1.0), L[0]["chunks"][1])                    # "And your EMI just jumped."
add(sfx, impact(1.0, 0.8), L[1]["chunks"][1])                    # "to six percent"
for ln in L[1:]: add(sfx, whoosh(), ln["start"] - 0.35, 0.35)    # scene changes
for k in range(12): add(sfx, tick(1400 + 40 * k), L[3]["chunks"][1] + 0.1 * k, 0.12)   # count-up to +1,595
w = int(0.03 * SR); e = np.sqrt(np.convolve(vo ** 2, np.ones(w) / w, "same"))
speak = np.clip(e / 0.02, 0, 1); k = int(0.15 * SR); speak = np.convolve(speak, np.ones(k) / k, "same")
duck = 1 - 0.6 * np.clip(speak, 0, 1)
mix = vo + 0.32 * music * duck + 0.38 * sfx
mix /= max(1e-9, np.abs(mix).max()) / 0.9
raw = out.replace(".wav", "-raw.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", raw], input=mix.tobytes(), check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", out], check=True)
print("ok", round(len(mix) / SR, 2), "s")
