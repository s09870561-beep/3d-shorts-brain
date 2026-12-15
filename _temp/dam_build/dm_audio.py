# Gate 5 (dam reel): original synthesized Foley + alpine river ambience + sparse tension-to-wonder underscore,
# frame-locked to the baked animation (dm_anim constants) and dam_timestamps.json, split-band ducked under the LOCKED
# dam_vo.wav, mastered to -15.5 LUFS / TP <= -1.0 dBTP, 15 ms zero-ended loop edges, exactly 1560 frames (52.000 s).
import os, sys
os.environ["G7_NFR"] = "1560"
sys.path.insert(0, r"D:\3d shorts\_temp")
from g7c_engine import *
from g7c_engine import BUS
OUTD = os.path.join(T, "g5_audio"); os.makedirs(OUTD, exist_ok=True)
FINAL = os.path.join(D, "dam", "audio", "dam_audio_master.wav"); os.makedirs(os.path.dirname(FINAL), exist_ok=True)
BUS["hit"] = np.zeros((N, 2), np.float32)                  # shock hits: own level, lighter ducking
LOG = []
def log(*a): print("[g5a]", *a, flush=True); LOG.append(" ".join(str(x) for x in a))
TS = json.load(open(os.path.join(T, "dam_timestamps.json"), encoding="utf-8"))
VO_PATH = os.path.join(D, "dam", "dam_vo.wav")
assert N == 2496000 and N == sf.info(VO_PATH).frames, (N, sf.info(VO_PATH).frames)
def S_(f): return sec(f)
def auto(points, n0=0, n=N):
    tt = (np.arange(n) + n0) / SR; ps = np.array(points, dtype=float); return np.interp(tt, ps[:, 0], ps[:, 1])
def fauto(points): return auto([(S_(f), v) for f, v in points])
def st(x, w=0.0):
    if x.ndim == 2: return x
    d = ns(0.011); y = np.concatenate([np.zeros(d), x])[:len(x)]
    return np.stack([x * (1 - w) + y * w, y * (1 - w) + x * w], 1)
def smooth(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ev(bus, x, f, g=0.0, pan=0.0): place(bus, x, S_(f), g, pan)
def lay(bus, x, f0, f1=None, g=0.0, pan=0.0, fade=0.03):
    """place a (mono or stereo) layer from frame f0, trimmed to f1 with a short fade-out"""
    if f1 is not None:
        n = min(len(x), ns(S_(f1) - S_(f0))); x = x[:n].copy(); m = min(ns(fade), n)
        x[n - m:] *= np.linspace(1, 0, m)[:, None] if x.ndim == 2 else np.linspace(1, 0, m)
    place(bus, x, S_(f0), g, pan)
EVENTS = []
def note(f, what): EVENTS.append((int(f), what))

# ======================================================================== SFX designs (reused patterns + dam-specific)
def phone(x, drive=3.2, amt=0.6):
    lo_ = lp(x, 160, 2); sat = np.tanh(drive * 1.4 * norm(lo_)); body = bp(sat, 140, 480, 2)
    return norm(norm(x) + amt * norm(body))
def rock_snap(big=1.0):
    n = ns(0.5); out = np.zeros(n)
    c = bp(wn(ns(0.006)), 1400, 5200, 2) * env(ns(0.006), 0.0002, 0.0015); out[:len(c)] += 1.6 * norm(c)
    g = grains(0.12, 1400, 700, 3800, decay=0.035, lpf=5200); out[:len(g)] += 0.9 * norm(g)
    th = thump(150 * big ** -0.3, 70, 0.02, 0.05 * big, 0.3, click=0.2, clp=1600); out[:len(th)] += 0.8 * big * th
    return norm(out)
def rip(dur=0.4, rate=60):
    n = ns(dur + 0.3); out = np.zeros(n); tt = 0.0
    while tt < dur:
        tt += rng.exponential(1 / (rate * (0.4 + 1.2 * tt / dur))); i = ns(tt)
        if tt >= dur: break
        s = rock_snap(rng.uniform(0.2, 0.6)); m = min(len(s), n - i); out[i:i + m] += rng.uniform(0.25, 0.8) * s[:m]
    return norm(out)
def stone_clack(size=1.0):
    n = ns(0.45); f = 900 / size ** 0.4
    x = reso(n, (f, f * 1.59, f * 2.46, f * 3.3), (0.04, 0.025, 0.015, 0.01), (1, 0.6, 0.35, 0.2))
    th = thump(140 / size ** 0.3, 75, 0.025, 0.05 * size, 0.4, click=0.3, clp=1800); g = grains(0.09, 900, 500, 3400, decay=0.03, lpf=4200)
    out = np.zeros(n); out[:len(th)] += 0.9 * th; out[:n] += 0.55 * norm(x) * env(n, 0.0005, 0.05); out[:len(g)] += 0.35 * norm(g)
    return norm(out)
def scrape(dur=0.45, lo=350, hi=2600, rate=(28, 55)):
    n = ns(dur); t = tvec(n); am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * rng.uniform(*rate) * t + 3 * np.sin(2 * np.pi * 5 * t)))
    x = bp(wn(n), lo, hi, 2) * am + 0.6 * grains(dur, 300, 500, 3000, lpf=3600)[:n]
    return norm(x * swell(n, 0.04, dur * 0.35))
def creak(dur=0.25, r0=22, r1=55, body=(260, 640, 1180)):
    n = ns(dur); t = tvec(n); rate = np.interp(t, [0, dur * 0.5, dur], [r0, r1, r0 * 0.8])
    ph = np.cumsum(rate) / SR; imp = np.zeros(n); idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0]; imp[idx] = rng.uniform(0.5, 1.0, len(idx))
    ir = reso(ns(0.05), body, (0.012, 0.008, 0.005), (1, 0.6, 0.3))
    return norm(ss.fftconvolve(imp, ir)[:n] * swell(n, 0.03, 0.06))
