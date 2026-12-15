"""2.733 s cold-open sound: hook VO + impact + tension + whoosh into the main film."""
import sys, os, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from synth import *
from synth import _norm
HOOK = 82 / 30.0
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", r"D:\3d shorts\audio\VO_hook_v2.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64)
T = Track(HOOK)
T.add(0.0, stereo(vo), 1.0)
T.add(0.0, sub_boom(2.0), db(-8))
T.add(0.0, stereo(heartbeat(96, HOOK)), db(-17))
T.add(0.25, crawl_drag(1.6, 3), db(-20))
T.add(HOOK - 1.1, riser(1.1), db(-15))
T.add(HOOK - 0.45, whoosh(0.5, True, -0.5, 0.5), db(-11))
buf = T.buf
fade = int(0.01 * SR); buf[:fade] *= np.linspace(0, 1, fade)[:, None]
write_wav(r"D:\3d shorts\audio\mix\hook_mix.wav", buf / max(1.0, np.max(np.abs(buf)) / 0.95))
print("hook mix", round(HOOK, 3), "s")
