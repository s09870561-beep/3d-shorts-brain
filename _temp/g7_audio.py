# Gate 7 audio: synthesized organic Foley + ambience + minimal score, ducked under the untouched VO, mastered to -15.5 LUFS / <= -1.5 dBTP.
import numpy as np, scipy.signal as ss, soundfile as sf, json, math, os
from scipy.ndimage import minimum_filter1d, uniform_filter1d
D = r"D:\3d shorts"; T = os.path.join(D, "_temp"); OUTD = os.path.join(T, "g7"); os.makedirs(OUTD, exist_ok=True)
SR = 48000; NFR = int(os.environ.get("G7_NFR", 2200)); DUR = NFR / 30.0; N = int(round(DUR * SR))
rng = np.random.default_rng(20251130)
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
# ======================================================================== EVENTS
EV = json.load(open(os.path.join(T, "basement_sfx_events.json")))
G = {}  # category trims (dB)
# --- B01 dig: 3 bites + clods/turf landing (outdoor)
for f, gn in ((6, 0), (12, -1), (19, 0)): place("sfx", bite(), sec(f), -5.5 + gn, pan=0.05)
for im in EV["impacts"]:
    k = im["kind"]
    if k in ("clod", "turf"): place("sfx", clod_land(im["size"], k == "turf"), sec(im["frame"]), -17 + rng.uniform(-2, 1), pan_x(im["x"]))
    elif k == "sumpchunk": place("sfx_in", clod_land(im["size"] * 0.5), sec(im["frame"]), -21, pan_x(im["x"]))
    elif k == "mudclod": place("sfx", splat(im["size"]), sec(im["frame"]), -13 + rng.uniform(-2, 1), pan_x(im["x"]))
# --- B02 mud: slump slides f146-190 (slumps grow 150-168) + puddle splash; v2: heavier wet squelchy low-mid weight
for side in (-0.5, 0.5):
    n = ns(sec(190) - sec(146)); x = lp(brown(n), 520, 2) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * rng.uniform(3, 5) * tvec(n))))
    sl = norm(x) * 0.65 + squelch_layer(n / SR) * 0.55
    place("sfx", norm(sl * swell(n, 0.35, 0.5)), sec(146), -12, side)
place("sfx", splat(0.25), sec(160), -11.5); place("sfx", norm(gurgle(0.9, 180, 700, 6)), sec(152), -19)
# --- B03 walls rise (grind 198-214) + land thud 214; B04 sink groan 270-300 + bump 296; footing lock 373; chime 409
n = ns(sec(214) - sec(198)); grind = norm(lp(bp(wn(n), 120, 700), 900) * swell(n, 0.2, 0.05)); place("sfx", grind, sec(198), -18)
place("sfx", thump(58, 32, 0.05, 0.22, 1.0, click=0.3), sec(214), -7)
n = ns(sec(302) - sec(268)); t_ = tvec(n)
groan = hum(n / SR, 0, (1, 0.6, 0.35, 0.2), fcurve=lambda t: 46 + 6 * np.sin(2 * np.pi * 0.9 * t) - 8 * t, lpf=600) * swell(n, 0.25, 0.2)
fric = norm(lp(bp(wn(n), 90, 420), 500)) * swell(n, 0.3, 0.2) * 0.6
place("sfx", norm(groan + fric), sec(268), -12); place("sfx", thump(64, 40, 0.04, 0.12, 0.6), sec(296), -12)
place("sfx", thump(70, 42, 0.04, 0.14, 0.7, click=0.45, clp=1200), sec(373), -8)
place("mus", bell([587.33, 880.0]), sec(409), -28)
# --- B06 40 TONS: bass impact 491, crack + dust puff 499-514
place("sfx", thump(52, 28, 0.08, 0.35, 1.6, click=0.2), sec(491), -7)
place("sfx", norm(crackle(0.45, 380, 0.09)), sec(499), -10, pan=0.35)
place("sfx", thump(90, 50, 0.03, 0.06, 0.3, click=0.6, clp=2500), sec(499), -10, pan=0.35)
place("sfx", whoosh(0.55, 250, 900, lpf=1800, a=0.05, r=0.4), sec(500), -19, pan=0.3)
# --- B07 rebar clinks 553/557/561 (lock), tar sweep 635-662
for f, p in ((553, -0.3), (557, 0.3), (561, 0.0)):
    place("sfx", metal_ring([1180 * rng.uniform(0.95, 1.05), 2930, 4370], decay=0.35, dur=0.9), sec(f), -21 if f < 561 else -18, pan=p)
