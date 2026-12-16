# Two grown-up music beds (lo-fi keys, cinematic pulse), a cleaner voice chain, and one audition MP4 with label cards.
# usage: python3 -I music.py <samples_dir>
import subprocess, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]; W = f"{D}/wav"; SR = 48000
rng = np.random.default_rng(7)

def ff(*a, inp=None):
    return subprocess.run(["ffmpeg", "-v", "error", "-y", *a], input=inp, capture_output=True, check=True).stdout
def load(p, af=None):
    return np.frombuffer(ff("-i", p, *(["-af", af] if af else []), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"), np.float32).copy()
def save(p, y):
    y = np.stack([y, y], 1) if y.ndim == 1 else y
    ff("-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", p, inp=y.astype(np.float32).tobytes())
def filt(x, lo=None, hi=None, order=2):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo: g /= np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    return np.fft.irfft(X * (g if x.ndim == 1 else g[:, None]), len(x), axis=0)
def ir(sec, damp, pre=.012):
    n = int(sec * SR); t = np.arange(n) / SR; e = np.exp(-t * 6.9 / sec)
    h = np.stack([filt(rng.standard_normal(n) * e, hi=damp), filt(rng.standard_normal(n) * e, hi=damp)], 1)
    h[:int(pre * SR)] = 0; return h / np.sqrt((h[:, 0] ** 2).sum())
def conv(x, h):
    x = np.stack([x, x], 1) if x.ndim == 1 else x
    N = 1 << (len(x) + len(h)).bit_length()
    return np.fft.irfft(np.fft.rfft(x, N, axis=0) * np.fft.rfft(h, N, axis=0), N, axis=0)[:len(x)]
def place(buf, s, t0, pan=0., g=1.):
    i = int(t0 * SR); n = min(len(s), len(buf) - i)
    if n <= 0: return
    a = (pan + 1) * np.pi / 4; buf[i:i + n, 0] += s[:n] * np.cos(a) * g; buf[i:i + n, 1] += s[:n] * np.sin(a) * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(d * SR)) / SR
def rms(x): return np.sqrt(np.mean(x ** 2) + 1e-12)

# ---- instruments
def rhodes(m, dur, v=.6):
    f = mtof(m); t = T(dur + 1.5); idx = 1.25 * v * np.exp(-t * 2.8) + .1
    y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) + .16 * v * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t * 30)
    return y * np.exp(-t * (.8 + f / 900)) * (1 - np.exp(-t * 300)) * np.where(t < dur, 1, np.exp(-(t - dur) * 7)) * v
def piano(m, dur, v=.5):
    f = mtof(m); t = T(dur + 3); y = np.zeros(len(t))
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk < SR / 2.3: y += np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.3)) * np.exp(-t * (.6 + .5 * k)) / k ** 1.4
    return y * (1 - np.exp(-t * 110)) * np.where(t < dur, 1, np.exp(-(t - dur) * 2.5)) * v
def pad(m, dur, att=1.0, rel=1.4):
    f = mtof(m); t = T(dur + rel); y = sum(2 * ((f * 2 ** (d / 12) * t + rng.uniform()) % 1) - 1 for d in (-.09, 0, .08))
    return y / 3 * np.minimum(1, t / att) * np.where(t < dur, 1, np.exp(-(t - dur) * 4 / rel))
def bass(m, dur, v=.8):
    f = mtof(m); t = T(dur + .3); y = np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)
    return np.tanh(1.4 * y * (1 - np.exp(-t * 200)) * np.exp(-t * 1.1) * np.where(t < dur, 1, np.exp(-(t - dur) * 20))) * v
def pulse(m, v=.8):
    f = mtof(m); t = T(.32); y = np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t)
    return y * (1 - np.exp(-t * 150)) * np.exp(-t * 9) * v
def kick(v=1):
    t = T(.45); ph = 2 * np.pi * np.cumsum(48 + 70 * np.exp(-t * 28)) / SR
    return np.tanh(1.4 * np.sin(ph) * np.exp(-t * 7) * (1 - np.exp(-t * 2000))) * v
def noise(d, lo=None, hi=None):
    n = filt(rng.standard_normal(int(d * SR)), lo, hi); return n / np.abs(n).max()
def snare(v=1):
    t = T(.3); return (.7 * noise(.3, 1200, 6000) * np.exp(-t * 22) + .4 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30)) * v
def hat(v=1):
    t = T(.12); return noise(.12, 7000) * np.exp(-t * 70) * v
def tick(f, v=1):
    t = T(.05); return (.6 * np.sin(2 * np.pi * f * t) + .5 * noise(.05, 2000, 8000)) * np.exp(-t * 160) * v