def tick(fc=2600, dec=0.03):
    n = ns(0.12); x = reso(n, (fc, fc * 1.53, fc * 2.31), (dec, dec * 0.6, dec * 0.4), (1, 0.5, 0.25)) + 0.4 * bp(wn(n), fc * 0.5, fc * 1.8) * env(n, 0.0003, 0.004)
    return norm(x * env(n, 0.0005, dec * 2))

def river_bed(n, seed=3):
    """alpine river: stereo band-split pink water body + babbling mid AM + bubble blips + low rumble (lp 5.5 kHz: no hiss)"""
    r = np.random.default_rng(seed); t = tvec(n); out = np.zeros((n, 2))
    for ch in range(2):
        b = pink(n); lo_ = lp(b, 300, 2); mid_ = bp(b, 300, 1400, 2); hi_ = bp(b, 1400, 4200, 2)
        g1 = 0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t + r.uniform(0, 6) + 1.5 * np.sin(2 * np.pi * 0.05 * t + ch))
        bab = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * (7 + 3 * np.sin(2 * np.pi * 0.3 * t + ch)) * t))
        out[:, ch] = 0.9 * norm(lo_) * g1 + 0.75 * norm(mid_) * bab + 0.30 * norm(hi_) * g1 ** 2
    bl = gurgle(n / SR, 300, 1300, 10, 3200)[:n]
    out[:, 0] += 0.25 * bl; out[:, 1] += 0.25 * np.roll(bl, ns(0.017))
    return out / (np.abs(out).max() + 1e-9)
def splash(big=1.0):
    """stone into water: sub thud + body slap + spray sheet + droplet rain (lp 6 kHz)"""
    n = ns(1.4); out = np.zeros(n)
    sub = thump(62 / big ** 0.2, 30, 0.06, 0.20 * big, 1.0, click=0.2, clp=900); out[:len(sub)] += 1.0 * sub
    nb = ns(0.32); slap = bp(wn(nb), 180, 1400, 2) * env(nb, 0.002, 0.06); out[:nb] += 1.0 * norm(slap)
    ns_ = ns(0.6); spray = bp(pink(ns_), 900, 4800, 2) * env(ns_, 0.008, 0.16); out[ns(0.01):ns(0.01) + ns_] += 0.55 * norm(spray)
    for j in range(int(10 * big)):                                       # droplets falling back
        d0 = ns(rng.uniform(0.12, 0.75)); m = ns(0.04); tt = tvec(m); f = rng.uniform(700, 1700)
        if d0 + m < n: out[d0:d0 + m] += rng.uniform(0.04, 0.12) * np.sin(2 * np.pi * f * (1 + 0.8 * tt / 0.04) * tt) * np.exp(-tt / 0.01)
    cl = stone_clack(1.6); out[:len(cl)] += 0.25 * cl                     # stone hits the bed
    return phone(lp(out, 6000, 4), amt=0.6)
def jet_hiss(dur, roar=0.6):
    """pressurised water jet: band-limited hiss (1.2-5.2 kHz, hard lp 6.2 kHz) + flutter + low push"""
    n = ns(dur); t = tvec(n); h = bp(pink(n), 1200, 5200, 2) * (0.85 + 0.15 * np.sin(2 * np.pi * 23 * t + 2 * np.sin(2 * np.pi * 3 * t)))
    lo_ = lp(brown(n), 380, 2)
    return norm(lp(norm(h) + roar * norm(lo_), 6200, 4))
def clay_thud(size=1.0):
    n = ns(0.6); out = np.zeros(n)
    a = thump(95, 46, 0.03, 0.09 * size, 0.5, click=0.15, clp=700); out[:len(a)] += a
    th = bp(wn(ns(0.06)), 150, 520, 2) * env(ns(0.06), 0.001, 0.016); out[:len(th)] += 0.7 * norm(th)
    nq = ns(0.2); tq = tvec(nq); sq = bp(wn(nq), 170, 650, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 21 * tq)) ** 3 * env(nq, 0.012, 0.06)
    out[ns(0.025):ns(0.025) + nq] += 0.45 * norm(sq)
    g = grains(0.12, 120, 350, 1800, decay=0.04, lpf=2600); out[:len(g)] += 0.2 * norm(g)
    return phone(lp(out, 3200, 2), amt=0.55)
def rumble(dur, lpf=180, a=0.4, r=0.5):
    n = ns(dur); return norm(lp(brown(n), lpf, 2) * swell(n, a, r))
def avalanche(dur):
    """washout: surging roar + tumbling stone grains thinning out (stereo)"""
    n = ns(dur); t = tvec(n); out = np.zeros((n, 2))
    for ch in range(2):
        roar = lp(brown(n), 420, 2) * (0.7 + 0.3 * np.abs(np.sin(2 * np.pi * 1.1 * t + ch)))
        wash = bp(pink(n), 250, 2600, 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.6 * t + ch * 1.7))
        gr = grains(dur, 420, 300, 3200, decay=dur * 0.55, gain_sd=0.7, lpf=4200)[:n]
        out[:, ch] = 1.0 * norm(roar) + 0.55 * norm(wash) + 0.45 * norm(gr)
    out *= (np.clip(t / 0.04, 0, 1) * np.exp(-np.maximum(t - 0.5, 0) / (dur * 0.45)))[:, None]
    return lp(out / (np.abs(out).max() + 1e-9), 5500, 4)
def concrete_thud(big=1.0, ring=0.25):
    n = ns(1.6); out = np.zeros(n)
    a = thump(78 / big ** 0.2, 34, 0.05, 0.22 * big, 1.4, click=0.5, clp=1600); out[:len(a)] += a
    body = bp(wn(ns(0.3)), 140, 480, 2) * env(ns(0.3), 0.002, 0.06); out[:len(body)] += 0.85 * norm(body)
    g = grains(0.35, 380, 500, 3400, decay=0.1, gain_sd=0.6, lpf=4600); out[ns(0.006):ns(0.006) + len(g)] += 0.45 * norm(g)
    rs = reso(ns(0.6), (212, 347, 529), (0.18, 0.12, 0.08), (1, 0.5, 0.25)) * np.clip(tvec(ns(0.6)) / 0.002, 0, 1); out[:len(rs)] += ring * norm(rs)
    return phone(lp(out, 5500, 4), amt=0.7)
