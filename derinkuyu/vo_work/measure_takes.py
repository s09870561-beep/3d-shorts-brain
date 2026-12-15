import json, sys, subprocess, re, numpy as np
sys.path.insert(0, r"D:\3d shorts\_temp")
W = r"D:\3d shorts\derinkuyu\vo_work"
def words(n): return [w for s in json.load(open(f"{W}\\{n}.json"))["segments"] for w in s["words"]]
def lufs(p):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
def rms_frames(p, hop=0.01):
    import wave
    w = wave.open(p); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    h = int(hop * sr); n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9), len(x) / sr
for n in ("hook", "main", "ending"):
    ws = words(n); dur = ws[-1]["end"] - ws[0]["start"]
    gaps = np.array([ws[i + 1]["start"] - ws[i]["end"] for i in range(len(ws) - 1)])
    db, total = rms_frames(f"{W}\\{n}.wav"); thr = np.percentile(db, 95) - 35
    sil = db < thr; runs = []; k = 0
    while k < len(sil):
        if sil[k]:
            j = k
            while j < len(sil) and sil[j]: j += 1
            runs.append((j - k) * 0.01); k = j
        else: k += 1
    inner = [r for r in runs[1:-1] if r >= 0.05]
    print(f"{n:7s} file {total:5.2f}s | speech {dur:5.2f}s | words {len(ws)} | {len(ws)/dur:.2f} w/s | whisper gaps mean {gaps.mean():.3f} max {gaps.max():.2f} >0.25s: {(gaps>0.25).sum()} | "
          f"energy pauses>=50ms: {len(inner)} total {sum(inner):.2f}s max {max(inner) if inner else 0:.2f}s | lead {runs[0] if sil[0] else 0:.2f}s tail {runs[-1] if sil[-1] else 0:.2f}s | {lufs(W + chr(92) + n + '.wav'):.1f} LUFS")
