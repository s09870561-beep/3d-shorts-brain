import sys, json, subprocess, numpy as np, re, glob, os
sys.stdout.reconfigure(encoding="utf-8")
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=r"D:\3d shorts\_temp\whisper_models")
REF = {1: "fifty-seven people escaped through this hole. here's how.",
       2: "it's nineteen sixty-four. your family is trapped behind the berlin wall. so you go west and start digging back. you break into an empty bakery and dig straight down through the basement floor. but berlin is built on sand. your tunnel caves in. so you brace every meter with wooden boards and go deeper. nine meters down. too deep for the guards to hear you. now you crawl. on your stomach. in the dark. every bucket of sand dragged back by hand. for months you dig. a hundred and forty-five meters. under the death strip. under the guards' boots. until you come up in east berlin inside a backyard outhouse. october third nineteen sixty-four. people step into that outhouse climb down into the dark and crawl to freedom. fifty-seven of them. your family too.",
       3: "on the second night the soldiers find it. but it's too late. that's why they call it tunnel fifty-seven."}
NUM = {"57": "fifty seven", "1964": "nineteen sixty four", "145": "a hundred and forty five", "3rd": "third", "9": "nine"}
def norm(s):
    s = s.lower().replace("-", " ")
    for k, v in NUM.items(): s = re.sub(rf"\b{k}\b", v, s)
    return re.findall(r"[a-z']+", s)
def wer(ref, hyp):
    r, h = norm(ref), norm(hyp); d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1])); prev, d[j] = d[j], cur
    return d[len(h)] / len(r)
for f in sorted(glob.glob(r"D:\3d shorts\audio\takes\*.mp3")):
    part = int(os.path.basename(f)[4])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    segs, _ = m.transcribe(a, beam_size=5); txt = " ".join(s.text for s in segs)
    fr = a[: len(a) // 320 * 320].reshape(-1, 320); rms = np.sqrt((fr ** 2).mean(1)) + 1e-9
    voiced = rms > 0.02; speech_s = voiced.sum() * 0.02
    db = 20 * np.log10(rms[voiced]); dyn = np.percentile(db, 95) - np.percentile(db, 10)
    # pitch variation via autocorrelation on voiced frames
    f0 = []
    blk = a[: len(a) // 640 * 640].reshape(-1, 640)
    for b in blk:
        if np.sqrt((b ** 2).mean()) < 0.03: continue
        c = np.correlate(b, b, "full")[640:]; lo, hi = 16000 // 300, 16000 // 70
        k = lo + np.argmax(c[lo:hi]); 
        if c[k] > 0.3 * c[0]: f0.append(16000 / k)
    f0 = np.array(f0); semis = 12 * np.log2(f0 / np.median(f0)) if len(f0) else np.array([0])
    clip = (np.abs(a) > 0.98).sum()
    print(f"{os.path.basename(f)}  WER={wer(REF[part], txt):.3f}  speech={speech_s:.1f}s  dyn={dyn:.1f}dB  pitchSD={semis.std():.2f}st  clip={clip}")
    print("   ", txt.strip()[:400])