n = ns(sec(664) - sec(633)); strokes = 0.55 + 0.45 * np.sin(2 * np.pi * 2.6 * tvec(n)) ** 2
tar = norm(lp(bp(wn(n), 150, 900), 1100) * strokes * swell(n, 0.12, 0.2)); tar += 0.35 * norm(gurgle(n / SR, 120, 420, 4, 700))
place("sfx", norm(tar), sec(633), -15, pan=0.3)
# --- B08 groundwater seep 700-742; B09 pipe slide 796-810, gravel pour 813-830, backfill drop 880-910 (+897/903)
place("sfx", norm(gurgle(sec(745) - sec(698), 150, 600, 3, 900) * swell(ns(sec(745) - sec(698)), 0.6, 0.3)), sec(698), -18, pan=0.3)
n = ns(0.5); pvc = lp(bp(wn(n), 500, 2300), 3000) * swell(n, 0.06, 0.15); comb = np.zeros_like(pvc); d_ = int(SR / 260)
comb[d_:] = pvc[:-d_]; place("sfx", norm(pvc + 0.6 * comb), sec(796), -19, pan=0.35)
g_ = grains(sec(831) - sec(812), 1500, 400, 3800, lpf=4800); place("sfx", norm(g_ * swell(len(g_), 0.1, 0.25)), sec(812), -17, pan=0.4)
place("mus", bell([659.25, 880.0]), sec(861), -28)
g_ = grains(sec(912) - sec(879), 900, 250, 2600, lpf=3000); back = norm(g_ * swell(len(g_), 0.08, 0.3)) * 0.7
place("sfx", back, sec(879), -15); place("sfx", thump(60, 36, 0.05, 0.18, 0.8), sec(897), -10); place("sfx", thump(72, 44, 0.03, 0.08, 0.4), sec(903), -16)
# --- B11 sump pit dig 958-972 (small crunches), pump thud 992 (+994/997), float click + water rush 1024, chime
for f in (958, 962, 966, 970): place("sfx_in", norm(grains(0.18, 300, 500, 3000, decay=0.06, lpf=3800)), sec(f), -22, pan=0.3)
pmp = thump(78, 42, 0.04, 0.16, 0.8, click=0.35); pmp = norm(pmp + 0.25 * np.pad(metal_ring([212, 517, 861], 0.35, 0.8), (0, max(0, len(pmp) - ns(0.8))))[:len(pmp)])
place("sfx_in", pmp, sec(992), -13, pan=0.3); place("sfx_in", thump(90, 55, 0.02, 0.05, 0.25), sec(994), -18, 0.3); place("sfx_in", thump(95, 60, 0.02, 0.04, 0.2), sec(997), -23, 0.3)
place("sfx_in", click(1800, 0.04), sec(1024), -16, pan=0.3)
n = ns(sec(1070) - sec(1024)); place("sfx_in", norm(gurgle(n / SR, 250, 2000, 11, 2400) * swell(n, 0.1, 0.8)), sec(1025), -15, pan=0.35)
place("mus", bell([698.46, 880.0]), sec(1024), -28)
# --- B12 thunderclap 1075 (+1079) + power-cut hum die-off 1076-1103
place("sfx", thunder(3.6), sec(1075), -6); place("sfx", norm(crackle(0.3, 500, 0.08)), sec(1079), -16, pan=-0.3)
# v2 power cut: crisp mechanical breaker snap at 1076 + organic mains hum (60 Hz + harmonics, slight jitter) that sputters twice and dies
snap = np.zeros(ns(0.12)); c1 = click(3200, 0.012); snap[:len(c1)] += c1
kn = reso(ns(0.1), (620, 1450, 2380), (0.03, 0.015, 0.008), (1, 0.5, 0.25)) * np.clip(tvec(ns(0.1)) / 0.0004, 0, 1); snap[ns(0.003):ns(0.003) + len(kn)] += 0.8 * norm(kn)
c2 = click(2400, 0.01); snap[ns(0.009):ns(0.009) + len(c2)] += 0.45 * c2
place("sfx_in", norm(lp(snap, 5500)), sec(1076), -13, pan=0.2)
pre_n = ns(sec(1076) - sec(1058)); n = ns(sec(1104) - sec(1058)); t_h = tvec(n); cut = sec(1076) - sec(1058)
jit = lp(wn(n), 6, 2); jit = jit / (np.abs(jit).max() + 1e-9)
f_h = 60 * (1 + 0.004 * jit) * np.where(t_h < cut, 1.0, 1 - 0.1 * np.clip((t_h - cut) / 0.6, 0, 1))
hm = hum(n / SR, 0, (1, 0.55, 0.38, 0.22, 0.14, 0.08), fcurve=lambda t: np.interp(t, t_h, f_h), lpf=900)
flut = 0.85 + 0.15 * lp(wn(n), 15, 2) / (np.abs(lp(wn(n), 15, 2)).max() + 1e-9)
amp = np.interp(t_h, [0, 0.4, cut, cut + 0.05, cut + 0.12, cut + 0.18, cut + 0.24, cut + 0.3, cut + 0.75, n / SR], [0, 0.35, 0.35, 1.0, 0.25, 0.8, 0.15, 0.45, 0.0, 0.0])
place("sfx_in", norm(hm * flut * amp) * 0.9, sec(1058), -19)
# --- B13 battery: relay click 1172 + pump motor restart
place("sfx_in", norm(click(2600, 0.02) + 0.7 * np.pad(click(1500, 0.03), (ns(0.012), 0))[:ns(0.02)]), sec(1172), -15, pan=0.1)
n = ns(1.4); mot = hum(1.4, 0, (1, 0.5, 0.3, 0.2), fcurve=lambda t: 120 * (1 - np.exp(-t * 3.0)) + 5, lpf=1400) * swell(n, 0.05, 0.5)
place("sfx_in", mot, sec(1175), -20, pan=0.3)
# --- B14 house drop 1211 + dust trickle; B15 PVC snap 1250 + fan housing clunk 1257; breaker panel 1404
hd = thump(48, 26, 0.09, 0.4, 2.0, click=0.3); hd = norm(hd + 0.4 * np.pad(norm(lp(brown(ns(1.2)), 420) * env(ns(1.2), 0.004, 0.25)), (0, len(hd) - ns(1.2))))
place("sfx", hd, sec(1211), -7)
place("sfx", norm(thump(70, 45, 0.03, 0.1, 0.5)), sec(1214), -16); place("sfx", norm(thump(70, 45, 0.03, 0.08, 0.4)), sec(1218), -21)
place("sfx_in", norm(grains(2.2, 70, 800, 3800, decay=0.8, lpf=4200)), sec(1213), -21)
place("sfx", norm(click(1900, 0.03) + 0.8 * np.pad(norm(bp(wn(ns(0.12)), 330, 460) * env(ns(0.12), 0.001, 0.03)), (0, 0))[:ns(0.03)]), sec(1250), -14, pan=0.45)
place("sfx", norm(bp(wn(ns(0.14)), 300, 480) * env(ns(0.14), 0.001, 0.035)), sec(1250), -15, pan=0.45)
place("sfx", wood_knock(240, 0.2), sec(1257), -19, pan=0.45)
place("sfx_in", norm(metal_ring([380, 910, 1530], 0.12, 0.4)), sec(1404), -24, pan=0.5)
# --- B17 pull-chain + tungsten flicker buzz following the lamp keys; stair clacks ascending
place("sfx_in", click(3000, 0.015), sec(1415), -22); place("sfx_in", click(2600, 0.015), sec(1415.6), -24); place("sfx_in", click(1600, 0.04), sec(1417), -14)
lk = EV["keys"]["LGT_ShopLamp.energy"]; fr_ = [k[0] for k in lk] + [1500]; en = [k[1] for k in lk] + [137.0]
n = ns(sec(1500) - sec(1417)); tt = sec(1417) + tvec(n); e_ = np.interp((tt * 30 + 1), fr_, en) / 137.0
bz = hum(n / SR, 120, (1, 0.5, 0.3, 0.2, 0.12), lpf=1500) * (0.35 + 0.65 * e_ ** 2) * np.interp(tvec(n), [0, 0.6, n / SR], [1, 0.45, 0.35])
place("sfx_in", bz * swell(n, 0.005, 0.8), sec(1417), -27)
for j in range(6): place("sfx_in", wood_knock(300 * 1.07 ** j, 0.2), sec(1442 + 4 * j), -16 + j * 0.4, pan=-0.3 + 0.1 * j)
# --- B19 radon: faint floor-crack mist seep (sub drone is in the score)
n = ns(sec(1665) - sec(1556)); place("amb", norm(lp(bp(pink(n), 300, 2200), 1600) * swell(n, 1.5, 1.5)), sec(1556), -30)
# --- B20 fan spin-up 1721-1790 + upward suction whoosh 1752-1798, roof vent puff, chime 1832
n = ns(sec(1795) - sec(1721)); spin = hum(n / SR, 0, (1, 0.45, 0.3, 0.15), fcurve=lambda t: 25 + 140 * (1 - np.exp(-t / 0.9)), lpf=1700) * swell(n, 0.3, 0.6)
air = norm(lp(bp(wn(n), 300, 1600), 2000)) * 0.35 * swell(n, 0.8, 0.6); place("sfx", norm(spin + air), sec(1721), -15, pan=0.4)
place("sfx", whoosh(sec(1800) - sec(1752), 300, 1500, lpf=2600, a=0.6, r=0.4), sec(1752), -19, pan=0.4)
place("sfx", whoosh(0.9, 400, 1100, lpf=2000, a=0.1, r=0.6), sec(1785), -25, pan=0.3)
place("mus", bell([880.0, 1174.66]), sec(1832), -28)
# --- B21 tornado: roof shingles rip / flaps (exterior, muffled roar is in ambience)
for nm, ks in EV["keys"].items():
    if not nm.startswith("SHG_") or not ks: continue
    f0 = ks[0]
    if nm.startswith("SHG_Fly"):
        n = ns(rng.uniform(0.16, 0.3)); rip = norm(lp(bp(wn(n), 400, 2600), 3500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * rng.uniform(24, 36) * tvec(n)))) * env(n, 0.003, 0.08))
        place("sfx", rip, sec(f0), -21 + rng.uniform(-2, 2), pan=rng.uniform(-0.2, 0.6))
    elif nm.startswith("SHG_Flap"):
        for j in range(4):
            n = ns(0.09); place("sfx", norm(lp(bp(wn(n), 300, 1800), 2400) * env(n, 0.002, 0.03)), sec(f0 + 5 * j), -25, pan=rng.uniform(-0.2, 0.5))
