"""Cave VO master: tighten pauses, one gentle rubberband tempo pass, 75 Hz HPF + light polish,
loudness -15.5 LUFS, 48 kHz / 24-bit, exact 0.40 s loop tail after "home."
usage: python build_vo.py [target_end_of_home_s]   (0 = pause-only ALT, no tempo change)"""
import json, re, subprocess, sys, math, os
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "raw_48k.wav")
WHI = os.path.join(HERE, "raw_whisper.json")
MODE = sys.argv[1] if len(sys.argv) > 1 else "natural"         # natural = 1.00x, zero time/pitch stretch (v2, locked direction)
TARGET_END = 0.0 if MODE == "natural" else float(MODE)
OUT = r"D:/3d shorts/cave/cave_vo.wav"
SR, FPS, TAIL = 48000, 30, 0.40
P_SENT, P_CLAUSE, P_BIG, P_OUTIN = 0.27, 0.24, 0.40, 0.38    # output-time pause lengths (v2 brief)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def env_db(x, hop=0.005):
    n = int(hop * SR); fr = len(x) // n
    rms = np.sqrt(np.mean(x[:fr * n].reshape(fr, n) ** 2, 1) + 1e-12)
    return 20 * np.log10(np.convolve(rms, np.ones(4) / 4, "same") + 1e-12), hop


def silences(x, thr=-45, min_len=0.12):
    db, hop = env_db(x)
    q, out, s = np.append(db < thr, False), [], None
    for i, v in enumerate(q):
        if v and s is None: s = i
        elif not v and s is not None:
            if (i - s) * hop >= min_len: out.append((s * hop, i * hop))
            s = None
    return out


x, sr = sf.read(SRC); assert sr == SR
W = [w for s in json.load(open(WHI, encoding="utf-8"))["segments"] for w in s["words"]]
db, hop = env_db(x)
loud = np.where(db >= -50)[0]
t0, t_end = max(0.0, loud[0] * hop - 0.03), loud[-1] * hop + 0.02   # t_end = acoustic end of "home."

gaps = []                                           # (a, b, target_out, label)
for a, b in silences(x):
    if a <= t0 + 0.05 or b >= t_end - 0.02 or b - a <= 0.30:
        continue
    prev = max((w for w in W if w["end"] <= a + 0.20), key=lambda w: w["end"])
    nxt = min((w for w in W if w["start"] >= b - 0.20), key=lambda w: w["start"])
    pw, nw = prev["word"].strip(), nxt["word"].strip()
    if nw.lower().startswith("big") or pw.lower().startswith("mistake"):
        want = P_BIG
    elif nw.lower().startswith(("outside", "inside")):
        want = P_OUTIN
    elif pw.endswith((".", "!", "?")):
        want = P_SENT
    else:
        want = P_CLAUSE
    gaps.append((a, b, want, f"'{pw}' | '{nw}'"))

speech = (t_end - t0) - sum(b - a for a, b, _, _ in gaps)       # everything that is not a long gap
pause_out = sum(g[2] for g in gaps)
r = 1.0 if TARGET_END <= 0 else speech / (TARGET_END - t0 * 0 - pause_out)
print(f"raw file {len(x)/SR:.3f}s | speech {t0:.2f}-{t_end:.3f}s | long gaps {len(gaps)} total {sum(b-a for a,b,_,_ in gaps):.2f}s"
      f" -> {pause_out:.2f}s | tempo r={r:.4f}")

# 1) cut gaps to want*r (so they come out at `want` after the tempo pass)
keep, cur = [], t0
for a, b, want, lab in gaps:
    w = want * r
    keep.append((cur, a + w / 2)); cur = b - w / 2
keep.append((cur, t_end))
f = int(0.006 * SR)
segs = []
for s, e in keep:
    seg = x[int(s * SR):int(e * SR)].copy()
    seg[:f] *= np.linspace(0, 1, f) ** 0.5; seg[-f:] *= np.linspace(1, 0, f) ** 0.5
    segs.append(seg)
y = np.concatenate(segs)
os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
tight = os.path.join(HERE, "work", "tight.wav"); sf.write(tight, y, SR, subtype="FLOAT")

# 2) tempo + polish chain (float), then measure loudness for a single linear gain
RB = (f"rubberband=tempo={r:.5f}:pitch=1:transients=mixed:detector=compound:phase=laminar:window=standard:"
      f"formant=preserved:pitchq=quality:channels=together,") if abs(r - 1) > 1e-4 else ""
