# Gate 7 synthesis engine (shared primitives, from the Basement reel): buses, grains, thumps, resonators, whooshes.
import numpy as np, scipy.signal as ss, soundfile as sf, json, math, os
from scipy.ndimage import minimum_filter1d, uniform_filter1d
D = r"D:\3d shorts"; T = os.path.join(D, "_temp"); OUTD = os.path.join(T, "g7"); os.makedirs(OUTD, exist_ok=True)
SR = 48000; NFR = int(os.environ.get("G7_NFR", 1999)); DUR = NFR / 30.0; N = int(round(DUR * SR))
rng = np.random.default_rng(20261202)
def sec(f): return (f - 1) / 30.0
def db(x): return 10 ** (x / 20.0)
def sos_f(kind, fc, order=2):
    return ss.butter(order, fc, kind, fs=SR, output="sos")
def lp(x, fc, o=2): return ss.sosfilt(sos_f("low", fc, o), x, axis=0)
def hp(x, fc, o=2): return ss.sosfilt(sos_f("high", fc, o), x, axis=0)
def bp(x, lo, hi, o=2): return ss.sosfilt(ss.butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)
def wn(n): return rng.standard_normal(n).astype(np.float32)
def pink(n):
    b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]; a = [1, -2.494956002, 2.017265875, -0.522189400]
    y = ss.lfilter(b, a, wn(n)); return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)
def brown(n):
    y = hp(np.cumsum(wn(n)), 18, 2); return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def tvec(n): return np.arange(n) / SR
def env(n, a, d, hold=0.0):
    t = tvec(n); e = np.clip(t / max(a, 1e-4), 0, 1); return e * np.exp(-np.maximum(t - a - hold, 0) / d)
def swell(n, a, r):
    t = tvec(n); dur = n / SR
    return np.clip(t / max(a, 1e-4), 0, 1) * np.clip((dur - t) / max(r, 1e-4), 0, 1)
def glide(n, f0, f1, tau):
    t = tvec(n); f = f1 + (f0 - f1) * np.exp(-t / tau); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def ns(s): return int(s * SR)
# ---------------- buses (stereo)
BUS = {k: np.zeros((N, 2), np.float32) for k in ("sfx", "sfx_in", "amb", "mus")}
def place(bus, x, t, gain_db=0.0, pan=0.0, width=0.0):
    i0 = int(round(t * SR))
    if x.ndim == 1:
        a = (pan + 1) * np.pi / 4; L, R = np.cos(a), np.sin(a); x2 = np.stack([x * L, x * R], 1) * math.sqrt(2)
    else: x2 = x
    if i0 < 0: x2 = x2[-i0:]; i0 = 0
    n = min(len(x2), N - i0)
    if n > 0: BUS[bus][i0:i0 + n] += x2[:n] * db(gain_db)
def pan_x(xs): return float(np.clip((xs - 0.5) * 1.6, -0.85, 0.85))
# ---------------- grain bank (short band-passed noise grains: dirt, gravel, rain drops, crackle)
BANK = []
for i in range(160):
    L_ = int(SR * rng.uniform(0.004, 0.03)); fc = float(np.exp(rng.uniform(np.log(250), np.log(3800))))
    g = bp(wn(L_ + 400), fc * 0.7, min(fc * 1.45, 7000), 2)[400:] * env(L_, 0.0008, L_ / SR / 3.5)
    BANK.append((fc, norm(g).astype(np.float32)))
def grains(dur, rate, flo, fhi, decay=None, gain_sd=0.5, lpf=4500):
    n = ns(dur); out = np.zeros(n + ns(0.05), np.float32); t = 0.0
    cand = [g for f, g in BANK if flo <= f <= fhi] or [g for f, g in BANK]
    while t < dur:
        r = rate * (math.exp(-t / decay) if decay else 1.0); t += rng.exponential(1 / max(r, 1e-3))
        if t >= dur: break
        g = cand[rng.integers(len(cand))]; i = int(t * SR); a = math.exp(rng.normal(0, gain_sd)) * (math.exp(-t / decay) if decay else 1.0)
        out[i:i + len(g)] += g * a
    return lp(out, lpf, 2)