# --- B22/B23 cozy props (interior, warm): rug swoosh, couch squish, table/mug/lamp, boxes, crate, jars, cat paw
place("sfx_in", whoosh(sec(1961) - sec(1950) + 0.1, 900, 250, lpf=2200, a=0.05, r=0.15), sec(1950), -17, pan=-0.4)
place("sfx_in", norm(thump(95, 60, 0.03, 0.05, 0.3, click=0.1) + 0.3 * np.pad(norm(lp(wn(ns(0.12)), 900) * env(ns(0.12), 0.003, 0.03)), (0, ns(0.18)))), sec(1961), -20, pan=-0.4)
sq = norm(thump(85, 52, 0.05, 0.12, 0.6, click=0.05)); creak = hum(0.35, 0, (1, 0.4), fcurve=lambda t: 420 - 120 * t, lpf=1500) * env(ns(0.35), 0.03, 0.12)
place("sfx_in", norm(sq + 0.12 * np.pad(creak, (0, len(sq) - len(creak)))), sec(1968), -12, pan=-0.45)
place("sfx_in", norm(thump(110, 70, 0.02, 0.04, 0.2, click=0.05)), sec(1970), -24, pan=-0.45)
place("sfx_in", wood_knock(210, 0.25), sec(1984), -15, pan=-0.05)
place("sfx_in", norm(reso(ns(0.4), (1620, 3710, 5200), (0.08, 0.05, 0.03), (1, 0.4, 0.12)) * np.clip(tvec(ns(0.4)) / 0.0008, 0, 1)), sec(1989), -24, pan=0.0)
place("sfx_in", wood_knock(330, 0.15), sec(1988), -21, pan=-0.1); place("sfx_in", click(2200, 0.02), sec(1986), -22, pan=-0.1)
for f, p in ((1997, -0.15), (2000, -0.3), (2003, -0.15)):
    place("sfx_in", norm(thump(120, 80, 0.02, 0.06, 0.3, click=0.4, clp=2500)), sec(f), -16, pan=p)
