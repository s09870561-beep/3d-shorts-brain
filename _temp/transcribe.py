import sys, json, subprocess, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
from faster_whisper import WhisperModel
raw = subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"], capture_output=True).stdout
audio = np.frombuffer(raw, np.float32)
m = WhisperModel("small.en", device="cpu", compute_type="int8", download_root=r"D:\3d shorts\_temp\whisper_models")
segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5)
words = [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for s in segs for w in s.words]
json.dump(words, open(sys.argv[2], "w", encoding="utf-8"), indent=0)
print(" ".join(f'{x["w"]}@{x["s"]}' for x in words))
