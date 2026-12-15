import numpy as np, soundfile as sf, json, sys
x, SR = sf.read(sys.argv[2] if len(sys.argv)>2 else "raw_48k.wav")
HOP = 0.005; n = int(HOP*SR); fr = len(x)//n
rms = np.sqrt(np.mean(x[:fr*n].reshape(fr, n)**2, 1) + 1e-12)
db = 20*np.log10(np.convolve(rms, np.ones(4)/4, "same") + 1e-12)
print("peak dBFS %.2f  p95 frame dB %.1f  noise floor p5 %.1f" % (20*np.log10(abs(x).max()), np.percentile(db,95), np.percentile(db,5)))
W = [w for s in json.load(open(sys.argv[3] if len(sys.argv)>3 else "raw_whisper.json", encoding="utf-8"))["segments"] for w in s["words"]]
thr = float(sys.argv[1]) if len(sys.argv) > 1 else -45
q = np.append(db < thr, False); s = None; tot = 0
for i, v in enumerate(q):
    if v and s is None: s = i
    elif not v and s is not None:
        a, b = s*HOP, i*HOP
        if b - a >= 0.12:
            prev = max((w for w in W if w["start"] < a + 0.05), key=lambda w: w["start"], default={"word": "^"})
            print(f"{a:6.2f}-{b:6.2f} {b-a:.2f}  after '{prev['word'].strip()}'")
        s = None
