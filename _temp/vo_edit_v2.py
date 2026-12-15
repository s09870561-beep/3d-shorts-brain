"""Pause tightening v2: cut at the quietest point of each gap with equal-power crossfades,
then lower breaths/mouth noise in the remaining gaps (not removed, so it still sounds human)."""
import sys, json, re, subprocess, wave, numpy as np
src, words_json, out, cap = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
SR = 48000
KEEP = {("pipe.", "and"): 0.55, ("two.", "so"): 0.45}   # dramatic pauses to keep
NO_DUCK = {("beans,", "and")}                             # the laugh lives here
DUCK_DB = -9.0

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).astype(np.float64)
W = json.load(open(words_json, encoding="utf-8"))
norm = lambda s: re.sub(r"[^a-z'.,]", "", s.lower())

def quietest(s, e, win):
    """centre (in samples) of the quietest window of length win inside [s, e)."""
    seg = x[s:e] ** 2
    if len(seg) <= win: return (s + e) // 2
    c = np.convolve(seg, np.ones(win), "valid")
    return s + int(np.argmin(c)) + win // 2

# --- plan cuts and duck regions in source time
cuts, ducks = [], []
for a, b in zip(W, W[1:]):
    key = (norm(a["w"]), norm(b["w"]).rstrip(".,"))
    s, e = int(a["e"] * SR), int(b["s"] * SR)
    g = (e - s) / SR
    limit = KEEP.get(key, cap)
    if g > limit:
        ex = int((g - limit) * SR)
        # remove the excess centred on the quietest part of the gap, staying 60 ms clear of both words
        lo, hi = s + int(0.06 * SR), e - int(0.06 * SR)
        c = quietest(lo, hi, max(ex, int(0.03 * SR))) if hi > lo else (s + e) // 2
        cs = max(lo if hi > lo else s, c - ex // 2); ce = cs + ex
        if ce > (hi if hi > lo else e): ce = hi if hi > lo else e; cs = ce - ex
        cuts.append((cs, ce))
    if g > 0.12 and key not in NO_DUCK:
        ducks.append((s + int(0.035 * SR), e - int(0.035 * SR)))

# --- duck breaths (applied before cutting, in source time)
gain = np.ones_like(x)
R = int(0.02 * SR); low = 10 ** (DUCK_DB / 20)
for s, e in ducks:
    if e - s < 2 * R: continue
    gain[s:e] = low
    gain[s:s + R] = np.linspace(1, low, R)
    gain[e - R:e] = np.linspace(low, 1, R)
x = x * gain

# --- apply cuts with 25 ms equal-power crossfades
F = int(0.025 * SR)
t = np.linspace(0, np.pi / 2, F)
fo, fi = np.cos(t), np.sin(t)
y = []; pos = 0
cuts.sort()
pieces = []
for cs, ce in cuts:
    pieces.append(x[pos:cs]); pos = ce
pieces.append(x[pos:])
y = pieces[0]
for p in pieces[1:]:
    if len(y) > F and len(p) > F:
        y = np.concatenate([y[:-F], y[-F:] * fo + p[:F] * fi, p[F:]])
    else:
        y = np.concatenate([y, p])
y = y - y.mean()
pcm = (np.clip(y, -1, 1) * 32767).astype(np.int16)
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print(f"cuts {len(cuts)} ({sum(e - s for s, e in cuts) / SR:.1f}s removed), ducked gaps {len(ducks)}, length {len(y) / SR:.2f}s")
