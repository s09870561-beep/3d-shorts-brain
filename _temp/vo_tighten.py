# cap inter-word gaps using whisper timings; cut only the middle of a gap, short crossfades
import sys, json, re, subprocess, numpy as np, wave
src, words_json, out, cap = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
keep = {("pipe.", "and"): 0.55, ("two.", "so"): 0.45}   # dramatic pauses to keep: before reveal, after the dark
SR = 48000
raw = subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
x = np.frombuffer(raw, np.float32).copy()
W = json.load(open(words_json, encoding="utf-8"))
norm = lambda s: re.sub(r"[^a-z'.]", "", s.lower())
cuts = []
for a, b in zip(W, W[1:]):
    g = b["s"] - a["e"]
    c = keep.get((norm(a["w"]), norm(b["w"]).rstrip(".")), cap)
    if g > c:
        mid = (a["e"] + b["s"]) / 2; ex = g - c
        cuts.append((mid - ex/2, mid + ex/2))
F = int(0.015*SR); parts = []; pos = 0
for s, e in cuts:
    s, e = int(s*SR), int(e*SR)
    parts.append(x[pos:s]); pos = e
parts.append(x[pos:])
y = parts[0]
for p in parts[1:]:
    if len(y) > F and len(p) > F:
        r = np.linspace(0, 1, F, dtype=np.float32)
        y = np.concatenate([y[:-F], y[-F:]*(1-r) + p[:F]*r, p[F:]])
    else: y = np.concatenate([y, p])
pcm = (np.clip(y, -1, 1)*32767).astype(np.int16)
with wave.open(out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print(f"cuts {len(cuts)}, removed {sum(e-s for s,e in cuts):.1f}s, new length {len(y)/SR:.2f}s")