def grind(dur, lo=120, hi=1100):
    n = ns(dur); x = norm(scrape(dur, lo, hi, (18, 34))) + 0.7 * rumble(dur, 220, dur * 0.3, dur * 0.3)[:n]
    return norm(lp(x, 2800, 2) * swell(n, dur * 0.25, dur * 0.2))
def sub_hum(dur, f0=41.2):
    n = ns(dur); t = tvec(n); x = hum(dur, f0, harm=(1, 0.45, 0.3, 0.18, 0.1, 0.06), fcurve=lambda tt: f0 * (1 + 0.004 * np.sin(2 * np.pi * 0.3 * tt)), lpf=520)
    beat = 0.75 + 0.25 * np.sin(2 * np.pi * 1.1 * t) ** 2                # slow pressure throb
    return phone(x * beat * swell(n, 0.8, 0.6), amt=0.45)
def sonar(fc):
    n = ns(0.5); t = tvec(n); ping = np.sin(2 * np.pi * fc * t) * np.exp(-t / 0.09) + 0.25 * np.sin(2 * np.pi * fc * 2.01 * t) * np.exp(-t / 0.05)
    x = np.zeros(n); tk = tick(fc * 2.1, 0.012); x[:len(tk)] += 0.45 * tk; x += 0.8 * ping * np.clip(t / 0.002, 0, 1)
    return norm(lp(x, 6000))
def crack_hit():
    """the f1004 SHARP crack: transient stack + tearing micro-snaps + bone-rattling sub"""
    n = ns(2.2); out = np.zeros(n)
    c = bp(wn(ns(0.004)), 1800, 5600, 2) * env(ns(0.004), 0.0001, 0.001); out[:len(c)] += 2.2 * norm(c)
    for k in range(3):
        s_ = rock_snap(1.2 - 0.3 * k); j = ns(0.004 * k); out[j:j + len(s_)] += (1.0 - 0.2 * k) * s_
    r_ = rip(0.32, 90); out[ns(0.015):ns(0.015) + len(r_)] += 0.65 * r_
    sub = thump(58, 26, 0.08, 0.42, 2.0, click=0.6, clp=2200); out[:len(sub)] += 1.4 * sub
    return phone(lp(out, 6500, 4), drive=4.0, amt=0.8)
def spray(dur):
    n = ns(dur); t = tvec(n); x = lp(hp(pink(n), 1400, 2), 6000, 4) * (0.8 + 0.2 * np.sin(2 * np.pi * 17 * t))
    x += 0.4 * norm(bp(pink(n), 300, 1200, 2))
    return norm(x * np.clip(t / 0.01, 0, 1) * np.exp(-t / (dur * 0.55)))
def steel_clank(size=1.0, pan=0.0):
    n = ns(1.0); f = 310 / size ** 0.5
    ring = reso(n, (f, f * 2.37, f * 3.84, f * 5.9), (0.35, 0.22, 0.14, 0.08), (1, 0.7, 0.45, 0.25)) * np.clip(tvec(n) / 0.0008, 0, 1)
    th = thump(120 / size ** 0.3, 60, 0.025, 0.07 * size, 0.5, click=0.6, clp=2600)
    out = np.zeros(n); out += 0.55 * norm(ring) * env(n, 0.0005, 0.25); out[:len(th)] += 0.9 * th
    c = bp(wn(ns(0.01)), 2000, 5200, 2) * env(ns(0.01), 0.0002, 0.002); out[:len(c)] += 0.6 * norm(c)
    return phone(lp(out, 6500, 2), amt=0.4)
def wood_thunk():
    n = ns(0.5); x = reso(n, (190, 456, 741), (0.05, 0.02, 0.01), (1, 0.4, 0.15)) * np.clip(tvec(n) / 0.001, 0, 1)
    th = thump(110, 55, 0.03, 0.08, 0.5, click=0.3, clp=1400); out = np.zeros(n); out += 0.7 * norm(x); out[:len(th)] += th
    return norm(out)
def crank(dur, turns=2.5, teeth=12):
    """handwheel ratchet: pawl clicks at the wheel's tooth rate (eased like the keyed rotation) + metal groan of the gate lifting"""
    n = ns(dur); t = tvec(n); u = smooth(0, dur, t); ph = turns * teeth * u
    out = np.zeros(n); idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0]
    tk = tick(2300, 0.02)
    for i in idx:
        m = min(len(tk), n - i); out[i:i + m] += rng.uniform(0.5, 0.9) * tk[:m]
    gr = creak(dur, 14, 30, (180, 410, 760)); out[:len(gr)] += 0.35 * gr
    return norm(lp(out, 6000))
def jet_roar(dur):
    """explosive penstock jet: whoomp + roaring broadband (lp 6 kHz) + low pressure body, stereo"""
    n = ns(dur); t = tvec(n); out = np.zeros((n, 2))
    for ch in range(2):
        body = lp(brown(n), 520, 2); mid_ = bp(pink(n), 300, 2800, 2); hiss_ = bp(pink(n), 2200, 5200, 2)
        out[:, ch] = 1.0 * norm(body) + 0.8 * norm(mid_) * (0.85 + 0.15 * np.sin(2 * np.pi * 19 * t + ch)) + 0.28 * norm(hiss_)
    out *= np.clip(t / 0.03, 0, 1)[:, None]
    return lp(out / (np.abs(out).max() + 1e-9), 6000, 4)
def bucket_slam():
    n = ns(1.0); out = np.zeros(n)
    s_ = splash(1.2)[:n]; out[:len(s_)] += 0.8 * s_
    c = steel_clank(1.4); out[:len(c)] += 0.6 * c
    return norm(out)