POLISH = ("highpass=f=75:poles=2,highpass=f=75:poles=2,"              # 24 dB/oct clean low cut
          "equalizer=f=240:t=q:w=1.1:g=-1.8,"                          # de-mud
          "equalizer=f=3400:t=q:w=1.0:g=1.5,"                          # presence
          "highshelf=f=9500:g=1.0,"                                    # air
          "deesser=i=0.25:m=0.5:f=0.5:s=o,"
          "acompressor=threshold=0.08:ratio=2.5:attack=12:release=140:knee=4:makeup=1")
proc = os.path.join(HERE, "work", "proc.wav")
e = run(["ffmpeg", "-y", "-v", "error", "-i", tight, "-af", RB + POLISH, "-c:a", "pcm_f32le", proc]).stderr
assert not e.strip(), e
z, _ = sf.read(proc)

# 3) loudness: BS.1770 via ffmpeg, linear gain to -15.5 LUFS, true-peak guard
m = run(["ffmpeg", "-hide_banner", "-nostats", "-i", proc, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", m)[-1])
import scipy.signal as ss
from scipy.ndimage import minimum_filter1d, uniform_filter1d


def limiter(v, ceil_db=-1.6, look=0.003, rel=0.06):
    """4x-oversampled lookahead peak limiter, 1 ms control rate, one-pole release."""
    up = np.abs(ss.resample_poly(v, 4, 1)).reshape(-1, 4).max(1)[:len(v)]
    graw = np.minimum(1.0, 10 ** (ceil_db / 20) / np.maximum(up, 1e-9))
    L = int(look * SR); gm = minimum_filter1d(graw, 2 * L + 1)
    B = 48; nb = math.ceil(len(gm) / B); gb = np.pad(gm, (0, nb * B - len(gm)), constant_values=1).reshape(nb, B).min(1)
    k = math.exp(-1e-3 / rel); s = 1.0; out = np.empty(nb)
    for i, t in enumerate(gb):
        s = t if t < s else t + (s - t) * k; out[i] = s
    g = np.minimum(np.repeat(out, B)[:len(v)], gm)
    g = uniform_filter1d(g, L)
    return v * g, 20 * np.log10(g.min())


def lufs_ff(path):
    m = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", m)[-1])


g, chk = -15.5 - I, os.path.join(HERE, "work", "lim.wav")
for it in range(6):
    zl, gr = limiter(z * 10 ** (g / 20)); sf.write(chk, zl, SR, subtype="FLOAT"); I2, TP2 = lufs_ff(chk)
    print(f"  limiter iter {it}: gain {g:+.2f} dB -> {I2:.2f} LUFS, TP {TP2:.2f} dBTP, max GR {gr:.2f} dB")
    if abs(I2 + 15.5) < 0.05 and TP2 <= -1.0: break
    g += -15.5 - I2
z = zl

# 4) end of "home." in output, exact 0.40 s tail, N frames
dbz, hz = env_db(z)
end_home = (np.where(dbz >= -50)[0][-1] + 1) * hz
N = math.ceil(round((end_home + TAIL) * FPS, 6))
total = N / FPS
z = z[:int(round(min(len(z) / SR, end_home + 0.04) * SR))].copy()
fo = int(0.04 * SR); z[-fo:] *= np.linspace(1, 0, fo)       # fade lies under -50 dB decay of "home."
z = np.concatenate([z, np.zeros(int(round(total * SR)) - len(z))])
sf.write(OUT, z, SR, subtype="PCM_24")

c = run(["ffmpeg", "-hide_banner", "-nostats", "-i", OUT, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
s = c[c.rfind("Summary:"):]
print(f"wrote {OUT}")
print(f"end of 'home.' {end_home:.3f}s -> N = ceil(({end_home:.3f}+0.40)*30) = {N} frames = {total:.4f}s "
      f"(file {len(z)/SR:.4f}s) | sample peak {20*np.log10(np.abs(z).max()):.2f} dBFS | clipped samples {int((np.abs(z)>=1).sum())}")
print(" | ".join(re.findall(r"(I:\s+\S+ LUFS|LRA:\s+\S+ LU|Peak:\s+\S+ dBFS)", s)))
for a, b, want, lab in gaps:
    print(f"  gap {a:6.2f}s {b-a:.2f} -> {want:.2f}  {lab}")
json.dump({"r": r, "end_home": end_home, "N": N, "t0": t0}, open(os.path.join(HERE, "work", "master_meta_main.json"), "w"))
