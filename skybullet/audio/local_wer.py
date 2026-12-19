import sys, subprocess, numpy as np, re, os
os.environ["HF_HUB_OFFLINE"] = "1"
from faster_whisper import WhisperModel
M = WhisperModel(r"D:\3d shorts\_temp\whisper_models\models--Systran--faster-whisper-small.en\snapshots\d1d751a5f8271d482d14ca55d9e2deeebbae577f", device="cpu", compute_type="int8")
def tx(path, a, b, phone=True):
    af = ["-af", f"atrim={(a-1)/30}:{(b-1)/30},highpass=f=300,lowpass=f=7000" if phone else f"atrim={(a-1)/30}:{(b-1)/30}"]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, *af, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    seg, _ = M.transcribe(x, language="en", beam_size=5); return " ".join(s.text.strip() for s in seg)
W = [(1, 150), (150, 256), (256, 372), (372, 483), (483, 611), (611, 746), (746, 870), (870, 973), (973, 1122), (1122, 1201)]
for p in sys.argv[1:]:
    print("==", os.path.basename(p))
    for a, b in W: print(f"  {a:3d}-{b:3d}: {tx(p, a, b)}")