def boom(v=1):
    t = T(2.5); ph = 2 * np.pi * np.cumsum(34 + 40 * np.exp(-t * 6)) / SR
    return (np.sin(ph) * np.exp(-t * 1.8) + .25 * noise(2.5, None, 300) * np.exp(-t * 3)) * v

def lofi(total):
    b = 60 / 80; bar = 4 * b; n = int(total * SR)
    keys, low, drm = (np.zeros((n, 2)) for _ in range(3))
    prog = [(45, [60, 64, 67, 71]), (41, [57, 60, 64, 67]), (48, [64, 67, 71, 74]), (40, [59, 62, 67, 69])]  # Am9 Fmaj9 Cmaj9 Em11
    for i in range(int(np.ceil(total / bar))):
        t0 = i * bar; root, ch = prog[i % 4]
        for j, m in enumerate(ch): place(keys, rhodes(m, bar * .6, .5), t0 + j * .016, -.3 + j * .2)
        for j, m in enumerate(ch[1:]): place(keys, rhodes(m, b * 1.1, .28), t0 + 2.58 * b + j * .012, .25 - j * .2)
        place(low, bass(root, b * 1.8), t0); place(low, bass(root, b * .8, .55), t0 + 2.58 * b)
        if i >= 1:
            for k in (0, 2.58): place(drm, kick(.9), t0 + k * b)
            for k in (1, 3): place(drm, snare(.32), t0 + k * b + .01)
            for k in range(8): place(drm, hat(.13 if k % 2 == 0 else .08), t0 + (k // 2 + (.58 if k % 2 else 0)) * b, .3)
    trem = 3.1; tt = np.arange(n) / SR
    keys[:, 0] *= 1 + .12 * np.sin(2 * np.pi * trem * tt); keys[:, 1] *= 1 - .12 * np.sin(2 * np.pi * trem * tt)
    keys = filt(keys, 120, 4500); keys += .18 * conv(keys, ir(1.6, 3500))
    vin = np.zeros(n); idx = rng.integers(0, n, int(total * 9)); vin[idx] = rng.uniform(-1, 1, len(idx))
    vin = filt(vin, 900, 8000); vin = vin / np.abs(vin).max() * .05 + filt(rng.standard_normal(n), 300, 4000) * .004
    mix = .55 * keys + .5 * low + .6 * drm + vin[:, None]
    return np.tanh(1.2 * filt(mix, 35, 7000)) / 1.2

def cinematic(total):
    b = 60 / 90; bar = 4 * b; n = int(total * SR)
    pads, pls, pno, tck = (np.zeros((n, 2)) for _ in range(4))
    prog = [(38, [50, 57, 62, 65, 64]), (34, [46, 53, 58, 62, 69]), (31, [43, 50, 55, 58, 62]), (33, [45, 52, 57, 61, 64])]  # Dm(add9) Bbmaj7 Gm7 A
    motif = [[(0, 77), (1.5, 76), (3, 74)], [(0, 74), (1.5, 72), (3, 70)], [(0, 70), (1.5, 69), (3, 67)], [(0, 69), (2, 73), (3, 76)]]
    place(pls, boom(.9), 0)
    for i in range(int(np.ceil(total / bar))):
        t0 = i * bar; root, ch = prog[i % 4]
        for j, m in enumerate(ch): place(pads, pad(m, bar * 1.02), t0, -.5 + j * .25, .5)
        for k, m in motif[i % 4]: place(pno, piano(m, b * 1.4, .55), t0 + k * b, .15)
        for k in range(4): place(tck, tick(3000 if k % 2 == 0 else 2300, .5), t0 + k * b, .4 if k % 2 == 0 else -.4)
        if i >= 1:
            for k in range(8):
                place(pls, pulse(root, .9 if k % 2 == 0 else .55), t0 + k * b / 2)
                place(pls, pulse(root + 12, .28), t0 + k * b / 2)
    pads = filt(pads, 90, 950); pads += .3 * conv(pads, ir(2.4, 2500))
    pno = filt(pno, 150, 3000); pno += .45 * conv(pno, ir(2.8, 3000, .02))
    tck = filt(tck, 1500, 9000); tck += .3 * conv(tck, ir(.8, 6000))
    mix = .55 * pads + .55 * filt(pls, 30, 400) + .5 * pno + .16 * tck
    return np.tanh(1.1 * mix) / 1.1

# ---- voice chain: warm low-mids, clear top, tamed S, gentle compression, a touch of room
VCHAIN = ("highpass=f=75,equalizer=f=220:t=q:w=1:g=2,equalizer=f=4200:t=q:w=1.4:g=1.5,"
          "deesser=i=0.35,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2")
ROOM = ir(.45, 5000)
def voice(name):
    v = load(f"{W}/{name}.wav", VCHAIN); return np.stack([v, v], 1) + .07 * conv(v, ROOM)
def duck_env(v, depth=.55):
    fr = int(.01 * SR); m = len(v) // fr; r = np.sqrt((v[:m * fr, 0] ** 2).reshape(m, fr).mean(1))
    on = (r > .02).astype(float); s = 0; out = np.zeros(m)
    for i in range(m): s += (on[i] - s) * (.35 if on[i] > s else .025); out[i] = s
    return 1 - depth * np.interp(np.arange(len(v)), np.arange(m) * fr, out)
def master(y, path):
    tmp = path + ".raw.wav"; save(tmp, y)
    ff("-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), path); os.remove(tmp)

def with_bed(vname, bedfn, path, pre=2.0, post=3.5):
    v = voice(vname); total = pre + len(v) / SR + post; n = int(total * SR)
    vb = np.zeros((n, 2)); vb[int(pre * SR):int(pre * SR) + len(v)] = v
    bed = bedfn(total)[:n]; bed *= .4 * rms(v) / rms(bed)
    fade = np.minimum(1, np.arange(n) / (.3 * SR)) * np.minimum(1, (n - np.arange(n)) / (2.2 * SR))
    master(vb + bed * (duck_env(vb) * fade)[:, None], path)

S = []
for i, (vn, lab) in enumerate([("aud-af_heart", "Heart"), ("aud-af_bella", "Bella"), ("aud-am_michael", "Michael")]):
    v = voice(vn); y = np.zeros((len(v) + int(.5 * SR), 2)); y[:len(v)] = v; p = f"{W}/s{i + 1}.wav"; master(y, p); S.append(p)
with_bed("p2-af_heart", lofi, f"{W}/s4.wav"); S.append(f"{W}/s4.wav")
with_bed("p2-af_heart", cinematic, f"{W}/s5.wav"); S.append(f"{W}/s5.wav")

# ---- audition MP4: one cream label card per sample, 0.8 s gap before each
CARDS = [("VOICE 1", "Heart", "Warm, natural · female"), ("VOICE 2", "Bella", "Brighter, more energy · female"),
         ("VOICE 3", "Michael", "Deeper · male"), ("MUSIC 1", "Lo-fi keys", "Warm, calm · voice: Heart"),
         ("MUSIC 2", "Cinematic pulse", "Low strings, ticking clock · voice: Heart")]
F = "/usr/share/fonts/opentype/inter/Inter-"
fb, fx, fs = (ImageFont.truetype(F + w + ".otf", s) for w, s in (("Bold", 44), ("ExtraBold", 120), ("Medium", 46)))
lst = []
for i, (k, name, sub) in enumerate(CARDS):
    im = Image.new("RGB", (1080, 1920), "#f4efe6"); d = ImageDraw.Draw(im)
    d.text((540, 300), "PulsEdge · sound check", font=fb, fill="#8a8578", anchor="mm")
    d.text((540, 820), k, font=fb, fill="#1c9467" if k.startswith("VOICE") else "#5b3fd6", anchor="mm")
    d.text((540, 940), name, font=fx, fill="#16182d", anchor="mm")
    d.text((540, 1060), sub, font=fs, fill="#4a4c5e", anchor="mm")
    d.text((540, 1380), f"{i + 1} / 5", font=fb, fill="#8a8578", anchor="mm")
    p = f"{W}/card{i + 1}.png"; im.save(p)
    lst.append([p, 0])
gap = np.zeros((int(.8 * SR), 2), np.float32); parts = []
for i, p in enumerate(S):
    a = np.frombuffer(ff("-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"), np.float32).reshape(-1, 2)
    parts += [gap, a]; lst[i][1] = .8 + len(a) / SR
save(f"{W}/audition.wav", np.concatenate(parts))
with open(f"{W}/cards.txt", "w") as fh:
    for p, dur in lst: fh.write(f"file '{p}'\nduration {dur:.3f}\n")
    fh.write(f"file '{lst[-1][0]}'\n")
out = f"{D}/PulsEdge-sound-check.mp4"
ff("-f", "concat", "-safe", "0", "-i", f"{W}/cards.txt", "-i", f"{W}/audition.wav", "-vf", "fps=10,scale=720:1280,format=yuv420p",
   "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k", "-shortest", out)
print("wrote", out, [round(d, 2) for _, d in lst])
