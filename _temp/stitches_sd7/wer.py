import sys, subprocess, numpy as np, re, os, json
os.environ["HF_HUB_OFFLINE"] = "1"
from faster_whisper import WhisperModel
M = WhisperModel(r"D:\3d shorts\_temp\whisper_models\models--Systran--faster-whisper-small.en\snapshots\d1d751a5f8271d482d14ca55d9e2deeebbae577f", device="cpu", compute_type="int8")
T = json.load(open(r"D:\3d shorts\stitches\stitches_timestamps_v2.json"))
words = T["words"]; get = lambda w, k: w[k] if isinstance(w, dict) else None
# sentence windows from word timings
txt = open(r"D:\3d shorts\stitches\vo_clean_v2.txt").read().split()
W = []; cur = []
for w in words:
    cur.append(w)
    if re.search(r"[.?!]$", w.get("word", w.get("text", ""))): W.append(cur); cur = []
if cur: W.append(cur)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
def ed(a, b):
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(b) + 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] != b[j - 1]))
    return d[-1]
for p in sys.argv[1:]:
    E = N = 0; out = []
    for s in W:
        a = max(0, s[0]["start"] - .25); b = s[-1]["end"] + .25; ref = norm(" ".join(x.get("word", x.get("text", "")) for x in s))
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-af", f"atrim={a}:{b},pan=mono|c0=0.5*c0+0.5*c1,highpass=f=300,highpass=f=300,lowpass=f=7000", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        seg, _ = M.transcribe(x, language="en", beam_size=5); hyp = norm(" ".join(q.text for q in seg)); e = ed(ref, hyp); E += e; N += len(ref)
        if e: out.append(f"    REF {' '.join(ref)}\n    HYP {' '.join(hyp)}")
    print(f"{os.path.basename(p)}: phone WER {100*E/N:.1f}% ({E}/{N})"); print("\n".join(out))
