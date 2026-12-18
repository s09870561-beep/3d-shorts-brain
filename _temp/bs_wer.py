import sys, subprocess, numpy as np, re, os
os.environ["HF_HUB_OFFLINE"] = "1"
from faster_whisper import WhisperModel
M = WhisperModel(r"D:\3d shorts\_temp\whisper_models\models--Systran--faster-whisper-small.en\snapshots\d1d751a5f8271d482d14ca55d9e2deeebbae577f", device="cpu", compute_type="int8")
ref = re.findall(r"[a-z']+", open(r"D:\3d shorts\beesting\vo_clean.txt", encoding="utf8").read().lower())
def words(path, phone):
    af = ["-af", "highpass=f=300,lowpass=f=7000"] if phone else []
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, *af, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    seg, _ = M.transcribe(x, language="en", beam_size=5)
    return re.findall(r"[a-z']+", " ".join(s.text for s in seg).lower())
def wer(h):
    d = np.arange(len(h) + 1)
    for i, r in enumerate(ref, 1):
        nd = np.empty_like(d); nd[0] = i
        for j, w in enumerate(h, 1): nd[j] = min(d[j] + 1, nd[j - 1] + 1, d[j - 1] + (r != w))
        d = nd
    return d[-1] / len(ref)
for p, ph in ((r"D:\3d shorts\beesting\beesting_vo_LOCKED.wav", True), (r"D:\3d shorts\beesting\audio\beesting_mix_v1.wav", True)):
    h = words(p, ph); print(os.path.basename(p), "phone" if ph else "", "WER", round(wer(h), 3)); print("  ", " ".join(h))