place("sfx_in", wood_knock(180, 0.25), sec(2005), -15, pan=-0.45)
for j in range(9):
    f = 2009 + 2 * j; fs_ = np.array([2150, 3420, 4710]) * rng.uniform(0.93, 1.08)
    place("sfx_in", norm(reso(ns(0.5), fs_, (0.12, 0.07, 0.04), (1, 0.5, 0.2)) * np.clip(tvec(ns(0.5)) / 0.0005, 0, 1)), sec(f), -24 + rng.uniform(-1.5, 1), pan=0.25 + 0.03 * j)
place("sfx_in", norm(thump(140, 90, 0.02, 0.035, 0.2, click=0.05)), sec(2048), -22, pan=0.35)
n = ns(sec(2200) - sec(2050)); t_ = tvec(n); breath = 0.55 + 0.45 * np.sin(2 * np.pi * t_ / 2.4) ** 2
src = wn(n) * (0.5 + 0.5 * np.sin(2 * np.pi * 26 * t_)) ** 3
purr = norm(lp(src, 320, 2)) * 0.7 + norm(bp(src, 150, 480, 2)) * 0.55          # v2: warm low-mid rumble layer audible on phones
place("sfx_in", norm(purr * breath) * swell(n, 1.0, 1.6), sec(2050), -17.5, pan=0.35)  # +5.5 dB vs v1
log = lambda *a: print("G7|", *a, flush=True)
log("sfx placed")
# ======================================================================== AMBIENCE
def auto(points, n0=0, n=N):
    tt = (np.arange(n) + n0) / SR; ps = np.array(points); return np.interp(tt, ps[:, 0], ps[:, 1])
