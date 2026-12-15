"""Tighten the locked meteor VO for Shorts pacing: shorten the pauses at punctuation (cut in true silence),
optional pitch-preserving tempo-up (ffmpeg rubberband), re-master to -15.5 LUFS / TP -1.5, remap timestamps.
The locked file is only read, never written.
usage: python -I tighten.py <tempo> <out.wav>      e.g. 1.10 ../VO_LISTEN/tight/T2_x110.wav"""
import sys, json, re, math, subprocess, hashlib, os, copy
import numpy as np, soundfile as sf, scipy.signal as ss
from scipy.ndimage import uniform_filter1d, minimum_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "meteor_vo_LOCKED.wav"); TS = os.path.join(ROOT, "meteor_timestamps.json")
TEMPO = float(sys.argv[1]); OUT = os.path.abspath(sys.argv[2]); SR, FPS, TAIL = 48000, 30, .25
# pause targets (seconds of silence kept, measured before tempo)
SENT, COMMA, DRAMA = .15, .07, .26
DRAMA_AFTER = {"then,", "nothing.", "sound.", "kids?", "seconds."}   # the story's held breaths

x, sr = sf.read(SRC); assert sr == SR and x.ndim == 1
D = json.load(open(TS)); W = D["words"]
env = np.sqrt(np.maximum(uniform_filter1d(x * x, int(.010 * SR)), 1e-14)); db = 20 * np.log10(env)
quiet = db < np.percentile(db, 98) - 42
d = np.flatnonzero(np.diff(np.r_[0, quiet.astype(int), 0]))
runs = [(a / SR, b / SR) for a, b in zip(d[::2], d[1::2]) if b - a > .06 * SR]

# one cut per punctuation gap: find the silence run between word i end and word i+1 start
cuts, rep = [], []
for i in range(len(W) - 1):
    w = W[i]["word"]
    if not re.search(r"[.,?!]$", w): continue
    tg = DRAMA if w in DRAMA_AFTER else (COMMA if w.endswith(",") else SENT)
    e, s = W[i]["end"], W[i + 1]["start"]
    c = [r for r in runs if r[1] > e - .15 and r[0] < s + .15]
    if not c: rep.append((w, 0, "no silence")); continue
    a, b = max(c, key=lambda r: r[1] - r[0])
    if b - a <= tg + .02: rep.append((w, round(b - a, 2), "kept")); continue
    c0, c1 = a + tg * .5, b - tg * .5          # keep half the target on each side, drop the middle
    cuts.append((c0, c1)); rep.append((w, round(b - a, 2), tg))

# assemble with 10 ms equal-power crossfades inside silence
X = int(.010 * SR); fw = np.sin(np.linspace(0, np.pi / 2, X)) ** 2
y, cur, worst = None, 0, -200
for c0, c1 in cuts:
    i0, i1 = int(c0 * SR), int(c1 * SR)
    worst = max(worst, *(20 * np.log10(np.sqrt(np.mean(x[k - X:k + X] ** 2)) + 1e-12) for k in (i0, i1)))
    seg = x[cur:i0 + X]
    if y is None: y = seg.copy()
    else: y[-X:] = y[-X:] * (1 - fw) + seg[:X] * fw; y = np.concatenate([y, seg[X:]])
    cur = i1
seg = x[cur:]; y[-X:] = y[-X:] * (1 - fw) + seg[:X] * fw; y = np.concatenate([y, seg[X:]])

def tmap(t):  # old time -> new time (before tempo)
    sh = 0.
    for c0, c1 in cuts:
        if t >= c1: sh += c1 - c0
        elif t > c0: sh += t - c0
    return t - sh

# tempo (pitch preserved)
TMP = OUT[:-4] + "_tmp.wav"; TMP2 = OUT[:-4] + "_tmp2.wav"; sf.write(TMP, y, SR, subtype="FLOAT")
# STRETCH env: wsola (ffmpeg atempo, no phase smearing - default), rbspeech (rubberband speech preset = CLI -c 6),
# hybrid (VARI varispeed, e.g. 1.03 = +0.5 semitone, rest by wsola), rbold (first T1-T4 setting, user heard it as robotic)
METHOD = os.environ.get("STRETCH", "wsola"); VARI = float(os.environ.get("VARI", "1.03"))
AF = {"wsola": f"atempo={TEMPO}",
      "rbspeech": f"rubberband=tempo={TEMPO}:transients=smooth:phase=independent:window=short:formant=shifted:pitchq=quality",
      "hybrid": f"asetrate={SR*VARI:.0f},aresample={SR}:filter_size=64:cutoff=0.97,atempo={TEMPO/VARI:.5f}",
      "rbold": f"rubberband=tempo={TEMPO}:pitch=1:transients=mixed:detector=compound:phase=laminar:window=standard:smoothing=off:formant=preserved:pitchq=quality:channels=together"}[METHOD]
