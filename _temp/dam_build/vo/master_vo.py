"""Dam VO master (Gate 1): ElevenLabs Lawrence v4 -> D:/3d shorts/dam/dam_vo.wav
Light head/tail silence trim ONLY, 1.00x (zero time-stretch / pitch-shift), 40 Hz rumble HPF,
linear gain + 4x-oversampled lookahead true-peak limiter -> -15.5 LUFS integrated, TP <= -1.0 dBTP.
48 kHz / 24-bit mono. File length = N/30 s exactly, N = round(duration*30)."""
import re, subprocess, math, os, json, hashlib
import numpy as np, soundfile as sf, scipy.signal as ss
from scipy.ndimage import minimum_filter1d, uniform_filter1d

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_MP3 = r"D:/3d shorts/dam/ElevenLabs_2026-12-02T17_37_33_Lawrence - Bright and Informative_pvc_s51_sim75_v4.mp3"
SRC = os.path.join(HERE, "raw_48k.wav")
OUT = r"D:/3d shorts/dam/dam_vo.wav"
SR, FPS, HEAD, TAIL = 48000, 30, 0.05, 0.40


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def lufs(path):
    m = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    s = m[m.rfind("Summary:"):]
    g = lambda p: float(re.findall(p, s)[-1])
    return g(r"I:\s+(-?[\d.]+) LUFS"), g(r"Peak:\s+(-?[\d.]+) dBFS"), g(r"LRA:\s+(-?[\d.]+) LU")


def env_db(x, hop=0.005):
    n = int(hop * SR); fr = len(x) // n
    rms = np.sqrt(np.mean(x[:fr * n].reshape(fr, n) ** 2, 1) + 1e-12)
    return 20 * np.log10(np.convolve(rms, np.ones(4) / 4, "same") + 1e-12), hop


def limiter(v, ceil_db=-1.5, look=0.003, rel=0.06):
    up = np.abs(ss.resample_poly(v, 4, 1)).reshape(-1, 4).max(1)[:len(v)]
    graw = np.minimum(1.0, 10 ** (ceil_db / 20) / np.maximum(up, 1e-9))
    L = int(look * SR); gm = minimum_filter1d(graw, 2 * L + 1)
    B = 48; nb = math.ceil(len(gm) / B); gb = np.pad(gm, (0, nb * B - len(gm)), constant_values=1).reshape(nb, B).min(1)
    k = math.exp(-1e-3 / rel); s = 1.0; out = np.empty(nb)
    for i, t in enumerate(gb):
        s = t if t < s else t + (s - t) * k; out[i] = s
    g = uniform_filter1d(np.minimum(np.repeat(out, B)[:len(v)], gm), L)
    return v * g, 20 * np.log10(g.min())


x, sr = sf.read(SRC); assert sr == SR
if x.ndim > 1: x = x.mean(1)
db, hop = env_db(x)
loud = np.where(db >= -50)[0]
on, off = loud[0] * hop, (loud[-1] + 1) * hop
a = max(0.0, on - HEAD)
y = x[int(a * SR):int(min(len(x) / SR, off + 0.04) * SR)].copy()
f = int(0.004 * SR); y[:f] *= np.linspace(0, 1, f)
fo = int(0.04 * SR); y[-fo:] *= np.linspace(1, 0, fo)
end_speech = off - a
dur = end_speech + TAIL
N = int(round(dur * FPS)); total = N / FPS
y = np.concatenate([y, np.zeros(max(0, int(round(total * SR)) - len(y)))])[:int(round(total * SR))]
sos = ss.butter(2, 40, "highpass", fs=SR, output="sos"); y = ss.sosfiltfilt(sos, y)

tmp = os.path.join(HERE, "work_lim.wav"); sf.write(tmp, y, SR, subtype="FLOAT")
I0, TP0, _ = lufs(tmp); g = -15.5 - I0
for it in range(8):
    z, gr = limiter(y * 10 ** (g / 20)); sf.write(tmp, z, SR, subtype="FLOAT"); I2, TP2, _ = lufs(tmp)
    print(f"  iter {it}: gain {g:+.2f} dB -> {I2:.2f} LUFS, TP {TP2:.2f} dBTP, max limiter GR {gr:.2f} dB")
    if abs(I2 + 15.5) < 0.05 and TP2 <= -1.0: break
    g += -15.5 - I2
sf.write(OUT, z, SR, subtype="PCM_24"); os.remove(tmp)
I, TP, LRA = lufs(OUT)
md5 = hashlib.md5(open(SRC_MP3, "rb").read()).hexdigest()
meta = {"source": SRC_MP3, "source_md5": md5, "head_trim_s": round(a, 3), "speech_end_s": round(end_speech, 3),
        "tail_s": TAIL, "duration_s": round(total, 4), "N": N, "I": I, "TP": TP, "LRA": LRA, "gain_db": round(g, 2),
        "limiter_max_gr_db": round(gr, 2), "tempo": 1.0, "pitch": 1.0}
json.dump(meta, open(os.path.join(HERE, "master_meta.json"), "w"), indent=1)
print(f"wrote {OUT}\n raw {len(x)/SR:.3f}s, speech {on:.3f}-{off:.3f}s, head trim {a:.3f}s, tail {TAIL}s"
      f"\n duration {total:.4f}s  N = round({dur:.4f}*30) = {N}\n I {I} LUFS | TP {TP} dBTP | LRA {LRA} LU | gain {g:+.2f} dB")