breeze = np.stack([lp(hp(pink(N), 150), 1300), lp(hp(pink(N), 150), 1300)], 1) * 0.5
lfo = 0.65 + 0.35 * np.sin(2 * np.pi * 0.17 * tvec(N) + 1.3 * np.sin(2 * np.pi * 0.05 * tvec(N)))
BUS["amb"] += breeze * (lfo * auto([(0, 1.0), (2.8, 1.0), (4.2, 0.15), (40.0, 0.1), (41.0, 0.0)]))[:, None] * db(-24)
rumble = np.stack([lp(brown(N), 120, 2), lp(brown(N), 120, 2)], 1)
rg = auto([(0, -36), (3.2, -32), (14, -30), (34.8, -27), (37, -30), (43.6, -34), (44.6, -46), (46.0, -46), (46.3, -32), (61.5, -26), (64.5, -24), (64.9, -36), (73.3, -40)])
BUS["amb"] += rumble * db(rg)[:, None] * 1.4
rain_b = np.stack([lp(bp(pink(N), 450, 3600), 3200, 2), lp(bp(pink(N), 450, 3600), 3200, 2)], 1)
drops = np.stack([grains(DUR, 90, 1000, 3000, gain_sd=0.7, lpf=3600)[:N], grains(DUR, 90, 1000, 3000, gain_sd=0.7, lpf=3600)[:N]], 1)
rain = norm(rain_b) * 0.7 + norm(drops) * 0.5
rain_out = auto([(0, -90), (3.2, -60), (4.2, -30), (5.6, -26), (31.0, -27), (37.2, -28), (39.7, -30), (41.0, -36), (43.6, -40), (44.4, -80), (46.0, -80), (46.6, -40), (61.5, -34), (64.5, -32), (64.9, -44), (73.3, -48)])
rain_muf = lp(rain, 700, 2)
BUS["amb"] += rain * db(np.minimum(rain_out, auto([(0, -90), (40.5, -90), (41.0, -90)]) * 0 + rain_out))[:, None] * auto([(0, 1), (40.0, 1), (41.5, 0.0)])[:, None]
BUS["amb"] += rain_muf * db(rain_out + 4)[:, None] * auto([(0, 0), (40.0, 0), (41.5, 1)])[:, None]
roar = np.stack([lp(brown(N), 380, 2), lp(brown(N), 380, 2)], 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.6 * tvec(N)))[:, None]
BUS["amb"] += roar * db(auto([(0, -90), (61.4, -90), (62.0, -20), (63.5, -18), (64.4, -20), (65.2, -36), (73.3, -44)]))[:, None]
room = np.stack([lp(brown(N), 220, 2), lp(brown(N), 220, 2)], 1)
BUS["amb"] += room * db(auto([(0, -90), (31.0, -90), (31.4, -46), (40.0, -44), (43.6, -42), (44.4, -50), (46.0, -50), (46.3, -42), (64.9, -40), (73.3, -40)]))[:, None]
log("ambience built")
# ======================================================================== SCORE (minimal, no melody)
BPM = 100.0; BEAT = 60 / BPM
def nf(m): return 440.0 * 2 ** ((m - 69) / 12)
def pad(midis, t0, t1, att=1.2, rel=1.5, bright=1.0, gain=-28):
    n = ns(t1 - t0 + rel); t = tvec(n); out = np.zeros((n, 2))
    for m in midis:
        for ch, det in ((0, -4), (1, 4)):
            f = nf(m) * 2 ** (det / 1200); ph = 2 * np.pi * f * t + rng.uniform(0, 6.28)
            v = sum((0.9 ** k / k) * np.sin(k * ph) for k in range(1, 6))
            out[:, ch] += v
    e = np.clip(t / att, 0, 1) * np.clip((t1 - t0 + rel - t) / rel, 0, 1)
    out = lp(out * e[:, None], 900 * bright, 2); place("mus", norm(out) * db(gain), t0)
