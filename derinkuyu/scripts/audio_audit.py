"""Technical audit of a finished mix (the engineer's 'listening' by measurement) + spectrogram images.
Usage: python audio_audit.py <mix_name>"""
import subprocess, sys, os, json
import numpy as np
from PIL import Image, ImageDraw
SR = 48000; NAME = sys.argv[1]; D = r"D:\3d shorts\derinkuyu\audio"; OUT = r"D:\3d shorts\derinkuyu\renders\review"
def L(p, ch=2, af=None, sr=SR):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-"],
                                     capture_output=True).stdout, np.float32)
    return x.reshape(-1, ch) if ch == 2 else x
mix = L(os.path.join(D, NAME + ".wav")); vo = L(r"D:\3d shorts\derinkuyu\vo\VO_derinkuyu.wav", 1)
sfx = L(os.path.join(D, NAME + "_stem_sfx.wav")); amb = L(os.path.join(D, NAME + "_stem_ambience.wav")); mus = L(os.path.join(D, NAME + "_stem_music.wav"))
n = min(len(mix), len(sfx)); mono = mix[:n].mean(1); issues = []
def tm(i): return f"{i / SR:5.2f}s (f{int(i / SR * 30) + 1})"

# 1 clipping
clip = np.where(np.abs(mix) > 0.985)[0]; print("1 CLIPPING samples:", len(clip))
# 2 clicks: big sample-to-sample jumps not explained by loud HF content (in sfx + ambience stems)
for nm, x in (("sfx", sfx), ("ambience", amb), ("music", mus)):
    d = np.abs(np.diff(x.mean(1))); hp = np.abs(x.mean(1) - np.convolve(x.mean(1), np.ones(9) / 9, "same"))
    ref = np.convolve(hp, np.ones(480) / 480, "same") + 1e-5
    cand = np.where((d[:len(ref) - 1] > 0.05) & (d[:len(ref) - 1] > 12 * ref[:-1]))[0]
    groups = []
    for c in cand:
        if not groups or c - groups[-1] > SR * 0.05: groups.append(c)
    print(f"2 CLICKS in {nm}: {len(groups)}", [tm(g) for g in groups[:12]]); issues += [("click", nm, g) for g in groups]
# 3 phase / mono compatibility per second
bad = []
for s in range(int(n / SR)):
    a = mix[s * SR:(s + 1) * SR]; c = np.corrcoef(a[:, 0], a[:, 1])[0, 1]
    if c < 0.2: bad.append((s, round(c, 2)))
print("3 MONO-RISK seconds (L/R corr < 0.2):", bad)
# 4 spectral balance per section: bands (dB re full)
def band(x, lo, hi):
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
    return 10 * np.log10(X[(f >= lo) & (f < hi)].sum() / X.sum() + 1e-12)
secs = [("hook", 0, 5), ("door", 5.5, 15), ("dark", 21.4, 23.5), ("shaft/50+", 24, 28.6), ("well", 29, 36), ("animals", 36.6, 41),
        ("city 85m", 42, 49), ("crawl", 52, 56), ("goat", 58, 60.4), ("forgotten", 61, 63.5), ("wall", 64, 65.8), ("finale", 66, 69.5)]
print("4 BALANCE (dB share): sub<60 | low 60-200 | MUD 200-500 | mid .5-2k | PRES 2-5k | air 8k+")
for nm, a, b in secs:
    x = mono[int(a * SR):int(b * SR)]
    print(f"   {nm:10s} {band(x,20,60):6.1f} {band(x,60,200):6.1f} {band(x,200,500):6.1f} {band(x,500,2000):6.1f} {band(x,2000,5000):6.1f} {band(x,8000,20000):6.1f}")
# 5 speech masking in the intelligibility band (1-4 kHz): VO vs everything else, per 100 ms while VO speaks
nv = min(len(vo), n); other = (mix[:nv].mean(1) - 0)   # mix includes vo -> estimate others from stems
oth = (sfx[:nv] + amb[:nv] + mus[:nv]).mean(1)
def bp(x):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < 1000) | (f > 4000)] = 0; return np.fft.irfft(X, len(x))
hop = SR // 10; mask = []
for i in range(0, nv - hop, hop):
    v = np.sqrt(np.mean(bp(vo[i:i + hop]) ** 2)); o = np.sqrt(np.mean(bp(oth[i:i + hop]) ** 2)) + 1e-9
    if np.sqrt(np.mean(vo[i:i + hop] ** 2)) > 0.02: mask.append((i, 20 * np.log10(v / o)))
worst = sorted(mask, key=lambda t: t[1])[:10]
print("5 SPEECH-BAND margin (VO over rest, 1-4 kHz): median", round(float(np.median([m for _, m in mask])), 1), "dB; worst:", [(tm(i), round(m, 1)) for i, m in worst])
# 6 abrupt level jumps in ambience (bed edges)
e = np.array([np.sqrt(np.mean(amb[i:i + 2400] ** 2)) + 1e-6 for i in range(0, len(amb) - 2400, 2400)])
jumps = [(round(k * 0.05, 2), round(20 * np.log10(e[k] / e[k - 1]), 1)) for k in range(1, len(e)) if abs(20 * np.log10(e[k] / e[k - 1])) > 9]
print("6 AMBIENCE JUMPS > 9 dB in 50 ms:", jumps[:15])
# 7 dropouts: any 150 ms window more than 30 dB below the running level
r = np.array([np.sqrt(np.mean(mono[i:i + 7200] ** 2)) + 1e-7 for i in range(0, n - 7200, 7200)])
print("7 DROPOUTS:", [round(k * 0.15, 2) for k in range(1, len(r) - 1) if 20 * np.log10(r[k] / np.median(r)) < -30])

# spectrogram image (full mix, log-frequency, 70 s), with beat labels
W, H = 2100, 420; img = np.zeros((H, W))
win = 4096; hopS = (n - win) // W
fr = np.geomspace(30, 16000, H)
fbin = np.fft.rfftfreq(win, 1 / SR); idx = np.searchsorted(fbin, fr)
for x in range(W):
    seg = mono[x * hopS:x * hopS + win] * np.hanning(win); S = 20 * np.log10(np.abs(np.fft.rfft(seg)) + 1e-9)
    img[:, x] = S[np.clip(idx, 0, len(S) - 1)][::-1]
img = np.clip((img - img.max() + 80) / 80, 0, 1)
rgb = (np.stack([img ** 0.7, img ** 1.6, img ** 3.0], 2) * 255).astype(np.uint8)
im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
for nm, a, b in secs: d.text((int(a / (n / SR) * W) + 2, 2), nm, fill=(255, 255, 0)); d.line([(int(a / (n / SR) * W), 0), (int(a / (n / SR) * W), H)], fill=(80, 80, 80))
for fq in (100, 500, 2000, 8000): y = H - 1 - int(np.searchsorted(fr, fq)); d.text((2, y), f"{fq}Hz", fill=(0, 255, 255))
im.save(os.path.join(OUT, f"spectrogram_{NAME}.png")); print("spectrogram saved")