def thump(f0, f1, tau, decay, dur=None, click=0.25, clp=700):
    dur = dur or decay * 6; n = ns(dur)
    s = glide(n, f0, f1, tau) * env(n, 0.002, decay); c = lp(wn(n), clp, 2) * env(n, 0.0005, 0.018)
    return norm(s + click * norm(c))
def reso(n, freqs, decays, amps):
    t = tvec(n); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d, a in zip(freqs, decays, amps))
# ======================================================================== SFX DESIGNS
def bite():
    # v2: punchier low thump + phone-audible 140-320 Hz body + dense 600 Hz-5 kHz gravel crunch + earth "tear" (no >8 kHz content)
    a = thump(80, 38, 0.05, 0.15, 0.6, click=0.5, clp=1400)
    body = norm(bp(wn(ns(0.2)), 140, 320, 2) * env(ns(0.2), 0.002, 0.05))
    b = grains(0.5, 220, 300, 3200, decay=0.16, lpf=3800)
    crunch = grains(0.42, 1100, 600, 3800, decay=0.11, gain_sd=0.6, lpf=5000)
    nt = ns(0.24); tt = tvec(nt); tear = bp(wn(nt), 900, 4500, 2) * (0.35 + 0.65 * (np.sin(2 * np.pi * 62 * tt + 4 * np.sin(2 * np.pi * 9 * tt)) > 0)) * swell(nt, 0.01, 0.16)
    out = np.zeros(ns(0.75)); out[:len(a)] += 0.8 * a; out[:len(body)] += 0.85 * body
    out[ns(0.01):ns(0.01) + len(b)] += 0.45 * norm(b); out[ns(0.004):ns(0.004) + len(crunch)] += 1.15 * norm(crunch); out[ns(0.02):ns(0.02) + nt] += 0.55 * norm(tear)
    return norm(lp(out, 5200, 4))
def clod_land(size, turf=False):
    k = np.clip(size / 0.2, 0.35, 1.6)
    a = thump(120 / k ** 0.5, 60 / k ** 0.3, 0.03, 0.06 * k, 0.35, click=0.3, clp=1400)
    b = grains(0.16 * k, 160, 500, 3200, decay=0.05, lpf=4200)
    out = np.zeros(ns(0.45)); out[:len(a)] += a * (0.7 if turf else 1.0); out[:len(b)] += (0.35 if turf else 0.6) * norm(b)
    if turf: r = bp(wn(ns(0.12)), 1200, 3200) * env(ns(0.12), 0.004, 0.03); out[:len(r)] += 0.2 * norm(r)
    return norm(out) * (0.55 + 0.45 * min(k, 1.0))
def splat(size):
    k = np.clip(size / 0.2, 0.4, 1.4)
    a = thump(90, 48, 0.03, 0.07 * k, 0.35, click=0.15)
    w = bp(wn(ns(0.09)), 280, 1500) * env(ns(0.09), 0.002, 0.022)
    out = np.zeros(ns(0.4)); out[:len(a)] += a; out[:len(w)] += 0.55 * norm(w)
    for j in range(rng.integers(2, 5)):
        d0 = ns(rng.uniform(0.02, 0.15)); f = rng.uniform(500, 1100); m = ns(0.03); tt = tvec(m)
        out[d0:d0 + m] += 0.12 * np.sin(2 * np.pi * (f + 900 * tt / 0.03) * tt) * np.exp(-tt / 0.008)
    # v2: heavier wet low-mid weight: thwack (160-520 Hz) + squelchy suction tail
    th = bp(wn(ns(0.05)), 160, 520, 2) * env(ns(0.05), 0.001, 0.014); out[:len(th)] += 0.6 * norm(th)
    nq = ns(0.16); tq = tvec(nq); sq = bp(wn(nq), 180, 700, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * tq)) ** 3 * env(nq, 0.01, 0.05)
    out[ns(0.03):ns(0.03) + nq] += 0.4 * norm(sq)
    return norm(lp(out, 3500))
