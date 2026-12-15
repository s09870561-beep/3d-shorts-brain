"""Splice candidate sentences into take 5 and score continuity at the joins."""
import json, subprocess, sys, itertools, wave, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
SR = 48000
B = r"D:\3d shorts\bunker"

def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)
def db(v): return 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-12)
def pitch(x):
    x = x[::3]; sr = SR // 3; n, h = 640, 160; lo, hi = sr // 300, sr // 75; out = []
    for i in range(0, len(x) - n, h):
        fr = x[i:i + n] - x[i:i + n].mean()
        if (fr ** 2).sum() < 1e-3: continue
        ac = np.correlate(fr, fr, "full")[n - 1:]; lag = lo + np.argmax(ac[lo:hi])
        if ac[lag] / ac[0] > 0.5: out.append(sr / lag)
    v = np.array(out); v = v[(v > 75) & (v < 260)]
    return np.median(v) if len(v) else np.nan
def tone(x):
    n = 2048; sp = np.zeros(n // 2 + 1)
    for i in range(0, len(x) - n, n // 2): sp += np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) ** 2
    f = np.fft.rfftfreq(n, 1 / SR)
    return np.array([10 * np.log10(sp[(f >= a) & (f < b)].sum() / sp.sum()) for a, b in [(80, 250), (250, 600), (600, 1500), (1500, 3500), (3500, 8000)]])

x = load(B + r"\vo_takes\v2_take5.mp3")
T = json.load(open(B + r"\vo_work\v2_take5_words.json", encoding="utf-8"))
t = [w["w"].lower().strip(".,?!") for w in T]
i = t.index("but"); j = i + t[i:].index("you"); k = j + 1; l = k + t[k:].index("them")
seg = {"A": (T[i]["s"], T[j]["e"]), "B": (T[k]["s"], T[l]["e"])}
gapA0 = (T[i - 1]["e"] + T[i]["s"]) / 2  # cut points in the middle of the surrounding gaps
gapAB = (T[j]["e"] + T[k]["s"]) / 2
gapB1 = (T[l]["e"] + T[l + 1]["s"]) / 2

def clip(path, words):
    y = load(path); W = json.load(open(words, encoding="utf-8"))
    s = max(0, W[0]["s"] - 0.03); e = min(len(y) / SR, W[-1]["e"] + 0.12)
    return y[int(s * SR):int(e * SR)], W
orig = {"A": x[int((T[i]["s"] - 0.03) * SR):int((T[j]["e"] + 0.12) * SR)],
        "B": x[int((T[k]["s"] - 0.03) * SR):int((T[l]["e"] + 0.12) * SR)]}
cands = {"A": {"orig": orig["A"]}, "B": {"orig": orig["B"]}}
for p, lab in (("p1", "A"), ("p2", "A"), ("p3", "B"), ("p4", "B")):
    cands[lab][p], _ = clip(rf"{B}\vo_takes\patch\{p}.mp3", rf"{B}\vo_work\patch_{p}_words.json")

pre = x[int((T[i - 1]["e"] - 1.5) * SR):int(T[i - 1]["e"] * SR)]     # 1.5 s before A
post = x[int(T[l + 1]["s"] * SR):int((T[l + 1]["s"] + 1.5) * SR)]   # 1.5 s after B
ctx_tone = tone(np.concatenate([x[:int(T[i]["s"] * SR)], x[int(T[l + 1]["s"] * SR):int((T[l + 1]["s"] + 8) * SR)]]))
ctx_lvl = db(np.concatenate([pre, post]))
ctx_rate = 18 / (T[i - 1]["e"] - T[0]["s"])
words = {"A": 12, "B": 16}

res = []
for a, b in itertools.product(cands["A"], cands["B"]):
    A, Bc = cands["A"][a], cands["B"][b]
    # level-match each sentence to the original sentence level
    A = A * 10 ** ((db(orig["A"]) - db(A)) / 20); Bc = Bc * 10 ** ((db(orig["B"]) - db(Bc)) / 20)
    hdA, tlA = A[:int(0.7 * SR)], A[-int(0.7 * SR):]
    hdB, tlB = Bc[:int(0.7 * SR)], Bc[-int(0.7 * SR):]
    pj = [abs(pitch(pre[-int(0.7 * SR):]) - pitch(hdA)), abs(pitch(tlA) - pitch(hdB)), abs(pitch(tlB) - pitch(post[:int(0.7 * SR)]))]
    rateA = words["A"] / (len(A) / SR - 0.15); rateB = words["B"] / (len(Bc) / SR - 0.15)
    tdiff = np.mean([np.abs(tone(A) - ctx_tone).mean(), np.abs(tone(Bc) - ctx_tone).mean()])
    endA = db(A[-int(0.45 * SR):-int(0.1 * SR)]) - db(A[:-int(0.45 * SR)])
    endB = db(Bc[-int(0.45 * SR):-int(0.1 * SR)]) - db(Bc[:-int(0.45 * SR)])
    score = np.nansum(pj) / 10 + 2 * tdiff + abs(rateA - ctx_rate) + abs(rateB - ctx_rate) + max(0, -endA - 6) / 2 + max(0, -endB - 6) / 2
    res.append((score, a, b, pj, rateA, rateB, tdiff, endA, endB))
print(f"context: pace {ctx_rate:.2f} w/s, level {ctx_lvl:.1f} dB")
print("rank  A     B     | pitch jumps at 3 joins (Hz) | pace A/B (w/s) | tone diff | ending A/B (dB) | score (lower = better)")
for r in sorted(res):
    s, a, b, pj, ra, rb, td, ea, eb = r
    print(f"      {a:5s} {b:5s} | {pj[0]:5.0f} {pj[1]:5.0f} {pj[2]:5.0f}         | {ra:4.2f} / {rb:4.2f}    | {td:5.2f}     | {ea:+5.1f} / {eb:+5.1f}   | {s:5.2f}")
json.dump({"cut": [gapA0, gapAB, gapB1]}, open(B + r"\vo_work\splice_points.json", "w"))