def pluck(m, t0, gain=-30, dec=0.13, lpf=1500):
    n = ns(0.6); t = tvec(n); f = nf(m); x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)) * env(n, 0.003, dec)
    place("mus", norm(lp(x, lpf)) * db(gain), t0, pan=0.0)
def felt(m, t0, gain=-30, dec=1.6):
    n = ns(dec * 2.5); t = tvec(n); f = nf(m); x = np.zeros(n)
    for k in range(1, 9):
        fk = k * f * math.sqrt(1 + 0.0004 * k * k)
        if fk > 5000: break
        x += (1 / k ** 1.3) * np.sin(2 * np.pi * fk * t) * np.exp(-t / (dec / k ** 0.7))
    x *= np.clip(t / 0.004, 0, 1); x += 0.08 * lp(wn(n), 900) * env(n, 0.001, 0.012)
    place("mus", norm(lp(x, 2800)) * db(gain), t0, pan=rng.uniform(-0.2, 0.2))
# A: bright/curious 0-14.16 (D add9) + muted eighth pulse
pad([50, 57, 64, 66], 0.0, 14.4, att=0.25, rel=1.2, bright=1.4, gain=-27)
t = 0.0
while t < 14.1:
    pluck(50 if int(t / (BEAT / 2)) % 4 != 2 else 57, t, gain=-31 if int(t / (BEAT / 2)) % 2 else -28); t += BEAT / 2
# B: tense/stormy 14.16-61.5 (Dm add9 <-> Bb add9), slower low pulse, storm swells
segs = [(14.16, 22.5, [50, 53, 57, 64]), (22.5, 29.2, [46, 50, 53, 60]), (29.2, 34.8, [50, 53, 57, 64]), (34.8, 39.6, [46, 50, 53, 60]),
        (39.6, 43.6, [50, 53, 57, 64]), (46.2, 51.0, [46, 50, 53, 60]), (51.0, 55.9, [50, 51, 57, 62]), (56.4, 61.6, [50, 53, 57, 64])]
for a_, b_, ch in segs: pad(ch, a_, b_, att=1.0, rel=1.6, bright=0.85, gain=-28)
pad([38, 45], 43.6, 46.3, att=0.6, rel=0.8, bright=0.5, gain=-34)          # B16 pitch black: sub only
t = 14.16
while t < 61.4:
    if not (43.6 <= t < 46.2) and not (55.9 <= t < 56.4): pluck(38, t, gain=-29, dec=0.22, lpf=700)
    t += BEAT
for a_, b_ in ((51.0, 55.95), (56.35, 61.6)):                                   # radon sub-tension drone
    n = ns(b_ - a_); tt = tvec(n); x = np.sin(2 * np.pi * 36.71 * tt) + 0.7 * np.sin(2 * np.pi * 55.0 * tt + 0.4) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt))
    place("mus", norm(x * swell(n, 1.2 if a_ < 52 else 1.6, 0.4)) * db(-25), a_)