if abs(TEMPO - 1) > 1e-4:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", TMP, "-af", AF, "-ar", str(SR), "-c:a", "pcm_f32le", TMP2], check=True)
    y, _ = sf.read(TMP2); os.remove(TMP2)
T = lambda t: tmap(t) / TEMPO

end = T(D["speech_end_s"]); k = int(.002 * SR); y[:k] *= np.linspace(0, 1, k)
N = round((end + TAIL) * FPS); L = N * SR // FPS; y = np.concatenate([y[:int((end + .05) * SR)], np.zeros(L)])[:L]
k = int(.04 * SR); e0 = int((end + .05) * SR); y[e0 - k:e0] *= .5 + .5 * np.cos(np.linspace(0, np.pi, k))

def lufs(p):
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    s = m[m.rfind("Summary:"):]; q = lambda r: float(re.findall(r, s)[-1])
    return q(r"I:\s+(-?[\d.]+) LUFS"), q(r"Peak:\s+(-?[\d.]+) dBFS"), q(r"LRA:\s+(-?[\d.]+) LU")
def lim(v, c=-1.5, look=.003, rel=.06):
    up = np.abs(ss.resample_poly(v, 4, 1)).reshape(-1, 4).max(1); gr = np.minimum(1, 10 ** (c / 20) / np.maximum(up, 1e-9))
    l = int(look * SR); gm = minimum_filter1d(gr, 2 * l + 1); B = 48; nb = math.ceil(len(gm) / B)
    gb = np.pad(gm, (0, nb * B - len(gm)), constant_values=1).reshape(nb, B).min(1); kk = math.exp(-1e-3 / rel); s = 1.; o = np.empty(nb)
    for i, u in enumerate(gb): s = u if u < s else u + (s - u) * kk; o[i] = s
    g = uniform_filter1d(np.minimum(np.repeat(o, B)[:len(v)], gm), l); return v * g, 20 * np.log10(g)
sf.write(TMP, y, SR, subtype="FLOAT"); gain = -15.5 - lufs(TMP)[0]
for _ in range(10):
    z, gr = lim(y * 10 ** (gain / 20)); sf.write(TMP, z, SR, subtype="FLOAT"); I, TP, _l = lufs(TMP)
    if abs(I + 15.5) < .06: break
    gain += -15.5 - I
os.remove(TMP); rng = np.random.default_rng(1); z = z + (rng.random(L) - rng.random(L)) / 2 ** 23
sf.write(OUT, z, SR, subtype="PCM_24"); I, TP, LRA = lufs(OUT)

# remapped timestamps (same alignment, moved through the cut map and tempo)
fr = lambda t: math.floor(t * FPS) + 1
J = copy.deepcopy(D); J.update(audio=OUT, audio_sha256=hashlib.sha256(open(OUT, "rb").read()).hexdigest(), N=N,
    duration_s=round(N / FPS, 4), speech_end_s=round(end, 3), speech_end_frame=fr(end), tempo=TEMPO,
    loudness=dict(I_LUFS=I, TP_dBTP=TP, LRA_LU=LRA),
    method=D["method"] + f"; then tighten.py: punctuation pauses cut to {SENT}/{COMMA}/{DRAMA}s (sentence/comma/drama), tempo x{TEMPO} {METHOD} ({AF}), times remapped")
for w in J["words"]:
    w["start"], w["end"] = round(T(w["start"]), 3), round(T(w["end"]), 3); w["frame_start"], w["frame_end"] = fr(w["start"]), fr(w["end"])
for s in J.get("silences", []):
    s["start"], s["end"] = round(T(s["start"]), 3), round(T(s["end"]), 3); s["frame_start"], s["frame_end"] = fr(s["start"]), fr(s["end"])
for c in J.get("impact_cues", []): c["t"] = round(T(c["t"]), 3); c["frame"] = fr(c["t"])
for b in J.get("beats", []):
    for key in ("frame_start", "frame_end", "speech_end_frame"):
        if key in b: b[key] = fr(T((b[key] - 1) / FPS)) if key != "frame_end" else None
bs = J.get("beats", [])
for i, b in enumerate(bs):
    b["frame_end"] = bs[i + 1]["frame_start"] - 1 if i + 1 < len(bs) else N
json.dump(J, open(OUT[:-4] + "_timestamps.json", "w"), indent=1)
w = J["words"]; wps = len(w) / (w[-1]["end"] - w[0]["start"])
print(f"{os.path.basename(OUT)}: N={N} {N/FPS:.2f}s  {wps:.2f} words/s  cut {sum(b-a for a,b in cuts):.2f}s in {len(cuts)} pauses  "
      f"I {I} TP {TP} LRA {LRA} join<= {worst:.0f}dB lim {gr.min():.1f}dB")
if "-v" in sys.argv: print(rep)