WHEEL_W = lambda f: np.where(f < 1355, 0.0, 0.5 * smooth(1355, 1378, f) + 3.0 * smooth(1408, 1450, f))   # rev/s (dm_anim)
def turbine(f0, f1, buckets=18):
    """wheel whir from the keyed spin curve: bucket-pass AM noise + rising tonal whine"""
    n = ns(S_(f1) - S_(f0)); t = tvec(n); fr = f0 + t * 30.0; w = WHEEL_W(fr)
    bpf = buckets * w; ph = 2 * np.pi * np.cumsum(bpf) / SR
    am = 0.55 + 0.45 * np.sin(ph) ** 2
    nz = bp(pink(n), 350, 2400, 2) * am
    whine = np.sin(2 * np.pi * np.cumsum(4 * bpf + 1) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(8 * bpf + 2) / SR)
    x = (0.8 * norm(nz) + 0.35 * norm(lp(whine, 1800))) * np.clip(w / 3.5, 0, 1) ** 0.8
    return lp(x, 5500, 2)
def dynamo(f0, f1):
    """warm generator hum: spins up with the wheel to 50 Hz + harmonics"""
    n = ns(S_(f1) - S_(f0)); t = tvec(n); fr = f0 + t * 30.0; k = smooth(1410, 1460, fr)
    fcv = 18 + 32 * k; ph = 2 * np.pi * np.cumsum(fcv) / SR
    x = sum(a * np.sin((i + 1) * ph) for i, a in enumerate((1, 0.55, 0.42, 0.25, 0.14, 0.08)))
    x += 0.08 * bp(wn(n), 90, 600, 2)
    return phone(lp(x, 1100, 2) * k ** 0.7, amt=0.5)
def zap(dur, f_lo=300, f_hi=2600):
    """electric pulse zipping along a cable: buzzing sweep + crackle"""
    n = ns(dur); t = tvec(n); u = t / dur
    buzz = np.sign(np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, 1], [110, 240])) / SR)) * 0.5
    sw = whoosh(dur, f_lo, f_hi, lpf=4200, a=dur * 0.25, r=dur * 0.35)
    cr = grains(dur, 260, 1500, 4000, gain_sd=0.7, lpf=5200)[:n]
    x = 0.8 * sw + 0.25 * lp(buzz, 1600) * swell(n, dur * 0.2, dur * 0.3) + 0.3 * norm(cr) * swell(n, dur * 0.2, dur * 0.3)
    return norm(lp(x, 5600, 2))
def switch_click(f=2600):
    n = ns(0.2); x = np.zeros(n); c = tick(f, 0.008); x[:len(c)] += c
    th = thump(240, 140, 0.01, 0.02, 0.15, click=0.3, clp=2000); x[ns(0.004):ns(0.004) + len(th)] += 0.5 * th
    return norm(x)
def bulb_glow(dur=1.2, f=120):
    n = ns(dur); return norm(hum(dur, f, harm=(1, 0.4, 0.2), lpf=900) * env(n, 0.05, 0.5))

# ======================================================================== EVENTS (frames from dm_anim)
ORDER = [5, 0, 7, 1, 2, 6, 3, 4]; IMPACT = [13 + 11 * i for i in range(8)]
PLUG = [238 + 9 * k for k in range(6)]
ARROWS = [848 + 13 * k for k in range(8)]
CJET = [1004 + 2 * k for k in range(4)]
HOUSE_ON = [int(1505 + (0.02 + 0.92 * r / 7) * 40) for r in range(8)]
LAMP_ON = [int(1505 + (0.04 + 0.9 * r / 4) * 40) for r in range(5)]
PULSE0 = [1468 + 3 * k for k in range(6)]
# --- B1: boulder #1 falls from f1 (air whoosh), 8 splashes with sub-thuds, rising jets
place("sfx", whoosh(0.42, 900, 240, lpf=2400, a=0.25, r=0.06), S_(13) - 0.40, -12)
for i, f0 in enumerate(IMPACT):
    big = 1.15 if i == 0 else rng.uniform(0.8, 1.05); pan = float(np.clip(-0.35 + 0.1 * i, -0.4, 0.4))
    ev("hit" if i == 0 else "sfx", splash(big), f0, 0.0 if i == 0 else -2.0 + rng.uniform(-1, 1), pan); note(f0, f"boulder splash + sub-thud #{i + 1}")
# first jet punch on "It doesn't" (f135), the rest f148-170 (stagger 148+4g+2s), rising hiss -> shut by clay plugs
jh = jet_hiss(S_(300) - S_(134), roar=0.7); nj = len(jh); tt_ = tvec(nj); fr_ = 134 + tt_ * 30
lvl_j = np.interp(fr_, [134, 136, 148, 170, 214, 244, 256, 274, 292, 300], [-60, -14, -12, -6, -4, -6, -11, -18, -40, -60])
ev("sfx", st(jh * db(lvl_j), 0.5), 134); note(135, "first jet punch / pressurised hiss rises f135-214")
ev("sfx", whoosh(0.25, 300, 2200, lpf=4500, a=0.05, r=0.15), 134, -6); ev("sfx", whoosh(0.3, 250, 2400, lpf=4500, a=0.06, r=0.2), 147, -9)
for f_ in (152,):                                                              # "blasts": burst
    ev("sfx", jet_hiss(0.6, 0.9) * env(ns(0.6), 0.01, 0.25), f_, -6)
# --- B2: wet packed clay thuds; lake swell
for k, f0 in enumerate(PLUG):
    ev("sfx", clay_thud(1.0 + 0.1 * (k % 2)), f0, -1.5, -0.3 + 0.12 * k); note(f0, f"wet clay plug thud #{k + 1}")