n = ns(64.5 - 61.5); tt = tvec(n); rise = norm(lp(brown(n), 300) * (tt / tt[-1]) ** 2); place("mus", rise * db(-26), 61.5)   # B21 swell
pad([50, 53, 57, 62], 61.5, 64.4, att=0.8, rel=0.4, bright=1.0, gain=-27)
t = 61.5
while t < 64.4: pluck(38, t, gain=-28, dec=0.18, lpf=800); t += BEAT / 2
# C: warm resolution 64.88-73.33 (D maj9), soft felt-piano block chords, resolved hold fading to the loop boundary
pad([50, 57, 61, 64, 66], 64.88, 72.2, att=1.4, rel=1.1, bright=1.25, gain=-28)
t = 64.88; chords = [[62, 66, 69], [61, 64, 69], [62, 66, 69], [59, 62, 66]]; k = 0
while t < 71.6:
    for m in chords[k % 4]: felt(m, t + rng.uniform(0, 0.012), gain=-38)
    felt(50, t, gain=-39, dec=2.2); t += BEAT * 2; k += 1
log("score built")
# ======================================================================== interior reverb, silence gate, ducking
n = ns(0.55); t = tvec(n); ir = np.stack([lp(wn(n), 4500) * np.exp(-t / 0.11), lp(wn(n), 4500) * np.exp(-t / 0.11)], 1); ir[0] = 1.0
wet = np.stack([ss.fftconvolve(BUS["sfx_in"][:, c], ir[:, c])[:N] for c in range(2)], 1)
BUS["sfx"] += BUS["sfx_in"] + 0.06 * wet / (np.abs(ir).sum(0).mean() ** 0.5)
vo, vsr = sf.read(os.path.join(D, "basement", "basement_vo.wav"), dtype="float32"); assert vsr == SR
vo = np.pad(vo, (0, N - len(vo)))[:N]; VO = np.stack([vo, vo], 1)
lv = 20 * np.log10(np.sqrt(uniform_filter1d(vo.astype(np.float64) ** 2, ns(0.03))) + 1e-9)
act = np.clip((lv + 46) / 14, 0, 1)
def smooth_ar(x, a, r):
    y = np.empty_like(x); s = 0.0; ka, kr = math.exp(-1 / (a * SR)), math.exp(-1 / (r * SR))
    for i in range(0, len(x), 48):                       # 1 ms control rate
        v = x[i]; k = ka if v > s else kr; k = k ** 48; s = v + (s - v) * k; y[i:i + 48] = s
    return y
