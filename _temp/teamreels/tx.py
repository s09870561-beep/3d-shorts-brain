import sys, os
os.environ["HF_HUB_OFFLINE"]="1"
from faster_whisper import WhisperModel
m = WhisperModel("medium", download_root="_temp/whisper_models", device="cpu", compute_type="int8")
for n in sys.argv[1:]:
    segs, _ = m.transcribe(f"_temp/teamreels/{n}.wav", word_timestamps=True, language="en")
    words = [w for s in segs for w in s.words]
    with open(f"_temp/teamreels/{n}.txt", "w", encoding="utf-8") as f:
        f.write(" ".join(f"[{w.start:.1f}]{w.word.strip()}" for w in words))
    print("done", n, len(words), flush=True)
