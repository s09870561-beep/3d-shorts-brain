import sys, json, re, subprocess, difflib, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
script = open(r"D:\3d shorts\bunker\VO_ELEVENLABS.md", encoding="utf-8").read().split("```")[1]
ref = re.findall(r"[a-z']+", re.sub(r"\[[^\]]*\]", "", script).lower())
SR = 16000

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)

def f0(x):
    # frame-wise autocorrelation pitch, 40 ms frames, 10 ms hop, 70-400 Hz
    out = []
    n, hop = 640, 160
    lo, hi = SR // 400, SR // 70
    for i in range(0, len(x) - n, hop):
        fr = x[i:i + n] - x[i:i + n].mean()
        e = (fr ** 2).sum()
        if e < 1e-3:
            out.append(np.nan); continue
        ac = np.correlate(fr, fr, "full")[n - 1:]
        lag = lo + np.argmax(ac[lo:hi])
        out.append(SR / lag if ac[lag] / ac[0] > 0.45 else np.nan)
    return np.array(out)

for name in sys.argv[1:]:
    p = rf"D:\3d shorts\bunker\vo_takes\{name}.mp3"
    words = json.load(open(rf"D:\3d shorts\bunker\vo_work\{name}_words.json", encoding="utf-8"))
    hyp = [re.sub(r"[^a-z']", "", w["w"].lower()) for w in words]
    errs = [f"{op} {ref[a:b]}->{hyp[c:d]}" for op, a, b, c, d in difflib.SequenceMatcher(None, ref, hyp).get_opcodes() if op != "equal"]
    x = load(p)
    dur = len(x) / SR
    gaps = [words[i + 1]["s"] - words[i]["e"] for i in range(len(words) - 1)]
    big = sorted(((g, words[i]["w"], words[i + 1]["w"]) for i, g in enumerate(gaps) if g > 0.9), reverse=True)[:6]
    long_words = sorted(((w["e"] - w["s"], w["w"], w["s"]) for w in words if w["e"] - w["s"] > 0.9), reverse=True)[:5]
    speech = words[-1]["e"] - words[0]["s"]
    pitch = f0(x)
    v = pitch[~np.isnan(pitch)]
    semis = 12 * np.log2(v / np.median(v))
    # loudness per word
    wdb = []
    for w in words:
        seg = x[int(w["s"] * SR):int(w["e"] * SR)]
        if len(seg): wdb.append(20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9))
    wdb = np.array(wdb)
    peak = np.abs(x).max()
    print(f"\n=== {name}  dur {dur:.1f}s  speech {speech:.1f}s  {len(words)/speech:.2f} words/s")
    print("word errors:", errs or "none")
    print(f"pitch median {np.median(v):.0f} Hz, range p5-p95 {np.percentile(semis,5):.1f}..{np.percentile(semis,95):.1f} semitones, std {semis.std():.2f} st")
    print(f"word loudness std {wdb.std():.2f} dB, quietest-loudest p5/p95 {np.percentile(wdb,5):.1f}/{np.percentile(wdb,95):.1f} dB, peak {20*np.log10(peak):.1f} dBFS")
    print(f"gaps>0.6s: {sum(g>0.6 for g in gaps)}, total gap time {sum(max(g,0) for g in gaps):.1f}s")
    print("longest gaps:", [(round(g, 2), a, b) for g, a, b in big])
    print("stretched words:", [(round(d, 2), w, s) for d, w, s in long_words])