lake = st(rumble(S_(420) - S_(236), 150, 2.5, 1.2), 0.6) + 0.35 * st(gurgle(S_(420) - S_(236), 120, 420, 4, 600), 0.4)
lake = lake * db(np.interp(236 + tvec(len(lake)) * 30, [236, 260, 344, 420], [-10, -6, -3, -6]))[:, None]
lay("amb", lake, 236, 420, -16)
note(236, "calm deep lake swell rises")
# --- B3: overtop rumble (f398-407), spill cascade, washout avalanche + low-end hit on "washes" (f444)
ev("sfx", st(rumble(S_(444) - S_(392), 120, 1.2, 0.05), 0.5), 392, -6); note(407, "overtop rumble")
spill = st(norm(bp(pink(ns(S_(456) - S_(400))), 250, 2400, 2) * swell(ns(S_(456) - S_(400)), 0.5, 0.3)), 0.6)
ev("sfx", lp(spill, 5500, 4), 400, -10)
ev("hit", concrete_thud(1.5, 0.1), 444, 0.0); ev("hit", st(rumble(1.8, 90, 0.005, 1.2), 0.3), 444, -2); note(444, "washout LOW-END HIT on 'washes'")
ev("sfx", avalanche(S_(513) - S_(444) + 0.6), 444, -1.0); note(444, "tumbling avalanche + surging washout roar f444-513")
for k in range(8):
    w0 = 444 + 3 * k
    for j in range(3): ev("sfx", stone_clack(rng.uniform(0.9, 1.4)), w0 + 4 + j * rng.integers(5, 11), -8 + rng.uniform(-3, 2), rng.uniform(-0.5, 0.5))
# --- B4: concrete rise + lock thud (f514-532/537), carved stone slide (spillway f526-548), channel rush (f598+)
ev("sfx", grind(S_(532) - S_(514), 110, 900), 514, -4); ev("hit", concrete_thud(1.1, 0.25), 532, -3); ev("sfx", concrete_thud(0.6, 0.15), 537, -14)
note(514, "concrete rise grind f514-532"); note(532, "concrete lock thud")
ev("sfx", grind(S_(549) - S_(526), 200, 1700), 526, -6); ev("sfx", stone_clack(2.0), 548, -6); ev("sfx", concrete_thud(0.7, 0.3), 549, -10)
note(542, "carved stone slide f526-549 (spillway opens)")
rush = st(river_bed(ns(S_(722) - S_(596)), seed=11)[:, 0], 0.5) * 0.7 + 0.5 * st(gurgle(S_(722) - S_(596), 300, 1400, 13, 3000), 0.5)
lay("amb", rush * db(fauto([(596, -40), (600, -40), (634, -2), (721, -4), (722, -60)])[ns(S_(596)):ns(S_(596)) + len(rush)])[:, None], 596, 760, -12, fade=0.8)
ev("sfx", whoosh(0.9, 200, 1600, lpf=3600, a=0.4, r=0.3), 598, -12); ev("sfx", splash(0.9), 626, -9); note(598, "channeled spillway water rush")
# --- B5: concrete courses, hydrostatic sub-hum, 8 sonar ticks, stress creak, the CRACK + spray
for f0, big in ((732, 1.0), (756, 1.05), (782, 1.15)):
    ev("sfx", grind(0.35, 140, 900), f0 - 10, -10); ev("sfx", concrete_thud(big, 0.25), f0, -2.5); note(f0, "concrete course thud")
sh_ = sub_hum(S_(1003) - S_(806)); ev("amb", st(sh_ * np.interp(tvec(len(sh_)), [0, S_(955) - S_(806), len(sh_) / SR], [0.7, 1.0, 1.35]), 0.2), 806, -6)
note(806, "hydrostatic sub-hum f806-1003")
for k, f0 in enumerate(ARROWS):
    ev("sfx", sonar(880 * 2 ** (k * 2 / 12)), f0, -9 + 0.4 * k, -0.2 + 0.05 * k); note(f0, f"sonar tick arrow #{k + 1}")
ev("sfx", creak(S_(1003) - S_(985), 10, 34, (150, 380, 820)), 985, -6); ev("sfx", creak(0.4, 16, 46, (230, 560, 1100)), 993, -10)
ev("sfx", st(rumble(S_(1004) - S_(955), 70, 1.0, 0.02), 0.3), 955, -12); note(985, "stress creak f985-1003")
ev("hit", crack_hit(), 1004, 0.0); note(1004, "SHARP bone-rattling crack")
for k, f0 in enumerate(CJET):
    ev("sfx", spray(S_(1086) - S_(f0)), f0, -5 - 1.5 * k, -0.3 + 0.2 * k)
note(1004, "spray hiss bursts f1004-1086")
# --- B6: massive concrete lock-in (gravity dam f1088-1186)
ev("sfx", grind(S_(1186) - S_(1088), 90, 700), 1088, -5); ev("sfx", concrete_thud(1.0, 0.2), 1088, -7)
ev("hit", concrete_thud(1.9, 0.35), 1186, 0.0); ev("hit", st(rumble(1.4, 80, 0.004, 0.8), 0.3), 1186, -4); note(1186, "MASSIVE concrete lock-in thud")
note(1088, "gravity dam grows f1088-1186")
# --- B7: steel/iron assembly, handwheel crank + gate lift, explosive jet, buckets, tailrace
for f0, size, pan in ((1262, 1.2, -0.3), (1264, 1.6, 0.0), (1266, 0.9, 0.2), (1280, 1.3, 0.25), (1282, 0.8, 0.1), (1288, 1.4, 0.3)):
    ev("sfx", steel_clank(size), f0, -5, pan); note(f0, "steel/iron assembly clank")
