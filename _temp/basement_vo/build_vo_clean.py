"""Light-touch master from a single take: edge trim, cap long pauses, 80 Hz HPF, 2-pass linear loudnorm. No stretching."""
import json, re, subprocess, os
import numpy as np, soundfile as sf

SRC = r"D:/3d shorts/basement/vo_takesraw_full.mp3"
OUT = r"D:/3d shorts/basement/basement_vo.wav"
WORK = r"D:/3d shorts/_temp/basement_vo/work_clean"
SR = 48000
LONG, CAP = 0.45, 0.22
SPECIAL = [(62.10, 62.70, 0.30)]          # pause after "lung cancer." -> exactly 0.30 s
os.makedirs(WORK, exist_ok=True)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


dec = f"{WORK}/src_48k.wav"
r = run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-af", "aresample=48000:filter_size=64:phase_shift=10:cutoff=0.97",
         "-ac", "1", "-c:a", "pcm_f32le", dec])
assert not r.stderr.strip(), r.stderr
x, _ = sf.read(dec)

HOP = 0.005
n = int(HOP * SR)
fr = len(x) // n
db = 20 * np.log10(np.convolve(np.sqrt(np.mean(x[:fr * n].reshape(fr, n) ** 2, 1) + 1e-12), np.ones(6) / 6, "same") + 1e-12)


def runs(thr, min_len):
    q, out, s = np.append(db < thr, False), [], None
    for i, v in enumerate(q):
        if v and s is None: s = i
        elif not v and s is not None:
            if (i - s) * HOP >= min_len: out.append((s * HOP, i * HOP))
            s = None
    return out

loud = np.where(db >= -55)[0]                      # gentle edge gate keeps breaths
t0, t1 = max(0, loud[0] * HOP - 0.04), min(len(x) / SR, loud[-1] * HOP + 0.12)
keep, cur, log = [], t0, []
for a, b in runs(-42, 0.2):
    if a <= t0 + 0.05 or b >= t1 - 0.05:
        continue
    d = b - a
    want = next((t for lo, hi, t in SPECIAL if a >= lo and a <= hi), CAP if d > LONG else None)
    if want is None or d - want < 0.01:
        continue
    keep.append((cur, a + want / 2)); cur = b - want / 2
    log.append(f"{a:6.2f}s {d:.2f}->{want:.2f}")
keep.append((cur, t1))
f = int(0.008 * SR)
segs = []
for s, e in keep:
    seg = x[int(s * SR):int(e * SR)].copy()
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    segs.append(seg)
y = np.concatenate(segs)
dry = f"{WORK}/dry.wav"
sf.write(dry, y, SR, subtype="FLOAT")
print(f"trim start {t0:.2f}s / end {len(x)/SR - t1:.2f}s | pauses changed: {len(log)}")
print("  " + "\n  ".join(log))
print(f"source {len(x)/SR:.3f}s -> edited {len(y)/SR:.3f}s")

HPF = "highpass=f=80:poles=2"
p = run(["ffmpeg", "-hide_banner", "-i", dry, "-af", HPF + ",loudnorm=I=-15.5:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr
m = json.loads(p[p.rfind("{"):p.rfind("}") + 1])
ln = (f"loudnorm=I=-15.5:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true:print_format=json")
r = run(["ffmpeg", "-y", "-hide_banner", "-i", dry, "-af", HPF + "," + ln + ",aresample=48000:filter_size=64:phase_shift=10:cutoff=0.97",
         "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", OUT]).stderr
m2 = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
print("input:", m["input_i"], "LUFS", m["input_tp"], "dBTP | normalization_type:", m2["normalization_type"])
c = run(["ffmpeg", "-hide_banner", "-nostats", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
s = c[c.rfind("Summary:"):]
print(" | ".join(re.findall(r"(I:\s+\S+ LUFS|LRA:\s+\S+ LU|Peak:\s+\S+ dBFS)", s)))