act = smooth_ar(act, 0.04, 0.35)
GATE0, GATE1 = 55.97, 56.32                               # dead silence for everything but VO across "lung cancer"
gate = np.interp(tvec(N), [0, GATE0 - 0.012, GATE0, GATE1, GATE1 + 0.9, DUR], [1, 1, 0, 0, 1, 1])
fade_io = np.interp(tvec(N), [0, 0.06, DUR - 1.3, DUR - 0.05, DUR], [0, 1, 1, 0, 0])
for k in ("sfx", "amb", "mus"): BUS[k] = BUS[k] * gate[:, None]
BUS["mus"] *= fade_io[:, None]; BUS["amb"] *= np.interp(tvec(N), [0, 0.04, DUR - 0.6, DUR], [0, 1, 1, 0.2])[:, None]
# ======================================================================== loudness (BS.1770-4) + true peak
KB1, KA1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
KB2, KA2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
def kw(x): return ss.lfilter(KB2, KA2, ss.lfilter(KB1, KA1, x, axis=0), axis=0)
def blocks(x, win, hop):
    y = kw(x.astype(np.float64)); ms = uniform_filter1d((y ** 2).sum(1) if y.ndim > 1 else y ** 2, ns(win), mode="constant")
    c = np.arange(ns(win) // 2, len(ms) - ns(win) // 2, ns(hop)); return ms[c]
def lufs(x):
    z = blocks(x, 0.4, 0.1); l = -0.691 + 10 * np.log10(z + 1e-12); z1 = z[l > -70]
    if not len(z1): return -99
    rel = -0.691 + 10 * np.log10(z1.mean()) - 10; z2 = z1[(-0.691 + 10 * np.log10(z1 + 1e-12)) > rel]; return -0.691 + 10 * np.log10(z2.mean())
def short_term(x): return -0.691 + 10 * np.log10(blocks(x, 3.0, 0.1) + 1e-12)
def momentary(x): return -0.691 + 10 * np.log10(blocks(x, 0.4, 0.1) + 1e-12)
def tp(x): return 20 * np.log10(np.abs(ss.resample_poly(x, 4, 1, axis=0)).max() + 1e-12)
# stem targets relative to the VO (VO itself is never processed)
LV = lufs(VO); log("VO loudness", round(LV, 2), "LUFS (stereo-dup)")
def set_level(k, target):
    l = lufs(BUS[k]); BUS[k] *= db(target - l); return l
set_level("mus", LV - 14.5); set_level("sfx", LV - 13.0); set_level("amb", LV - 21.0)
mus_duck = db(-10.5 * act); sfx_duck = db(-7.0 * act); amb_duck = db(-8.0 * act)
M = BUS["mus"] * mus_duck[:, None]; S = BUS["sfx"] * sfx_duck[:, None]; A = BUS["amb"] * amb_duck[:, None]
BED = M + S + A
sp = act > 0.6
mv, mm, mb, ms_, ma = momentary(VO), momentary(M), momentary(BED), momentary(S), momentary(A)
idx = np.arange(len(mv)) * ns(0.1) + ns(0.2); spb = sp[np.clip(idx, 0, N - 1)] & (mv > -40)
marg = (mv - mb)[spb]; mdiff = (mv - mm)[spb]
log("speech windows", int(spb.sum()), "| VO-minus-bed margin dB: median %.1f p10 %.1f min %.1f | music under VO: median %.1f dB" % (np.median(marg), np.percentile(marg, 10), marg.min(), np.median(mdiff)))
# ======================================================================== master: gain to -15.5 LUFS, 4x-oversampled true-peak limiter (ceiling -1.8 dBTP)
def limiter(x, ceil_db=-1.8, look=0.0025):
    os_ = 4; up = ss.resample_poly(x, os_, 1, axis=0); pk = np.abs(up).max(1); c = db(ceil_db)
    g = np.minimum(1.0, c / np.maximum(pk, 1e-9)); w = int(look * SR * os_)
    g = minimum_filter1d(g, 2 * w + 1); g = uniform_filter1d(g, w); g = g.reshape(-1, os_).min(1)[:len(x)]
    return x * g[:, None], 20 * np.log10(g.min())
MIX = VO + BED
gain = 0.0
for it in range(6):
    y, gr = limiter(MIX * db(gain)); L_ = lufs(y); T_ = tp(y)
    log(f"master iter {it}: gain {gain:+.2f} dB -> {L_:.2f} LUFS, TP {T_:.2f} dBTP, max GR {gr:.2f} dB")
    if abs(L_ + 15.5) < 0.05 and T_ <= -1.55: break
    gain += (-15.5 - L_)
y = np.clip(y, -1, 1)
y = y * np.interp(tvec(len(y)), [0, DUR - 0.08, DUR], [1, 1, 0])[:, None]     # v2: 80 ms stereo fade-out at the (trimmed) loop point
sf.write(os.path.join(T, "basement_mix_master.wav"), y.astype(np.float32), SR, subtype="PCM_24")
for k, x in (("music", M), ("sfx", S), ("amb", A), ("bed", BED)): sf.write(os.path.join(OUTD, f"stem_{k}.wav"), (x * db(gain)).astype(np.float32), SR, subtype="FLOAT")
# QA: dead-silence window on the bed, HF energy share of the bed
w0, w1 = ns(GATE0), ns(GATE1); bed_win = BED[w0:w1]
log("silence window %.3f-%.3f s: bed peak %.1f dBFS (RMS %.1f dBFS) | VO in window: %s" % (GATE0, GATE1, 20 * np.log10(np.abs(bed_win).max() + 1e-12), 10 * np.log10((bed_win ** 2).mean() + 1e-20), "'lung' at 56.00 s"))
F, P = ss.welch(BED[:, 0] + BED[:, 1], SR, nperseg=8192); log("bed energy above 8 kHz: %.4f %% | above 6 kHz: %.3f %%" % (100 * P[F > 8000].sum() / P.sum(), 100 * P[F > 6000].sum() / P.sum()))
log("final integrated %.2f LUFS, TP %.2f dBTP, samples %d (%.4f s)" % (lufs(y), tp(y), len(y), len(y) / SR))