ev("sfx", grind(S_(1264) - S_(1242), 160, 1200), 1242, -10); ev("sfx", wood_thunk(), 1296, -9, 0.3); ev("sfx", wood_thunk(), 1300, -8, 0.4)
ev("sfx", crank(S_(1342) - S_(1284), 2.5, 10), 1284, -4); note(1284, "handwheel crank + gate lift f1284-1342")
ev("sfx", creak(S_(1345) - S_(1300), 9, 20, (140, 330, 690)), 1300, -9)
ev("hit", jet_roar(0.9) * env(ns(0.9), 0.008, 0.35)[:, None], 1350, 0.0); ev("hit", concrete_thud(1.2, 0.0), 1350, -6)
note(1350, "explosive roaring jet")
jr = jet_roar(S_(1560) - S_(1350) + 0.1); nr = len(jr); frr = 1350 + tvec(nr) * 30
ev("amb", jr * db(np.interp(frr, [1350, 1352, 1378, 1410, 1500, 1561], [-30, -3, -4, -9, -11, -13]))[:, None], 1350)
ev("hit", bucket_slam(), 1356, -2); ev("sfx", splash(1.0), 1358, -5); note(1356, "jet slams into the buckets + tailrace splash")
tr = st(river_bed(ns(S_(1560) - S_(1358) + 0.1), seed=21)[:, 1], 0.5)
ev("amb", tr * db(np.interp(1358 + tvec(len(tr)) * 30, [1358, 1366, 1560], [-40, -10, -12]))[:, None], 1358)
# --- B8: turbine whir -> warm dynamo, cable zips, light-switch clicks
ev("amb", st(turbine(1355, 1561), 0.5), 1355, -3); ev("amb", st(dynamo(1408, 1561), 0.2), 1408, -2)
note(1410, "turbine whir accelerates, warm dynamo hum f1410-1460")
for k, f0 in enumerate(PULSE0):
    ev("sfx", zap(38 / 30.0), f0, -8 - (k % 2) * 2, -0.4 + 0.15 * k); note(f0, "electrical pulse zips along the cable")
for i, f0 in enumerate(sorted(HOUSE_ON + LAMP_ON)):
    ev("sfx", switch_click(rng.uniform(2300, 3000)), f0, -9, rng.uniform(-0.3, 0.4)); ev("sfx", bulb_glow(0.8, 120), f0, -26)
    note(f0, "light-switch click")
log("events", len(EVENTS))

# ======================================================================== AMBIENCE: alpine river (level follows the story) + air
rb = river_bed(N, seed=5)
riv = fauto([(1, -9), (100, -9), (135, -10), (214, -12), (250, -17), (344, -19), (444, -15), (513, -17), (560, -19), (722, -21),
             (1003, -22), (1088, -23), (1350, -25), (1500, -21), (1545, -13), (1560, -9)])
BUS["amb"] += rb * db(riv)[:, None]
air = np.stack([lp(pink(N), 900, 2), lp(pink(N), 900, 2)], 1) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * tvec(N)))[:, None]
BUS["amb"] += norm(air) * db(-30)
log("ambience built")

# ======================================================================== SCORE (original, sparse): A minor tension -> C major wonder
def nf(m): return 440.0 * 2 ** ((m - 69) / 12)
def saw(f, n, hmax=24):
    t = tvec(n); ph = 2 * np.pi * f * t + rng.uniform(0, 6.28); return sum(((-1) ** (k + 1)) * np.sin(k * ph) / k for k in range(1, hmax + 1) if k * f < 6000)
def pad(midis, t0, t1, att=1.2, rel=1.5, bright=1.0, gain=-28, trem=0.0):
    n = ns(t1 - t0 + rel); t = tvec(n); out = np.zeros((n, 2))
    for m in midis:
        for ch, det in ((0, -5), (1, 5)): out[:, ch] += saw(nf(m) * 2 ** (det / 1200), n, 10) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t + ch))
    e = np.clip(t / att, 0, 1) * np.clip((t1 - t0 + rel - t) / rel, 0, 1)
    if trem: e = e * (1 - trem * 0.5 * (1 + np.sin(2 * np.pi * 6.5 * t)))
    place("mus", norm(lp(out * e[:, None], 850 * bright, 2)) * db(gain), t0)
def pluck(m, t0, gain=-30, dec=0.13, lpf=1500, pan=0.0):
    n = ns(0.6); t = tvec(n); f = nf(m); x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)) * env(n, 0.003, dec)
    place("mus", norm(lp(x, lpf)) * db(gain), t0, pan=pan)
def felt(m, t0, gain=-30, dec=1.6, pan=None):
    n = ns(dec * 2.5); t = tvec(n); f = nf(m); x = np.zeros(n)
    for k in range(1, 9):
        fk = k * f * math.sqrt(1 + 0.0004 * k * k)
        if fk > 5000: break
        x += (1 / k ** 1.3) * np.sin(2 * np.pi * fk * t) * np.exp(-t / (dec / k ** 0.7))
    x *= np.clip(t / 0.004, 0, 1); x += 0.08 * lp(wn(n), 900) * env(n, 0.001, 0.012)
    place("mus", norm(lp(x, 2800)) * db(gain), t0, pan=rng.uniform(-0.2, 0.2) if pan is None else pan)
def pulse(t0, gain=-28, f0=55, f1=40, dec=0.16):
    n = ns(dec * 4); x = np.sin(2 * np.pi * np.cumsum(np.interp(tvec(n), [0, dec * 4], [f0, f1])) / SR) * env(n, 0.004, dec)
    place("mus", phone(x, amt=0.5) * db(gain), t0)
def riser(t0, t1, gain=-26):
    n = ns(t1 - t0); t = tvec(n); pk_ = pink(n); u_ = (t / t[-1]) ** 2
    x = (lp(pk_, 600) * (1 - u_) + lp(pk_, 4200) * u_) * (t / t[-1]) ** 2.2
    tone = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, t[-1]], [110, 330])) / SR) * (t / t[-1]) ** 3
    place("mus", st(norm(norm(x) + 0.35 * tone), 0.6) * db(gain), t0)
