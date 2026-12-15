import sys, json, subprocess, glob, os, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=r"D:\3d shorts\_temp\whisper_models")
out = {}
for f in sorted(glob.glob(r"D:\3d shorts\elevator\vo_takes\raw_*.mp3")):
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    segs, _ = m.transcribe(a, word_timestamps=True, beam_size=5)
    words = [{"w": w.word.strip(), "s": round(w.start,2), "e": round(w.end,2)} for s in segs for w in s.words]
    n = os.path.basename(f); out[n] = {"dur": round(len(a)/16000,2), "words": words}
    print(f"{n} {len(a)/16000:5.2f}s | " + " ".join(f'{x["w"]}@{x["s"]}' for x in words))
json.dump(out, open(r"D:\3d shorts\elevator\vo_takes\takes_words.json","w",encoding="utf-8"), indent=1)
