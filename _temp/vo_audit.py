"""Technical audit of a voice-over: clicks, noise floor, sibilance, breaths, sentence loudness, clipped word ends, spectrum vs reference."""
import sys, json, re, subprocess, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
SR = 48000

def load(p, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

def db(v): return 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-12)

def band_db(x, lo, hi):
    n = 4096
    spec = np.zeros(n // 2 + 1)
    for i in range(0, len(x) - n, n // 2):
        spec += np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    return 10 * np.log10(spec[(f >= lo) & (f < hi)].sum() / spec.sum() + 1e-12)

path, wjson = sys.argv[1], sys.argv[2]
ref = sys.argv[3] if len(sys.argv) > 3 else None
x = load(path)
W = json.load(open(wjson, encoding="utf-8"))
print(f"== {path}  {len(x)/SR:.2f}s")

# 1 clicks: high-passed sample jumps far above local level
hp = np.diff(x, 2)
loc = np.convolve(np.abs(hp), np.ones(480) / 480, "same") + 1e-6
spikes = np.where(np.abs(hp) > 12 * loc)[0]
spikes = spikes[np.abs(hp[spikes]) > 0.02]
groups = []
for s in spikes:
    if not groups or s - groups[-1] > SR * 0.05: groups.append(s)
print("clicks:", len(groups), [round(g / SR, 2) for g in groups[:15]])

# 2 noise floor in gaps
gaps = [(a["e"] + 0.04, b["s"] - 0.04) for a, b in zip(W, W[1:]) if b["s"] - a["e"] > 0.2]
gl = [db(x[int(s * SR):int(e * SR)]) for s, e in gaps if e > s]
print(f"gap level: median {np.median(gl):.1f} dB, max {max(gl):.1f} dB (breaths/noise if > -45)")
loud_gaps = [(round(s, 2), round(l, 1)) for (s, e), l in zip(gaps, gl) if l > -42]
print("loud gaps (breath/mouth noise?):", loud_gaps)

# 3 per-sentence loudness
sent, cur = [], []
for w in W:
    cur.append(w)
    if re.search(r"[.?!]$", w["w"]): sent.append(cur); cur = []
if cur: sent.append(cur)
sl = []
for s in sent:
    seg = np.concatenate([x[int(w["s"] * SR):int(w["e"] * SR)] for w in s])
    sl.append((round(s[0]["s"], 1), " ".join(w["w"] for w in s[:5]), round(db(seg), 1)))
m = np.median([v for *_, v in sl])
print(f"sentence loudness median {m:.1f} dB; outliers (>3 dB off):")
for t, txt, v in sl:
    if abs(v - m) > 3: print(f"   {t:6.1f}s {v - m:+.1f} dB  {txt}")

# 4 word tails: last word of each sentence much quieter than the sentence = swallowed ending
print("swallowed sentence endings (last word >9 dB under sentence):")
for s in sent:
    if len(s) < 3: continue
    body = db(np.concatenate([x[int(w["s"] * SR):int(w["e"] * SR)] for w in s[:-1]]))
    last = db(x[int(s[-1]["s"] * SR):int(s[-1]["e"] * SR)])
    if body - last > 9: print(f"   {s[-1]['s']:6.1f}s '{s[-1]['w']}' {last - body:+.1f} dB")

# 5 sibilance: 5-9 kHz share per word
sib = []
for w in W:
    seg = x[int(w["s"] * SR):int(w["e"] * SR)]
    if len(seg) < 2048: continue
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    f = np.fft.rfftfreq(len(seg), 1 / SR)
    sib.append((10 * np.log10(sp[(f > 5000) & (f < 9000)].sum() / sp.sum()), w["w"], w["s"]))
sv = np.array([s[0] for s in sib])
print(f"sibilance share median {np.median(sv):.1f} dB; harshest:", [(round(a, 1), b, c) for a, b, c in sorted(sib, reverse=True)[:5]])

# 6 spectral balance
bands = [(60, 150, "rumble/chest"), (150, 400, "body/mud"), (400, 1500, "core"), (1500, 4000, "presence"), (4000, 9000, "sibilance/air"), (9000, 16000, "air")]
xb = [band_db(x, lo, hi) for lo, hi, _ in bands]
if ref:
    r = load(ref)
    rb = [band_db(r, lo, hi) for lo, hi, _ in bands]
    print("spectrum (share of energy, dB)  ours | reference | diff")
    for (lo, hi, n), a, b in zip(bands, xb, rb): print(f"   {lo:>5}-{hi:<5} {n:15s} {a:6.1f} | {b:6.1f} | {a - b:+.1f}")
else:
    for (lo, hi, n), a in zip(bands, xb): print(f"   {lo}-{hi} {n}: {a:.1f}")
print(f"DC offset {x.mean():.5f}, peak {20*np.log10(np.abs(x).max()):.1f} dBFS")