Am, F, C, G, Dm, E, Fmaj9, Cadd9 = [45, 52, 57, 60], [41, 48, 53, 57], [48, 52, 55, 60], [43, 50, 55, 59], [38, 50, 53, 57], [40, 52, 56, 59], [41, 48, 55, 57, 64], [48, 55, 60, 62, 64]
# B1 tension: low A drone + soft heartbeat pulse that tightens when the jets blast
pad([33, 45, 52], 0.0, S_(214), att=1.5, rel=0.8, bright=0.6, gain=-30, trem=0.25)
t = S_(118); k = 0
while t < S_(212): pulse(t, -30 + min(3, k * 0.4)); pulse(t + 0.2, -34); k += 1; t += 0.72
# B2 calm lake: F -> C, sparse felt notes
pad(F, S_(215), S_(290), att=1.6, rel=0.8, bright=0.8, gain=-31); pad(C, S_(290), S_(350), att=1.0, rel=0.8, bright=0.8, gain=-31)
for f_, m in ((244, 69), (286, 72), (307, 76), (326, 74)): felt(m, S_(f_), gain=-32, dec=1.8)
# B3 tension into the washout (music cut 0.35 s before f444, then a low hit)
pad(Dm, S_(345), S_(444) - 0.35, att=0.8, rel=0.05, bright=0.8, gain=-30, trem=0.35); riser(S_(380), S_(444) - 0.35, gain=-28)
pulse(S_(444), -24, 48, 30, 0.5); pad([33, 40, 45], S_(450), S_(513), att=0.3, rel=0.5, bright=0.5, gain=-31)
# B4 rebuild: constructive pluck ostinato
BT = 60 / 96.0
for a_, b_, ch in ((S_(514), S_(565), Am), (S_(565), S_(611), F), (S_(611), S_(669), C), (S_(669), S_(722), G)): pad(ch, a_, b_, att=0.5, rel=0.5, bright=0.9, gain=-31)
t = S_(514); k = 0
while t < S_(720): pluck([57, 64, 60, 64][k % 4], t, gain=-32 if k % 2 else -30, dec=0.12, lpf=1400, pan=-0.15); k += 1; t += BT / 2
# B5 rising tension: pulses quicken with the arrows; cut 0.4 s before the crack
pad(Dm, S_(722), S_(842), att=0.6, rel=0.5, bright=0.8, gain=-31); pad(E, S_(842), S_(1004) - 0.4, att=0.6, rel=0.05, bright=0.9, gain=-30, trem=0.3)
t = S_(722); per = 0.80
while t < S_(1004) - 0.45:
    pulse(t, -30 + 3 * (t - S_(722)) / (S_(1004) - S_(722))); t += per; per = max(0.36, per * 0.975)
riser(S_(960), S_(1004) - 0.4, gain=-27)
pulse(S_(1004), -22, 46, 26, 0.7); pad([28, 40, 47], S_(1012), S_(1043), att=0.6, rel=0.6, bright=0.5, gain=-32)
# B6 solid: wide Am -> F -> C -> G, a weighted pulse on the lock-in
for a_, b_, ch in ((S_(1043), S_(1088), Am), (S_(1088), S_(1127), F), (S_(1127), S_(1167), C), (S_(1167), S_(1220), G)):
    pad(ch, a_, b_, att=0.7, rel=0.6, bright=1.0, gain=-30)
pulse(S_(1088), -27); pulse(S_(1186), -24, 52, 30, 0.45)
# B7 mechanical: muted 16th plucks, riser into the jet (cut 0.3 s before f1350)
for a_, b_, ch in ((S_(1220), S_(1284), Am), (S_(1284), S_(1350) - 0.3, Dm)): pad(ch, a_, b_, att=0.5, rel=0.05, bright=0.9, gain=-31)
BT2 = 60 / 100.0; t = S_(1222); k = 0
while t < S_(1350) - 0.35: pluck([45, 45, 52, 45][k % 4], t, gain=-31 if k % 4 == 0 else -34, dec=0.07, lpf=1100, pan=0.1); k += 1; t += BT2 / 4
riser(S_(1300), S_(1350) - 0.3, gain=-27); pulse(S_(1350), -23, 50, 28, 0.5)
pad(F, S_(1352), S_(1412), att=0.6, rel=0.5, bright=1.0, gain=-31)
# B8 wonder: C -> Fmaj9 -> Cadd9 bloom; a rising felt note on every light; swell on the payoff, thins into the loop
pad(C, S_(1412), S_(1460), att=0.8, rel=0.6, bright=1.0, gain=-30); pad(Fmaj9, S_(1460), S_(1505), att=0.6, rel=0.6, bright=1.1, gain=-29)
pad(Cadd9, S_(1505), DUR - 0.02, att=1.0, rel=0.4, bright=1.35, gain=-25)
pent = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 98, 100]
for i, f0 in enumerate(sorted(HOUSE_ON + LAMP_ON)): felt(pent[min(i, len(pent) - 1)], S_(f0), gain=-31 + 0.3 * i, dec=1.4, pan=-0.3 + 0.05 * i)
riser(S_(1490), S_(1505), gain=-30); felt(48, S_(1505), gain=-28, dec=2.8, pan=0.0); felt(36, S_(1505), gain=-29, dec=3.0, pan=0.0)
BUS["mus"] *= fauto([(1, 1.0), (1545, 1.0), (1560, 0.35)])[:, None]                 # thins into the f1 drone at the loop
log("score built")

# ======================================================================== shock-beat music cuts, VO, ducking
vo, vsr = sf.read(VO_PATH, dtype="float32"); assert vsr == SR and len(vo) == N
VO = np.stack([vo, vo], 1)
lv = 20 * np.log10(np.sqrt(np.maximum(uniform_filter1d(vo.astype(np.float64) ** 2, ns(0.03)), 0)) + 1e-9)
act = np.clip((lv + 46) / 14, 0, 1)
def smooth_ar(x, a, r):
    y = np.empty_like(x); s = 0.0; ka, kr = math.exp(-1 / (a * SR)), math.exp(-1 / (r * SR))
    for i in range(0, len(x), 48):
        v = x[i]; k_ = ka if v > s else kr; k_ = k_ ** 48; s = v + (s - v) * k_; y[i:i + 48] = s
    return y