def squelch_layer(dur):
    """thick wet low-mid suction pulses + glorp blips for the slump slides"""
    n = ns(dur); t = tvec(n); rate = 9 + 4 * np.sin(2 * np.pi * 0.7 * t + 1.3)
    am = np.abs(np.sin(2 * np.pi * np.cumsum(rate) / SR)) ** 3
    out = norm(bp(wn(n), 150, 600, 2) * am) * 0.8; s = 0.0
    while s < dur - 0.1:
        s += rng.exponential(1 / 6.0); m = ns(rng.uniform(0.04, 0.08)); i = ns(s)
        if i + m >= n: break
        tt = tvec(m); f0 = rng.uniform(180, 350); out[i:i + m] += 0.5 * np.sin(2 * np.pi * (f0 - 0.5 * f0 * tt / (m / SR)) * tt) * np.exp(-tt / 0.02)
    return norm(lp(out, 1400))
def bell(freqs, dur=1.8, decay=0.9):
    n = ns(dur); t = tvec(n); out = np.zeros(n)
    for f in freqs:
        for p, a, dk in ((1.0, 1.0, 1.0), (2.0, 0.22, 0.55), (3.0, 0.06, 0.3)):
            out += a * np.sin(2 * np.pi * f * p * t) * np.exp(-t / (decay * dk))
    out *= np.clip(t / 0.006, 0, 1); return norm(lp(out, 4500))
def wood_knock(f, dur=0.18):
    n = ns(dur); out = reso(n, (f, f * 2.4, f * 3.9), (0.045, 0.02, 0.01), (1, 0.4, 0.15)) + 0.3 * lp(wn(n), 2500) * env(n, 0.0005, 0.006)
    return norm(out * env(n, 0.001, 0.08))
def metal_ring(fs, decay=0.5, dur=1.0):
    n = ns(dur); return norm(reso(n, fs, [decay / (1 + 0.6 * i) for i in range(len(fs))], [1 / (1 + i) for i in range(len(fs))]) * np.clip(tvec(n) / 0.001, 0, 1))
def click(fc=2200, dur=0.03):
    n = ns(dur); return norm(bp(wn(n), fc * 0.6, fc * 1.5) * env(n, 0.0003, 0.004))
def hum(dur, f0, harm=(1, 0.5, 0.33, 0.25, 0.15), fcurve=None, lpf=1500):
    n = ns(dur); t = tvec(n); f = f0 if fcurve is None else fcurve(t)
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, (n,)).astype(np.float64)) / SR
    return norm(lp(sum(a * np.sin((i + 1) * ph) for i, a in enumerate(harm)), lpf))
def whoosh(dur, f0, f1, lpf=3000, a=0.4, r=0.4):
    n = ns(dur); x = wn(n); seg = ns(0.02); out = np.zeros(n)
    bands = np.geomspace(min(f0, f1), max(f0, f1), 8); bnk = [bp(x, b * 0.75, b * 1.33) for b in bands]
    pos = np.interp(tvec(n), [0, dur], [0, 7] if f1 > f0 else [7, 0])
    for i, b in enumerate(bnk): out += b * np.clip(1 - np.abs(pos - i), 0, 1)
    return norm(lp(out, lpf) * swell(n, a, r))
def gurgle(dur, lo=200, hi=900, rate=9, lpf=1600):
    n = ns(dur); body = bp(wn(n), lo, hi) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * rate * tvec(n) + 3 * np.sin(2 * np.pi * 0.7 * tvec(n)))))
    out = norm(body) * 0.6
    t = 0.0
    while t < dur - 0.06:
        t += rng.exponential(1 / 14); m = ns(rng.uniform(0.02, 0.05)); i = ns(t)
        if i + m >= n: break
        tt = tvec(m); f = rng.uniform(lo * 1.2, hi); out[i:i + m] += 0.25 * np.sin(2 * np.pi * (f + f * 0.8 * tt / (m / SR)) * tt) * np.exp(-tt / 0.012)
    return norm(lp(out, lpf))
def crackle(dur, rate=120, decay=0.12): return norm(grains(dur, rate, 900, 3800, decay=decay, lpf=5500))
def thunder(dur=3.4):
    n = ns(dur); crack = grains(0.25, 900, 600, 3800, decay=0.06, lpf=5000)
    roll = lp(brown(n), 260, 2) * env(n, 0.06, 0.9) * (0.65 + 0.35 * np.abs(np.sin(2 * np.pi * 1.3 * tvec(n) + 2 * np.sin(2 * np.pi * 0.4 * tvec(n)))))
    out = norm(roll); out[:len(crack)] += 0.7 * norm(crack); return norm(out)
