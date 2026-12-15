"""Build basement_vo.wav: edge trim -> pause tightening -> rubberband tempo -> stitch -> vocal chain -> 2-pass loudnorm.
Usage: python -I build_vo.py [target_speech_seconds] [out_wav] [max_tempo]
"""
import json, re, subprocess, sys
import numpy as np, soundfile as sf

ROOT = r"D:/3d shorts/_temp/basement_vo"
SR = 48000
TARGET = float(sys.argv[1]) if len(sys.argv) > 1 else 67.8
OUT = sys.argv[2] if len(sys.argv) > 2 else r"D:/3d shorts/basement/basement_vo.wav"
MAX_TEMPO = float(sys.argv[3]) if len(sys.argv) > 3 else 9.0
GAPS = [0.25, 0.25, 0.30, 0.25, 0.30]          # beats after chunks 01..05
TEMPO05 = 1.00                                  # radon twist stays natural
# post-tempo pause targets (s) after specific words; else by punctuation
OVERRIDE = {("01", "pit"): 0.25, ("02", "force"): 0.30, ("04", "noon"): 0.35,
            ("05", "mistake"): 0.30, ("05", "smell"): 0.25, ("05", "cancer"): 0.40,
            ("06", "house"): 0.25, ("06", "lid"): 0.30}
PUNCT = {".": 0.16, "!": 0.16, "?": 0.16, ",": 0.10}
DEFAULT = 0.08
THR_INT, THR_EDGE = -42.0, -52.0               # dBFS
HOP = 0.005


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def decode(i):
    tmp = f"{ROOT}/work/{i}_48k.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", f"{ROOT}/raw/{i}.mp3", "-af", "aresample=48000:filter_size=64:phase_shift=10:cutoff=0.97",
         "-ac", "1", "-c:a", "pcm_f32le", tmp])
    return sf.read(tmp)[0]


def env_db(x):
    n = int(HOP * SR)
    frames = len(x) // n
    r = np.sqrt(np.mean(x[: frames * n].reshape(frames, n) ** 2, axis=1) + 1e-12)
    # 30 ms smoothing
    k = np.ones(6) / 6
    return 20 * np.log10(np.convolve(r, k, mode="same") + 1e-12)


def quiet_runs(db, thr, min_len):
    q = db < thr
    runs, s = [], None
    for idx, v in enumerate(np.append(q, False)):
        if v and s is None:
            s = idx
        elif not v and s is not None:
            if (idx - s) * HOP >= min_len:
                runs.append((s * HOP, idx * HOP))
            s = None
    return runs


def words(i):
    d = json.load(open(f"{ROOT}/chk/{i}.json", encoding="utf-8"))
    return [w for s in d["segments"] for w in s["words"]]


def tighten(i, x, tempo):
    db = env_db(x)
    loud = np.where(db >= THR_EDGE)[0]
    t0 = max(0.0, loud[0] * HOP - 0.03)
    t1 = min(len(x) / SR, loud[-1] * HOP + 0.10)   # keep breath / release tail
    ws = words(i)
    keep, cur, log = [], t0, []
    for a, b in quiet_runs(db, THR_INT, 0.12):
        if a <= t0 + 0.05 or b >= t1 - 0.05:
            continue
        mid = (a + b) / 2   # pause belongs to the last word that starts before its middle
        cand = [w for w in ws if w["start"] < mid]
        prev = cand[-1] if cand else ws[0]
        tok = prev["word"].strip()
        bare = re.sub(r"[^\w']", "", tok).lower()
        tgt = OVERRIDE.get((i, bare), PUNCT.get(tok[-1], DEFAULT) if tok else DEFAULT)
        want = min(b - a, tgt * tempo)               # pre-stretch length, never lengthen
        cut = (b - a) - want
        if cut > 0.01:
            keep.append((cur, a + want / 2))
            cur = b - want / 2
            log.append(f"{tok}:{b-a:.2f}->{want/tempo:.2f}")
    keep.append((cur, t1))
    fade = int(0.005 * SR)
    out = []
    for s, e in keep:
        seg = x[int(s * SR): int(e * SR)].copy()
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
        out.append(seg)
    return np.concatenate(out), log


def stretch(i, y, tempo):
    a, b = f"{ROOT}/work/{i}_tight.wav", f"{ROOT}/work/{i}_tempo.wav"
    sf.write(a, y, SR, subtype="FLOAT")
    if abs(tempo - 1) < 1e-3:
        return y
    run(["ffmpeg", "-y", "-v", "error", "-i", a, "-af",
         f"rubberband=tempo={tempo:.4f}:pitch=1:formant=preserved:pitchq=quality:transients=mixed:window=standard",
         "-c:a", "pcm_f32le", b])
    return sf.read(b)[0]


import os
os.makedirs(f"{ROOT}/work", exist_ok=True)
ids = [f"0{k}" for k in range(1, 7)]
raw = {i: decode(i) for i in ids}

# iterate: pause targets depend on tempo, tempo depends on tightened length
tempo = {i: 1.10 for i in ids}
tempo["05"] = TEMPO05
for _ in range(4):
    tight = {i: tighten(i, raw[i], tempo[i]) for i in ids}
    L = {i: len(tight[i][0]) / SR for i in ids}
    budget = TARGET - sum(GAPS) - L["05"] / TEMPO05
    t = min(MAX_TEMPO, sum(L[i] for i in ids if i != "05") / budget)
    for i in ids:
        if i != "05":
            tempo[i] = t

parts = []
for k, i in enumerate(ids):
    y = stretch(i, tight[i][0], tempo[i])
    print(f"{i}: raw {len(raw[i])/SR:6.2f}s  tight {L[i]:6.2f}s  tempo {tempo[i]:.3f}  final {len(y)/SR:6.2f}s  | " +
          ", ".join(tight[i][1]))
    parts.append(y)
    if k < 5:
        parts.append(np.zeros(int(GAPS[k] * SR)))
mix = np.concatenate(parts)
dry = f"{ROOT}/work/stitched_dry.wav"
sf.write(dry, mix, SR, subtype="FLOAT")
print(f"stitched: {len(mix)/SR:.3f}s")

CHAIN = ("highpass=f=90:poles=2,"
         "equalizer=f=180:t=q:w=0.9:g=1.5,"
         "adynamicequalizer=dfrequency=6000:dqfactor=2.5:tfrequency=6000:tqfactor=2.5:"
         "threshold=0.03:ratio=3:attack=1:release=60:makeup=0:range=4:mode=cutabove:tftype=bell,"
         "acompressor=threshold=-22dB:ratio=3:attack=8:release=120:knee=4:makeup=1")
p1 = run(["ffmpeg", "-hide_banner", "-i", dry, "-af",
          CHAIN + ",loudnorm=I=-15.5:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"]).stderr
m = json.loads(p1[p1.rfind("{"): p1.rfind("}") + 1])
ln = (f"loudnorm=I=-15.5:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
r = run(["ffmpeg", "-y", "-v", "error", "-i", dry, "-af", CHAIN + "," + ln + ",aresample=48000:filter_size=64:phase_shift=10:cutoff=0.97",
         "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", OUT])
print(r.stderr.strip() or f"wrote {OUT}")
chk = run(["ffmpeg", "-hide_banner", "-nostats", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
summ = chk[chk.rfind("Summary:"):]
print(re.sub(r"\n\s*\n", "\n", summ))