act = smooth_ar(act, 0.04, 0.35)
dip = np.ones(N)
for f_, w_ in ((444, 0.35), (1004, 0.40), (1350, 0.30)):                            # music drops out right before each shock beat
    t1_ = S_(f_) - 0.01; t0_ = t1_ - w_
    dip = np.minimum(dip, np.interp(tvec(N), [0, t0_ - 0.03, t0_, t1_, t1_ + 0.01, DUR], [1, 1, db(-30), db(-30), 1, 1]))
BUS["mus"] *= dip[:, None]
# HF hiss guard on every water/whoosh/air layer: 4th-order lp at 7 kHz + gentle 9 kHz+ trim
for k in ("sfx", "amb", "hit"): BUS[k] = lp(BUS[k], 7000, 4).astype(np.float32)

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
def momentary(x): return -0.691 + 10 * np.log10(blocks(x, 0.4, 0.1) + 1e-12)
def tp(x): return 20 * np.log10(np.abs(ss.resample_poly(x, 4, 1, axis=0)).max() + 1e-12)
LV = lufs(VO); log("VO loudness", round(LV, 2), "LUFS (stereo-dup)")
def set_level(k, target):
    l = lufs(BUS[k]); BUS[k] *= db(target - l); return l
set_level("sfx", LV - 9.0); set_level("hit", LV - 4.0); set_level("amb", LV - 13.0); set_level("mus", LV - 13.0)
def duck2(x, lo_db, hi_db, xo=600):
    lo_ = ss.sosfiltfilt(ss.butter(4, xo, "low", fs=SR, output="sos"), x, axis=0); hi_ = x - lo_
    return lo_ * db(lo_db)[:, None] + hi_ * db(hi_db)[:, None]
M = duck2(BUS["mus"], -3.0 * act, -7.0 * act)                                     # subtle sidechain ducking
A = duck2(BUS["amb"], -3.0 * act, -7.0 * act)
S = duck2(BUS["sfx"], -2.0 * act, -6.0 * act)
H = duck2(BUS["hit"], -1.0 * act, -4.0 * act)
sp = act > 0.6
mv = momentary(VO); idx = np.arange(len(mv)) * ns(0.1) + ns(0.2); spb = sp[np.clip(idx, 0, N - 1)] & (mv > -40)
def clarity(bed): mb = momentary(bed); return (mv - mb)[spb]
# solve one static bed trim so the median speech-to-bed margin lands at 19 dB (VO always king)
trim = 0.0
for it in range(6):
    marg = clarity((M + A + S + H) * db(trim)); med = float(np.median(marg))
    log(f"clarity iter {it}: bed trim {trim:+.2f} dB -> median margin {med:.2f} dB")
    if abs(med - 19.0) < 0.2: break
    trim += med - 19.0
M, A, S, H = (x * db(trim) for x in (M, A, S, H))
BED = M + A + S + H
marg = clarity(BED); mdiff = clarity(M)
log("speech windows %d | VO-minus-bed dB: median %.1f p10 %.1f min %.1f | VO-minus-music median %.1f" % (spb.sum(), np.median(marg), np.percentile(marg, 10), marg.min(), np.median(mdiff)))
def limiter(x, ceil_db=-1.4, look=0.0025):
    os_ = 4; up = ss.resample_poly(x, os_, 1, axis=0); pk = np.abs(up).max(1); c = db(ceil_db)
    g = np.minimum(1.0, c / np.maximum(pk, 1e-9)); w = int(look * SR * os_)
    g = minimum_filter1d(g, 2 * w + 1); g = uniform_filter1d(g, w); g = g.reshape(-1, os_).min(1)[:len(x)]
    return x * g[:, None], 20 * np.log10(g.min())
MIX = VO + BED; gain = 0.0
for it in range(10):
    y, gr = limiter(MIX * db(gain)); L_ = lufs(y); T_ = tp(y)
    log(f"master iter {it}: gain {gain:+.2f} dB -> {L_:.2f} LUFS, TP {T_:.2f} dBTP, max GR {gr:.2f} dB")
    if abs(L_ + 15.5) < 0.05 and T_ <= -1.0: break
    gain += (-15.5 - L_)
y = np.clip(y, -1, 1)
edge = ns(0.015); ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, edge))       # 15 ms raised-cosine: exactly 0 at f1 and at the end of f1560
y[:edge] *= ramp[:, None]; y[-edge:] *= ramp[::-1][:, None]
assert len(y) == N
sf.write(FINAL, y.astype(np.float32), SR, subtype="PCM_24")
for k_, x in (("music", M), ("sfx", S), ("hits", H), ("amb", A), ("bed", BED)): sf.write(os.path.join(OUTD, f"stem_{k_}.wav"), (x * db(gain)).astype(np.float32), SR, subtype="FLOAT")
F_, P_ = ss.welch(BED[:, 0] + BED[:, 1], SR, nperseg=8192); log("bed energy above 8 kHz: %.4f %%" % (100 * P_[F_ > 8000].sum() / P_.sum()))
log("music stem in final mix: %.1f LUFS integrated | B8 payoff f1505-1549 momentary max %.1f LUFS" % (
    lufs(M * db(gain)), momentary((M * db(gain))[ns(S_(1505)):ns(S_(1549))]).max()))
log("edges: first sample %.2e, last sample %.2e" % (np.abs(y[0]).max(), np.abs(y[-1]).max()))
log("final integrated %.2f LUFS, TP %.2f dBTP, %d samples = %.4f s = %.2f frames" % (lufs(y), tp(y), len(y), len(y) / SR, len(y) / SR * 30))
json.dump({"log": LOG, "events": sorted(EVENTS)}, open(os.path.join(OUTD, "g5_audio_log.json"), "w"), indent=1)
