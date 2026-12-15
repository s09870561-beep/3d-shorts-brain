# Gate 7 (cave reel): original synthesized score + frame-exact Foley + storm/cave ambience, ducked under the LOCKED VO,
# hard-muted on "kill you" (f1090-1101), mastered to -15.5 LUFS / <= -1.5 dBTP. All sound generated here (no 3rd-party audio).
from g7c_engine import *
from g7c_engine import BUS
OUTD = os.path.join(T, "g7c_v2"); os.makedirs(OUTD, exist_ok=True)
BUS["ui"] = np.zeros((N, 2), np.float32)                 # v2: signature "fix complete" chime bus (lighter ducking)
BUS["hit"] = np.zeros((N, 2), np.float32)                # v2b: the BIG hits on their own bus (own level, never pulled down by Foley)
LOG = []
def log(*a): print("[g7c]", *a, flush=True); LOG.append(" ".join(str(x) for x in a))
TS = json.load(open(os.path.join(T, "cave_timestamps.json"), encoding="utf-8"))
EV = json.load(open(os.path.join(T, "cave_sfx_events.json")))
assert N == sf.info(os.path.join(D, "cave", "cave_vo.wav")).frames, N         # 1999 frames @30 fps == VO length exactly
def S_(f): return sec(f)
def auto(points, n0=0, n=N):
    tt = (np.arange(n) + n0) / SR; ps = np.array(points, dtype=float); return np.interp(tt, ps[:, 0], ps[:, 1])
def fauto(points):                     # automation given in FRAMES
    return auto([(S_(f), v) for f, v in points])
def st(x, w=0.0):                       # mono -> decorrelated-ish stereo
    if x.ndim == 2: return x
    d = ns(0.011); y = np.concatenate([np.zeros(d), x])[:len(x)]
    return np.stack([x * (1 - w) + y * w, y * (1 - w) + x * w], 1)

# ======================================================================== extra SFX designs (cave)
def wind_bed(n, seed=0, howl=True):
    """stereo storm: band-split pink noise with independent gusts + resonant howl whistles + sleet hiss (<8 kHz)."""
    r = np.random.default_rng(seed); t = tvec(n); out = np.zeros((n, 2))
    for ch in range(2):
        base = pink(n)
        lo = lp(base, 420, 2); mid = bp(base, 380, 1500, 2); hi = lp(hp(base, 1800, 2), 6500, 2)
        g1 = 0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t + r.uniform(0, 6) + 1.6 * np.sin(2 * np.pi * 0.037 * t + ch))
        g2 = 0.5 + 0.5 * np.sin(2 * np.pi * 0.23 * t + r.uniform(0, 6) + 2.2 * np.sin(2 * np.pi * 0.071 * t))
        x = 1.0 * norm(lo) * (0.6 + 0.4 * g1) + 0.8 * norm(mid) * g1 ** 1.5 + 0.35 * norm(hi) * g2 ** 2
        if howl:
            for fc, ph in ((410, 0.0), (560, 2.1), (760, 4.0)):
                wv = bp(wn(n), fc * 0.965, fc * 1.035, 2) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + ph + ch)) ** 3
                x += 0.55 * norm(wv) * g1
        out[:, ch] = x
    return out / (np.abs(out).max() + 1e-9)
def ice_shimmer(dur, rate=30, f_lo=2400, f_hi=5200):
    n = ns(dur); out = np.zeros(n + ns(0.5)); tt = 0.0
    while tt < dur:
        tt += rng.exponential(1 / rate); i = ns(tt)
        if tt >= dur: break
        m = ns(rng.uniform(0.12, 0.35)); x = tvec(m); f = rng.uniform(f_lo, f_hi)
        out[i:i + m] += rng.uniform(0.3, 1.0) * (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x / rng.uniform(0.04, 0.12))
    return norm(lp(out[:n], 7000, 2))
def rock_snap(big=1.0):
    n = ns(0.5); out = np.zeros(n)
    c = bp(wn(ns(0.006)), 1400, 5200, 2) * env(ns(0.006), 0.0002, 0.0015); out[:len(c)] += 1.6 * norm(c)
    g = grains(0.12, 1400, 700, 3800, decay=0.035, lpf=5200); out[:len(g)] += 0.9 * norm(g)
    th = thump(150 * big ** -0.3, 70, 0.02, 0.05 * big, 0.3, click=0.2, clp=1600); out[:len(th)] += 0.8 * big * th
    return norm(out)
def rip(dur=0.4, rate=60):
    """a crack tearing open: accelerating micro-snaps over dur."""
    n = ns(dur + 0.3); out = np.zeros(n); tt = 0.0
    while tt < dur:
        tt += rng.exponential(1 / (rate * (0.4 + 1.2 * tt / dur))); i = ns(tt)
        if tt >= dur: break
        s = rock_snap(rng.uniform(0.2, 0.6)); m = min(len(s), n - i); out[i:i + m] += rng.uniform(0.25, 0.8) * s[:m]
    return norm(out)
def groan(dur, f0=70, f1=55):
    n = ns(dur); t = tvec(n)
    f = np.interp(t, [0, dur], [f0, f1]) * (1 + 0.06 * np.sin(2 * np.pi * 3.3 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR; body = np.sin(ph) + 0.5 * np.sin(2 * ph + 0.4) + 0.25 * np.sin(3 * ph)
    fr = bp(wn(n), 180, 900, 2) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 7 * t)))
    return norm((norm(body) + 0.45 * norm(fr)) * swell(n, dur * 0.35, dur * 0.4))
def phone(x, drive=3.2, amt=0.6):
    """v2: phone-speaker translation -- saturate the sub (<160 Hz) and keep only its 110-380 Hz harmonics."""
    lo_ = lp(x, 160, 2); sat = np.tanh(drive * 1.4 * norm(lo_)); body = bp(sat, 140, 480, 2)
    return norm(norm(x) + amt * norm(body))
def boulder_hit(big=1.0):
    n = ns(1.6); out = np.zeros(n)
    a = thump(70 / big ** 0.2, 32, 0.07, 0.22 * big, 1.4, click=0.45, clp=1500); out[:len(a)] += a
    body = bp(wn(ns(0.35)), 120, 420, 2) * env(ns(0.35), 0.002, 0.07); out[:len(body)] += 0.9 * norm(body)
    deb = grains(0.7, 900, 300, 3600, decay=0.18, gain_sd=0.6, lpf=4800); out[ns(0.01):ns(0.01) + len(deb)] += 0.75 * norm(deb)
    sn = rock_snap(1.0); out[:len(sn)] += 0.5 * sn
    return phone(lp(out, 6000, 4), amt=0.7)
def tick(fc=2600, dec=0.03):
    n = ns(0.12); x = reso(n, (fc, fc * 1.53, fc * 2.31), (dec, dec * 0.6, dec * 0.4), (1, 0.5, 0.25)) + 0.4 * bp(wn(n), fc * 0.5, fc * 1.8) * env(n, 0.0003, 0.004)
    return norm(x * env(n, 0.0005, dec * 2))
def stone_clack(size=1.0):
    n = ns(0.45); f = 900 / size ** 0.4
    x = reso(n, (f, f * 1.59, f * 2.46, f * 3.3), (0.04, 0.025, 0.015, 0.01), (1, 0.6, 0.35, 0.2))
    th = thump(140 / size ** 0.3, 75, 0.025, 0.05 * size, 0.4, click=0.3, clp=1800); g = grains(0.09, 900, 500, 3400, decay=0.03, lpf=4200)
    out = np.zeros(n); out[:len(th)] += 0.9 * th; out[:n] += 0.55 * norm(x) * env(n, 0.0005, 0.05); out[:len(g)] += 0.35 * norm(g)
    return norm(out)
def scrape(dur=0.45, lo=350, hi=2600):
    n = ns(dur); t = tvec(n); am = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * rng.uniform(28, 55) * t + 3 * np.sin(2 * np.pi * 5 * t)))
    x = bp(wn(n), lo, hi, 2) * am + 0.6 * grains(dur, 300, 500, 3000, lpf=3600)[:n]
    return norm(x * swell(n, 0.04, dur * 0.35))
def drip_plink():
    n = ns(0.35); t = tvec(n); f0 = rng.uniform(900, 1400)
    b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.9 * (1 - np.exp(-t / 0.012)))) / SR) * np.exp(-t / 0.035)
    sp = bp(wn(n), 1500, 5000) * env(n, 0.0005, 0.01)
    return norm(b + 0.35 * norm(sp))
def chisel():
    n = ns(0.6); out = np.zeros(n)
    m = metal_ring((2860, 4120, 5480, 6900), decay=0.09, dur=0.5); out[:len(m)] += 0.7 * m
    th = thump(110, 60, 0.03, 0.07, 0.45, click=0.5, clp=2200); out[:len(th)] += 0.9 * th
    g = grains(0.3, 900, 600, 4000, decay=0.08, lpf=5200); out[ns(0.005):ns(0.005) + len(g)] += 0.6 * norm(g)
    return norm(out)
def creak(dur=0.25, r0=22, r1=55, body=(260, 640, 1180)):
    n = ns(dur); t = tvec(n); rate = np.interp(t, [0, dur * 0.5, dur], [r0, r1, r0 * 0.8])
    ph = np.cumsum(rate) / SR; imp = np.zeros(n); idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0]; imp[idx] = rng.uniform(0.5, 1.0, len(idx))
    ir = reso(ns(0.05), body, (0.012, 0.008, 0.005), (1, 0.6, 0.3))
    return norm(ss.fftconvolve(imp, ir)[:n] * swell(n, 0.03, 0.06))
def slam():
    n = ns(1.2); out = np.zeros(n)
    a = thump(95, 48, 0.035, 0.18, 1.0, click=0.6, clp=1800); out[:len(a)] += a
    k = wood_knock(165, 0.3); out[:len(k)] += 0.8 * k
    for i in range(5):
        c = click(rng.uniform(2200, 3400), 0.03); j = ns(0.02 + 0.03 * i); out[j:j + len(c)] += 0.18 * c * 0.7 ** i
    return phone(out, amt=0.65)
def trowel(dur=0.22):
    n = ns(dur); return norm(bp(wn(n), 900, 3800, 2) * swell(n, 0.02, dur * 0.6) * (0.7 + 0.3 * np.sin(2 * np.pi * 18 * tvec(n))))
def glass_tink():
    return bell([2630, 3940], dur=0.9, decay=0.22)
def ignite():
    n = ns(1.4); out = np.zeros(n)
    w = whoosh(0.9, 140, 900, lpf=2200, a=0.06, r=0.6); out[:len(w)] += w
    th = thump(80, 45, 0.05, 0.12, 0.8, click=0.1, clp=600); out[:len(th)] += 0.6 * th
    c = crackle(1.2, rate=260, decay=0.5); out[ns(0.05):ns(0.05) + len(c)] += 0.35 * c
    return norm(out)
def match_strike():
    n = ns(0.6); s = bp(wn(ns(0.14)), 2200, 6500, 2) * swell(ns(0.14), 0.01, 0.08)
    fz = bp(wn(n), 900, 4000, 2) * env(n, 0.06, 0.25); out = np.zeros(n); out[:len(s)] += norm(s); out += 0.45 * norm(fz)
    return norm(out)
def soft_pop(f=700):
    n = ns(0.15); t = tvec(n); return norm(np.sin(2 * np.pi * f * (1 + 0.5 * np.exp(-t / 0.01)) * t) * env(n, 0.002, 0.03))
def cloth(dur=0.7):
    n = ns(dur); t = tvec(n); x = lp(hp(wn(n), 200), 2400) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 6 * t))) * swell(n, 0.08, 0.25)
    return norm(x)
def steam_hiss(dur):
    n = ns(dur); t = tvec(n); x = lp(hp(pink(n), 1800, 2), 6500, 2) * (0.55 + 0.45 * np.sin(2 * np.pi * (30 / 36) * t) ** 2)
    return norm(x)
def radiant_hum(dur, f=73.4):
    n = ns(dur); return norm(hum(dur, f, harm=(1, 0.6, 0.35, 0.2), lpf=600) * swell(n, dur * 0.4, dur * 0.5))
def glint():
    return norm(bell([1760, 2637, 3520], dur=1.2, decay=0.35) * 0.8 + 0.2 * ice_shimmer(1.2, 18, 3000, 6000)[:ns(1.2)])

# ======================================================================== EVENTS (frame-exact from cave_sfx_events.json + the animation constants)
def ev(bus, x, f, g=0.0, pan=0.0): place(bus, x, S_(f), g, pan)
lands = EV["lands"]
# ---- HOOK S01: swoop into the cutaway + storm buffet (ambience carries the storm itself)
ev("sfx", whoosh(2.4, 180, 900, lpf=2600, a=0.6, r=0.9), 1, -11, -0.2)
cold = np.zeros(ns(1.6)); cs_ = rock_snap(0.9); cold[:len(cs_)] += cs_
gw = whoosh(0.7, 2400, 300, lpf=5200, a=0.012, r=0.6); cold[:len(gw)] += 0.8 * gw                 # wind slam
ish = ice_shimmer(0.9, 40); cold[ns(0.02):ns(0.02) + len(ish)] += 0.35 * ish
th_ = phone(thump(70, 34, 0.05, 0.25, 1.2, click=0.5, clp=1600), amt=0.7); cold[:len(th_)] += 0.9 * th_
place("hit", st(norm(cold), 0.4), 0.015, -1)                                                     # v2 COLD OPEN hit (also the loop landing)
inh = whoosh(1.15, 220, 3400, lpf=6500, a=1.1, r=0.02); place("sfx", st(inh, 0.5), DUR - 1.15, -9)   # v2 loop bridge: reverse inhale into f1
ev("sfx", st(whoosh(1.2, 900, 220, lpf=2400, a=0.15, r=0.8), 0.5), 44, -12)
# ---- S02 "freezing air": icy whoosh + crystalline shimmer + forming-ice crackle following the frost tongue
ev("sfx", st(whoosh(1.1, 900, 5200, lpf=6800, a=0.25, r=0.55), 0.6), 78, -9, -0.5)
ev("sfx", st(ice_shimmer(1.6, 36), 0.7), 82, -15, -0.2)
ev("sfx", grains(0.9, 160, 1800, 4200, decay=0.6, lpf=6000), 86, -19, 0.1)
# stone stress groan building under the cracks, then the cracks RIP (cut face cracks f91/92/93, ceiling f94-96, branches)
ev("sfx", groan(1.1, 78, 52), 84, -11)
for f_, p_ in ((91, -0.45), (92, 0.45), (93, 0.0), (94, -0.3), (95, 0.1), (96, 0.35)): ev("sfx", rip(0.38, 55), f_, -11 if f_ < 94 else -14, p_)
for f_, p_ in ((98, -0.3), (100, 0.2), (102, 0.4)): ev("sfx", rock_snap(0.5), f_, -14, p_)
# gravel trickling in warning (3 streams x 8 pebbles, f100.. landing ~22 frames later)
for si, p_ in ((0, -0.35), (1, 0.0), (2, 0.3)):
    for j in range(8):
        f0 = 100 + 3 * j + si
        ev("sfx", grains(0.05, 400, 1200, 3600, lpf=5000), f0 + 1, -27, p_)
        ev("sfx", tick(rng.uniform(2200, 3600), 0.012), f0 + 22, -24, p_)
# boulders: 3-frame tension creak, break-free snap, fall air, IMPACT (hero SLAB_0 = biggest) + debris
REL = {0: 126, 1: 115, 2: 118, 3: 128, 4: 131}
SLAB = {int(e["name"][-1]): e for e in lands if e["name"].startswith("SLAB_")}
for k, frel in REL.items():
    e = SLAB.get(k); fi = e["frame"] if e else frel + 21; px = pan_x(e["x"]) if e else 0.0; hero = k == 0
    ev("sfx", creak(0.12, 30, 70, (180, 420, 900)), frel - 3, -16, px)
    ev("sfx", rock_snap(0.9 if hero else 0.6), frel, -8 if hero else (-16 if frel < 120 else -12), px)
    ev("sfx", whoosh(0.55, 250, 1200, lpf=2200, a=0.35, r=0.12), frel + 4, -17 if hero else -21, px)
    ev("hit" if hero else "sfx", boulder_hit(1.4 if hero else 0.85), fi, 0 if hero else -6, px)
# hero touchdown: sub drop for the camera jolt + radial dust whoosh
ev("hit", phone(np.sin(2 * np.pi * np.cumsum(np.interp(tvec(ns(1.3)), [0, 1.3], [52, 28])) / SR) * env(ns(1.3), 0.004, 0.45), amt=0.9), 148, -4)
ev("sfx", st(whoosh(1.0, 1400, 260, lpf=2400, a=0.05, r=0.8), 0.8), 148, -13)
for e in lands:
    if e["name"].startswith("FXA_Splint"): ev("sfx", tick(rng.uniform(1800, 3200), 0.02), e["frame"], -18 - 6 * rng.random(), pan_x(e["x"]))
# ---- S03 pry slabs away (PRY + 4..13) and stone arches lock in
for k, fp in enumerate((196, 202, 208, 214, 220)): ev("sfx_in", scrape(0.42), fp + 2, -15, rng.uniform(-0.4, 0.2))
for e in lands:
    if e["name"].startswith("ARCH_"):
        key = e["frame"] >= 262
        ev("sfx_in", stone_clack(1.6 if key else rng.uniform(0.8, 1.15)), e["frame"], -6 if key else -17 - 3 * rng.random(), pan_x(e["x"]))
ev("sfx_in", groan(0.6, 64, 58), 266, -16)                                          # keystone settle grind
# ---- C2 groundwater: drips + trench chisel bites + chips + the drain stream
for fh in range(410, 522, 14): ev("sfx_in", drip_plink(), fh, -18, rng.uniform(-0.3, 0.3))
for fb in (452, 462, 472, 482): ev("sfx_in", chisel(), fb, -7, -0.2)
for e in lands:
    if e["name"].startswith("FXA_Chip"): ev("sfx_in", tick(rng.uniform(2400, 4000), 0.012), e["frame"], -24, pan_x(e["x"]))
# ---- C3 wind screams through the mouth -> wall rises course by course -> door slams -> window seats
ev("sfx", st(whoosh(2.2, 300, 1400, lpf=3000, a=0.5, r=1.2), 0.6), 640, -12, -0.3)          # gust front
for k, fl in enumerate((719, 725, 731, 739, 745, 751, 757, 765, 773, 778, 782, 786)):
    ev("sfx_in", stone_clack(1.4), fl, -9, 0.0); ev("sfx_in", trowel(0.2), fl + 3, -20, 0.1)
ev("sfx", creak(0.24, 18, 46), 783, -10, 0.15)
ev("hit", slam(), 790, -1, 0.1)
ev("hit", phone(thump(62, 30, 0.06, 0.3, 1.4, click=0.35, clp=1200), amt=0.85), 931, -5)            # "Big mistake": phone-audible low thud under the sting
ev("sfx", click(2800, 0.04), 793, -14, 0.1)                                             # latch
ev("sfx", scrape(0.3, 600, 2400), 802, -18, -0.1); ev("sfx", glass_tink(), 811, -12, -0.1); ev("sfx", wood_knock(320, 0.15), 811, -14, -0.1)
# ---- C4 hearth laid, firewood stacked, logs drop, match + IGNITION
for e in lands:
    if e["name"].startswith("HEARTH_Stone"): ev("sfx_in", stone_clack(1.25), e["frame"], -12, pan_x(e["x"]))
ev("sfx_in", wood_knock(150, 0.25), 875, -10); ev("sfx_in", thump(110, 60, 0.03, 0.08, 0.4), 875, -12)
for i in range(9): ev("sfx_in", wood_knock(rng.uniform(220, 420), 0.14), 865 + 2 * i, -19 - 2 * rng.random(), rng.uniform(-0.3, 0.3))
ev("sfx_in", thump(100, 55, 0.04, 0.1, 0.5, click=0.4), 884, -10); ev("sfx_in", wood_knock(190, 0.2), 884, -14)
ev("sfx_in", match_strike(), 879, -12, 0.15)
ev("sfx_in", ignite(), 887, -6)
# ---- C5 CO creeps (eerie gas hiss) ... dead silence f1090-1101 is enforced by the gate below
n_ = ns(S_(1089) - S_(962)); ev("amb", st(norm(lp(hp(pink(n_), 1100), 4200) * swell(n_, 2.0, 0.6)), 0.7), 962, -24)
# ---- C5 fix: bore the flue upward in 4 bites, break through, cap, intake hatch, the draft pulls
for k, fb in enumerate((1136, 1146, 1156, 1166)):
    ev("sfx_in", chisel(), fb, -8 + k, 0.0); ev("sfx_in", grains(0.5, 600, 400, 3000, decay=0.2, lpf=4200), fb + 2, -16, 0.0)
ev("hit", boulder_hit(0.8), 1175, -4); ev("sfx", st(whoosh(1.4, 250, 2200, lpf=3600, a=0.08, r=1.0), 0.6), 1175, -10)
ev("sfx", stone_clack(1.7), 1187, -8)
ev("sfx_in", scrape(0.25, 900, 3600), 1236, -16, 0.2); ev("sfx_in", metal_ring((620, 1460, 2350), decay=0.25, dur=0.8), 1241, -13, 0.2)
ev("sfx_in", st(whoosh(2.6, 150, 1100, lpf=1800, a=0.9, r=1.2), 0.5), 1270, -13)                # draft draws through the vent + flue
# ---- C6 "10 FEET" stat pop + thermal battery pulses
n_ = ns(0.9); ev("sfx", norm(lp(brown(n_), 600) * (tvec(n_) / tvec(n_)[-1]) ** 2.5), 1304, -14)
ev("hit", boulder_hit(0.7), 1331, -3); ev("sfx", glint(), 1331, -14)
for fpk in (1352, 1394, 1430, 1466): ev("sfx_in", radiant_hum(1.6, 73.4), fpk - 18, -20)
# ---- C7 finishing: gravel pour, floorboards, lime plaster, shelf dressing, wool rug, candles, kettle
ev("sfx_in", grains(1.0, 900, 500, 3200, decay=0.7, lpf=4200), 1496, -20)
for e in lands:
    if e["name"].startswith("FLOOR_P"): ev("sfx_in", wood_knock(rng.uniform(240, 360), 0.12), e["frame"], -21 - 3 * rng.random(), pan_x(e["x"]))
for i, f_ in enumerate(range(1600, 1630, 7)): ev("sfx_in", trowel(0.3), f_, -17, -0.3 + 0.15 * i)
for f_ in range(1594, 1599): ev("sfx_in", bell([rng.uniform(1900, 2600), rng.uniform(3000, 3600)], 0.5, 0.12), f_ + 4, -21, 0.25)   # tea set / bowl / lantern
for f_ in range(1599, 1613): ev("sfx_in", thump(180, 120, 0.01, 0.03, 0.12, click=0.6, clp=2400), f_ + 4, -24, 0.2)               # books
ev("sfx_in", cloth(0.7), 1673, -15); ev("sfx_in", thump(90, 60, 0.03, 0.06, 0.3, click=0.1, clp=500), 1693, -16)
for k, f_ in enumerate((1703, 1706, 1709)): ev("sfx_in", norm(bp(wn(ns(0.2)), 700, 3000) * env(ns(0.2), 0.01, 0.06)), f_, -29, -0.3 + 0.3 * k)
ev("sfx_in", metal_ring((420, 1150, 2010), decay=0.4, dur=1.0), 1712, -13); ev("sfx_in", grains(0.25, 400, 1500, 3800, decay=0.1), 1714, -22)
# ---- camera moves: subtle whooshes on the big crane / dive / orbit moves
for f_, d_, a_, b_ in ((1140, 1.2, 200, 900), (1745, 1.4, 250, 1100), (1789, 1.3, 1000, 250), (1939, 2.0, 250, 900)):
    ev("sfx", st(whoosh(d_, a_, b_, lpf=2400, a=d_ * 0.5, r=d_ * 0.45), 0.5), f_, -18)
# ---- UI accents: peach callouts glint in
def chime(final=False):
    notes = (81, 86, 90 if final else 89); n = ns(2.4 if final else 1.6); out = np.zeros((n, 2))
    for i, m in enumerate(notes):
        f = 440.0 * 2 ** ((m - 69) / 12); nn = n - ns(0.075 * i); tt_ = tvec(nn)
        x = (np.sin(2 * np.pi * f * tt_) + 0.35 * np.sin(2 * np.pi * f * 2.0 * tt_) * np.exp(-tt_ / 0.25) + 0.12 * np.sin(2 * np.pi * f * 3.01 * tt_) * np.exp(-tt_ / 0.12))
        x *= np.clip(tt_ / 0.003, 0, 1) * np.exp(-tt_ / (0.8 if final else 0.38))
        pan = (-0.25, 0.0, 0.25)[i]; a = (pan + 1) * np.pi / 4
        out[ns(0.075 * i):, 0] += x * math.cos(a); out[ns(0.075 * i):, 1] += x * math.sin(a)
    return out / (np.abs(out).max() + 1e-9)
W_ = TS["words"]
def word_end(txt, near):
    c = [w for w in W_ if w["word"].strip(".,!?").lower() == txt and abs(w["frame_start"] - near) < 40]
    return min(c, key=lambda w: abs(w["frame_start"] - near))["frame_end"] if c else near
for txt, near in (("arch", 271), ("trench", 487), ("door", 797), ("flue", 1174), ("plaster", 1618)):      # no rug chime: "Outside" follows with no gap
    place("ui", chime(), S_(word_end(txt, near)), 0.0)
place("ui", chime(final=True), S_(word_end("home", 1981) + 3), 1.5)
log("SFX events placed")

# ======================================================================== AMBIENCE
storm = wind_bed(N, seed=7)
# storm level (dB, frames): roaring hook -> recedes into the cutaway -> exterior S04/S05 + screaming gust -> door seals -> dies;
# S10 blizzard buries the cliff -> muffled inside the cozy room -> rises back to the f1 level for a seamless loop
lvl = fauto([(1, -12), (60, -12), (100, -24), (190, -32), (480, -32), (530, -24), (600, -22), (640, -17), (656, -12), (690, -15), (720, -19),
             (789, -19), (791, -27), (849, -30), (862, -60), (1695, -60), (1702, -34), (1745, -18), (1788, -17), (1792, -26), (1930, -28), (1975, -14), (1999, -12)])
muff = fauto([(1, 0), (70, 0), (110, 1), (520, 1), (560, 0), (785, 0), (791, 1), (1700, 1), (1702, 0), (1789, 0), (1793, 1), (1950, 1), (1990, 0), (1999, 0)])
storm_m = np.stack([lp(storm[:, c], 520, 2) for c in range(2)], 1)
BUS["amb"] += (storm * (1 - muff)[:, None] + storm_m * 1.6 * muff[:, None]) * db(lvl)[:, None]
# sleet ticking on the exterior (hook + S10/S12)
sleet = np.stack([grains(DUR, 140, 2200, 4200, gain_sd=0.6, lpf=6500)[:N], grains(DUR, 140, 2200, 4200, gain_sd=0.6, lpf=6500)[:N]], 1)
BUS["amb"] += norm(sleet) * db(fauto([(1, -27), (70, -27), (100, -70), (1700, -70), (1745, -27), (1789, -27), (1795, -70), (1950, -70), (1990, -27), (1999, -27)]))[:, None]
# cave room tone (stone, very low) once inside
room = np.stack([lp(brown(N), 160, 2), lp(brown(N), 160, 2)], 1)
BUS["amb"] += room * db(fauto([(1, -48), (100, -38), (1700, -38), (1999, -44)]))[:, None]
# drain stream: trickle/gurgle while water flows (f505-832), up-close during the S04 glide
g_ = gurgle(S_(834) - S_(505), 250, 1200, 11, 2600); i0_ = ns(S_(505)); n_ = min(len(g_), N - i0_)
gur = np.zeros((N, 2)); gur[i0_:i0_ + n_, 0] = g_[:n_]; gur[i0_:i0_ + n_, 1] = np.roll(g_, ns(0.013))[:n_]
BUS["amb"] += gur * db(fauto([(505, -60), (520, -26), (540, -22), (600, -24), (660, -30), (800, -30), (832, -70)]))[:, None]
# fire: crackle + low roar from ignition; swells when the draft feeds it (f1272+); bright & close in the cozy payoff
fire = np.stack([norm(grains(DUR, 110, 900, 3800, gain_sd=0.7, lpf=5600)[:N]), norm(grains(DUR, 110, 900, 3800, gain_sd=0.7, lpf=5600)[:N])], 1)
roar = np.stack([lp(brown(N), 300, 2), lp(brown(N), 300, 2)], 1)
pops = np.zeros((N, 2)); tt = S_(890)
while tt < DUR - 0.2:
    tt += rng.exponential(0.9); p_ = rock_snap(0.25); i = ns(tt); m = min(len(p_), N - i)
    if m > 0: pops[i:i + m, rng.integers(2)] += p_[:m] * rng.uniform(0.3, 0.8)
fl_ = fauto([(1, -90), (886, -90), (890, -22), (930, -25), (960, -28), (1089, -30), (1272, -27), (1300, -21), (1700, -24), (1702, -38), (1789, -38),
             (1792, -21), (1940, -22), (1999, -36)])
BUS["amb"] += (fire * 0.8 + roar * 1.2 + pops * 0.5) * db(fl_)[:, None]
# kettle steam hiss + faint whistle bloom on "steams" (f1824)
n_ = ns(DUR - S_(1790)); sh = steam_hiss(DUR - S_(1790))
wh = np.sin(2 * np.pi * np.cumsum(1960 * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * tvec(n_)))) / SR) * (lp(wn(n_), 40) * 8 + 0.6)
i0_ = ns(S_(1790)); m_ = min(len(sh), N - i0_)
stm = np.zeros((N, 2)); stm[i0_:i0_ + m_, 0] = sh[:m_]; stm[i0_:i0_ + m_, 1] = np.roll(sh, ns(0.009))[:m_]
whs = np.zeros(N); whs[i0_:i0_ + m_] = norm(wh)[:m_]
BUS["amb"] += stm * db(fauto([(1790, -70), (1800, -30), (1824, -25), (1999, -30)]))[:, None]
BUS["amb"] += st(whs * db(fauto([(1, -90), (1818, -90), (1836, -40), (1880, -42), (1930, -90)])), 0.4)
log("ambience built")

# ======================================================================== SCORE (original): D minor -> D major home cadence
def nf(m): return 440.0 * 2 ** ((m - 69) / 12)
def saw(f, n, hmax=24):
    t = tvec(n); ph = 2 * np.pi * f * t + rng.uniform(0, 6.28); return sum(((-1) ** (k + 1)) * np.sin(k * ph) / k for k in range(1, hmax + 1) if k * f < 6000)
def pad(midis, t0, t1, att=1.2, rel=1.5, bright=1.0, gain=-28, trem=0.0):
    n = ns(t1 - t0 + rel); t = tvec(n); out = np.zeros((n, 2))
    for m in midis:
        for ch, det in ((0, -5), (1, 5)):
            f = nf(m) * 2 ** (det / 1200); out[:, ch] += saw(f, n, 10) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t + ch))
    e = np.clip(t / att, 0, 1) * np.clip((t1 - t0 + rel - t) / rel, 0, 1)
    if trem: e = e * (1 - trem * 0.5 * (1 + np.sin(2 * np.pi * 7.5 * t)))
    out = lp(out * e[:, None], 850 * bright, 2); place("mus", norm(out) * db(gain), t0)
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
def taiko(t0, gain=-24):
    n = ns(0.9); a = thump(92, 52, 0.04, 0.16, 0.9, click=0.35, clp=900); s = bp(wn(n), 150, 700) * env(n, 0.001, 0.04)
    place("mus", norm(a + 0.3 * norm(s)) * db(gain), t0)
def braam(midis, t0, dur=2.2, gain=-20, peak=1600):
    n = ns(dur); t = tvec(n); out = np.zeros((n, 2))
    for m in midis:
        for ch, det in ((0, -9), (1, 9)): out[:, ch] += saw(nf(m) * 2 ** (det / 1200), n, 30)
    lo_, mid_, hi_ = lp(out, 240, 2), lp(out, 650, 2), lp(out, peak, 2)          # smooth sweep = crossfade of 3 static filters
    w = np.interp(t, [0, 0.12, dur * 0.45, dur], [0.0, 2.0, 1.0, 0.0])
    y = lo_ * np.clip(1 - w, 0, 1)[:, None] + mid_ * np.clip(1 - np.abs(w - 1), 0, 1)[:, None] + hi_ * np.clip(w - 1, 0, 1)[:, None]
    place("mus", norm(y * env(n, 0.02, dur * 0.35)[:, None]) * db(gain), t0)
def sub_hit(t0, gain=-20, f0=55, f1=30, dec=0.6):
    n = ns(dec * 3); x = np.sin(2 * np.pi * np.cumsum(np.interp(tvec(n), [0, dec * 3], [f0, f1])) / SR) * env(n, 0.003, dec)
    x[:ns(0.01)] += 0.25 * bp(wn(ns(0.01)), 1800, 4200) * env(ns(0.01), 0.0002, 0.002)     # attack click: readable on phones
    place("mus", phone(x, amt=0.55) * db(gain), t0)
def riser(t0, t1, gain=-24):
    n = ns(t1 - t0); t = tvec(n); pk_ = pink(n); u_ = (t / t[-1]) ** 2
    x = (lp(pk_, 700) * (1 - u_) + lp(pk_, 5200) * u_) * (t / t[-1]) ** 2.2
    tone = np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, t[-1]], [110, 440])) / SR) * (t / t[-1]) ** 3
    place("mus", st(norm(norm(x) + 0.35 * tone), 0.6) * db(gain), t0)
Dm, Bb, F, C, Gm, A7, Dmaj, G, Asus = [50, 53, 57, 62], [46, 50, 53, 58], [53, 57, 60, 65], [48, 52, 55, 60], [43, 50, 55, 58], [45, 52, 55, 61], [50, 54, 57, 62], [43, 50, 55, 59], [45, 50, 52, 57]
# --- HOOK (0-6.33 s): dark sub drone + tense cluster swelling into the crack, braam on the hero impact (after a 0.4 s music cut)
n_ = ns(4.45); place("mus", st(norm(np.sin(2 * np.pi * 36.71 * tvec(n_)) + 0.5 * np.sin(2 * np.pi * 55.0 * tvec(n_))) * swell(n_, 0.8, 0.05), 0.3) * db(-24), 0.0)
pad([50, 51, 57], 0.3, 4.4, att=2.6, rel=0.05, bright=0.8, gain=-27, trem=0.35)
riser(2.6, 4.45, gain=-24)
braam([26, 38, 45, 50], S_(148), dur=2.6, gain=-17, peak=1500); sub_hit(S_(148), -16, 50, 26, 0.7)
pad([38, 45, 50], S_(150), S_(190), att=0.8, rel=0.6, bright=0.5, gain=-31)
# --- C1 fix (6.33-14.6): constructive pulse, keystone lift on "stone arch" (8.8 s), darker on "but groundwater"
BPM = 92.0; BT = 60 / BPM; t0 = S_(191)
for a_, b_, ch in ((t0, t0 + 4 * BT, Dm), (t0 + 4 * BT, S_(265), Bb), (S_(265), S_(326), F), (S_(326), S_(439), Dm)):
    pad(ch, a_, b_, att=0.5 if a_ < S_(326) else 1.2, rel=0.9, bright=1.1 if a_ < S_(326) else 0.8, gain=-28)
t = t0; k = 0
while t < S_(326):
    pluck(38 if k % 8 not in (3, 7) else 45, t, gain=-28 if k % 2 == 0 else -31, dec=0.16, lpf=900); k += 1; t += BT / 2
for b in range(0, 12): taiko(t0 + b * 2 * BT, gain=-27 if b % 2 else -25)
for m in F: felt(m + 12, S_(265) + rng.uniform(0, 0.01), gain=-30, dec=2.2)
felt(41, S_(265), gain=-29, dec=2.6); sub_hit(S_(265), -24, 70, 41, 0.4)
# --- C2 water (14.6-19.4): rippling felt arpeggio, glint on "drain trench", gentle lift on "stays dry"
arp = [50, 57, 62, 64, 65, 64, 62, 57]; t = S_(439); i = 0
while t < S_(584):
    felt(arp[i % 8], t, gain=-35 if i % 4 else -33, dec=0.9); i += 1; t += BT / 2
pad(Dm, S_(439), S_(510), att=1.0, rel=1.0, bright=0.9, gain=-31); pad(Bb, S_(510), S_(584), att=1.0, rel=1.0, bright=0.9, gain=-31)
pad(F, S_(584), S_(626), att=0.8, rel=0.6, bright=1.1, gain=-29); felt(65, S_(597), gain=-31, dec=1.8); felt(69, S_(604), gain=-32, dec=1.8)
# --- C3 wind screams (20.9-23.5): tremolo dissonance + rising -> wall build rhythm (23.5-26.3) -> DOOR SLAM hit -> wind dies
pad([50, 51, 56], S_(626), S_(706), att=0.6, rel=0.4, bright=1.0, gain=-28, trem=0.6); riser(S_(630), S_(656), gain=-25)
for f_ in (656,): sub_hit(S_(f_), -24, 60, 36, 0.5)
pad(Dm, S_(706), S_(790), att=0.4, rel=0.15, bright=1.0, gain=-28); pad([38, 45], S_(706), S_(790), att=0.4, rel=0.15, bright=0.6, gain=-29)
for fl in (719, 731, 745, 757, 773, 782): taiko(S_(fl), gain=-24)
t = S_(706); k = 0
while t < S_(788):
    pluck(50 if k % 4 != 2 else 53, t, gain=-30, dec=0.12, lpf=1100); k += 1; t += BT / 2
braam([38, 45, 50], S_(790), dur=1.8, gain=-21, peak=1200); sub_hit(S_(790), -21, 60, 32, 0.5)
pad([45, 50, 57], S_(796), S_(869), att=1.5, rel=1.2, bright=0.7, gain=-32)
# --- C4 fire (28.9-31.0): warm F -> C swell ... "Big mistake" cut + low dissonant sting
pad(F, S_(869), S_(905), att=1.0, rel=0.3, bright=1.2, gain=-28); pad(C, S_(905), S_(929), att=0.5, rel=0.08, bright=1.2, gain=-28)
for i, m in enumerate((65, 69, 72, 69)): felt(m, S_(872) + i * BT, gain=-31, dec=1.5)
n_ = ns(0.45); place("mus", st(norm(lp(pink(n_), 2500) * (tvec(n_) / tvec(n_)[-1]) ** 3), 0.5) * db(-34), S_(911))      # reverse swell into the cut
braam([26, 27, 38, 39], S_(931), dur=2.0, gain=-23, peak=700); sub_hit(S_(931), -19, 48, 28, 0.6)
# --- C5 CO (32.0-37.5): creeping drone + heartbeat + glassy beating harmonics; HARD SILENCE on "kill you" (gate below)
n_ = ns(S_(1089) - S_(950)); tt_ = tvec(n_)
dr = np.sin(2 * np.pi * 36.71 * tt_) + 0.45 * np.sin(2 * np.pi * 51.91 * tt_) + 0.25 * np.sin(2 * np.pi * 1760 * tt_) * np.sin(2 * np.pi * 1767 * tt_) * 0.6
place("mus", st(norm(dr * swell(n_, 3.0, 0.05)), 0.4) * db(-25), S_(950))
t = S_(962); k = 0
while t < S_(1089) - 0.3:
    sub_hit(t, -25 + min(4, k * 0.4), 58, 40, 0.18); sub_hit(t + 0.22, -29 + min(4, k * 0.4), 52, 38, 0.15); k += 1; t += 0.78
pad([50, 51], S_(1102), S_(1126), att=0.6, rel=0.5, bright=0.6, gain=-33)
# --- C5 fix (37.5-44.1): driving rebuild ostinato, breakthrough hit, draft lift, riser into "10 FEET"
BT2 = 60 / 96.0; t = S_(1126); k = 0
for a_, b_, ch in ((S_(1126), S_(1175), Dm), (S_(1175), S_(1222), Bb), (S_(1222), S_(1272), F), (S_(1272), S_(1324), C)):
    pad(ch, a_, b_, att=0.4, rel=0.5, bright=1.15, gain=-28)
while t < S_(1318):
    pluck([38, 38, 45, 38, 41, 38, 45, 48][k % 8], t, gain=-28 if k % 2 == 0 else -31, dec=0.14, lpf=1000); k += 1; t += BT2 / 2
for b in range(0, 18): taiko(S_(1126) + b * 2 * BT2, gain=-26 if b % 2 else -24)
sub_hit(S_(1175), -22, 62, 38, 0.4); riser(S_(1300), S_(1323), gain=-29)
for f_ in (265, 481, 1161, 1600, 1981): riser(S_(f_) - 0.55, S_(f_) - 0.03, gain=-31)            # v2: half-second build into each payoff
# --- C6 "10 FEET" (44.3-49.8): big warm hit + slow warm pads, thermal pulses
braam([34, 46, 53, 58], S_(1331), dur=2.4, gain=-21, peak=1300); sub_hit(S_(1331), -18, 55, 30, 0.8)
for m in (58, 62, 65, 70): felt(m, S_(1331) + rng.uniform(0, 0.01), gain=-29, dec=2.6)
for a_, b_, ch in ((S_(1345), S_(1394), Bb), (S_(1394), S_(1435), F), (S_(1435), S_(1494), C)): pad(ch, a_, b_, att=1.4, rel=1.2, bright=1.2, gain=-29)
# --- C7 finishing (49.8-56.7): light felt melody + pulse, brightening on "bright lime plaster"
mel = [(1494, 69), (1505, 67), (1517, 65), (1537, 64), (1567, 65), (1585, 69), (1601, 72), (1618, 74), (1636, 72), (1668, 69), (1688, 74)]
for f_, m in mel: felt(m, S_(f_), gain=-30, dec=1.4, pan=0.15)
for a_, b_, ch in ((S_(1494), S_(1537), F), (S_(1537), S_(1567), C), (S_(1567), S_(1601), Dm), (S_(1601), S_(1668), Bb), (S_(1668), S_(1702), C)):
    pad(ch, a_, b_, att=0.8, rel=0.8, bright=1.3, gain=-29)
t = S_(1494); k = 0
while t < S_(1700):
    pluck([50, 57, 53, 57][k % 4], t, gain=-31, dec=0.1, lpf=1800, pan=-0.15); k += 1; t += BT2 / 2
# --- S10 blizzard outside (56.7-59.6): music recedes to a low Dm bed under the storm
pad([38, 45, 50, 53], S_(1702), S_(1790), att=1.0, rel=1.0, bright=0.6, gain=-31)
# --- S11 inside (59.6-64.6): warm D major home theme
for a_, b_, ch in ((S_(1790), S_(1855), Dmaj), (S_(1855), S_(1907), G), (S_(1907), S_(1940), Asus)): pad(ch, a_, b_, att=1.2, rel=1.2, bright=1.3, gain=-28)
home = [(1790, 62), (1800, 66), (1810, 69), (1824, 74), (1855, 71), (1865, 67), (1877, 74), (1907, 73), (1917, 69)]
for f_, m in home: felt(m, S_(f_), gain=-29, dec=1.8, pan=0.1)
for f_ in (1790, 1855, 1907): felt(38 if f_ != 1855 else 43, S_(f_), gain=-30, dec=2.6, pan=0.0)
# --- S12 (64.6-66.6): "That's how a cave becomes a HOME" -> D major cadence on f1981, tail sinks into the storm (loop)
pad(Asus, S_(1940), S_(1979), att=0.8, rel=0.2, bright=1.2, gain=-28); pad(Dmaj + [69], S_(1981), DUR - 0.05, att=0.15, rel=0.05, bright=1.35, gain=-27)
for m in (62, 66, 69, 74): felt(m, S_(1981) + rng.uniform(0, 0.012), gain=-27, dec=2.8)
felt(38, S_(1981), gain=-27, dec=3.0); sub_hit(S_(1981), -26, 60, 38, 0.6)
log("score built")

# ======================================================================== interior reverb, VO, ducking, silence gate, loop edges
n = ns(0.6); t = tvec(n); ir = np.stack([lp(wn(n), 4200) * np.exp(-t / 0.13), lp(wn(n), 4200) * np.exp(-t / 0.13)], 1); ir[0] = 1.0
wet = np.stack([ss.fftconvolve(BUS["sfx_in"][:, c], ir[:, c])[:N] for c in range(2)], 1)
fol = BUS["sfx_in"] + 0.08 * wet / (np.abs(ir).sum(0).mean() ** 0.5)
fol = fol + 0.45 * bp(fol, 2000, 5200, 2)                                          # v2: crisper presence on the build Foley
mid_, side_ = (fol[:, 0] + fol[:, 1]) / 2, (fol[:, 0] - fol[:, 1]) / 2; side_ *= 1.45
fol = np.stack([mid_ + side_, mid_ - side_], 1)                                    # v2: wider
BUS["sfx"] += fol * db(3.5)
vo, vsr = sf.read(os.path.join(D, "cave", "cave_vo.wav"), dtype="float32"); assert vsr == SR
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]; VO = np.stack([vo, vo], 1)
lv = 20 * np.log10(np.sqrt(uniform_filter1d(vo.astype(np.float64) ** 2, ns(0.03))) + 1e-9)
act = np.clip((lv + 46) / 14, 0, 1)
def smooth_ar(x, a, r):
    y = np.empty_like(x); s = 0.0; ka, kr = math.exp(-1 / (a * SR)), math.exp(-1 / (r * SR))
    for i in range(0, len(x), 48):
        v = x[i]; k = ka if v > s else kr; k = k ** 48; s = v + (s - v) * k; y[i:i + 48] = s
    return y
act = smooth_ar(act, 0.04, 0.35)
ds = TS["dead_silence_kill_you"]; GATE0, GATE1 = ds["t_start"], ds["t_end"]
gate = np.interp(tvec(N), [0, GATE0 - 0.015, GATE0, GATE1, GATE1 + 0.6, DUR], [1, 1, 0, 0, 1, 1])
dip = np.ones(N)
for f_ in (790, 931, 1175, 1331):
    t1_ = S_(f_) - 0.02; t0_ = t1_ - 0.26
    dip = np.minimum(dip, np.interp(tvec(N), [0, t0_ - 0.03, t0_, t1_, t1_ + 0.01, DUR], [1, 1, db(-22), db(-22), 1, 1]))
dip_all = np.ones(N)
for f_ in (931, 1175, 1331):
    t1_ = S_(f_) - 0.02; t0_ = t1_ - 0.26
    dip_all = np.minimum(dip_all, np.interp(tvec(N), [0, t0_ - 0.03, t0_, t1_, t1_ + 0.01, DUR], [1, 1, db(-22), db(-22), 1, 1]))
for k in ("mus", "amb"): BUS[k] = BUS[k] * dip[:, None]
for k in ("sfx", "ui"): BUS[k] = BUS[k] * dip_all[:, None]
for k in ("sfx", "amb", "mus", "ui", "hit"): BUS[k] = BUS[k] * gate[:, None]
BUS["mus"] *= np.interp(tvec(N), [0, 0.02, DUR - 0.9, DUR], [0, 1, 1, 0.15])[:, None]    # music tail sinks into the storm at the loop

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
def momentary(x): return -0.691 + 10 * np.log10(blocks(x, 0.4, 0.1) + 1e-12)
def tp(x): return 20 * np.log10(np.abs(ss.resample_poly(x, 4, 1, axis=0)).max() + 1e-12)
LV = lufs(VO); log("VO loudness", round(LV, 2), "LUFS (stereo-dup)")
def set_level(k, target):
    l = lufs(BUS[k]); BUS[k] *= db(target - l); return l
set_level("mus", LV - 10.0); set_level("sfx", LV - 10.0); set_level("amb", LV - 15.0); set_level("ui", LV - 17.0); set_level("hit", LV - 7.0)
hook = np.interp(tvec(N), [0, S_(190), S_(200), DUR], [1, 1, 0, 0])               # hook SFX punch through harder
def duck2(x, lo_db, hi_db, xo=600):
    """split-band sidechain ducking: speech band (> xo Hz) dips hard under the VO, the low end (weight/sub/storm body) stays."""
    lo_ = ss.sosfiltfilt(ss.butter(4, xo, "low", fs=SR, output="sos"), x, axis=0); hi_ = x - lo_
    return lo_ * db(lo_db)[:, None] + hi_ * db(hi_db)[:, None]
M = duck2(BUS["mus"], -6.0 * act, -13.0 * act)
S = duck2(BUS["sfx"], -3.0 * act * (1 - 0.5 * hook), -10.0 * act * (1 - 0.2 * hook))
A = duck2(BUS["amb"], -5.0 * act, -11.0 * act)
U = duck2(BUS["ui"], -2.0 * act, -6.0 * act)
H = duck2(BUS["hit"], -1.0 * act, -7.0 * act)
M, S, A, U, H = (x * gate[:, None] for x in (M, S, A, U, H))                      # re-assert the hard mute after zero-phase ducking
S = S + H                                                                            # hits ride in the SFX stem
BED = M + S + A + U
sp = act > 0.6
mv, mb, mm = momentary(VO), momentary(BED), momentary(M)
idx = np.arange(len(mv)) * ns(0.1) + ns(0.2); spb = sp[np.clip(idx, 0, N - 1)] & (mv > -40)
marg = (mv - mb)[spb]; mdiff = (mv - mm)[spb]
log("speech windows", int(spb.sum()), "| VO-minus-bed margin dB: median %.1f p10 %.1f min %.1f | music under VO: median %.1f dB" % (np.median(marg), np.percentile(marg, 10), marg.min(), np.median(mdiff)))
def limiter(x, ceil_db=-1.8, look=0.0025):
    os_ = 4; up = ss.resample_poly(x, os_, 1, axis=0); pk = np.abs(up).max(1); c = db(ceil_db)
    g = np.minimum(1.0, c / np.maximum(pk, 1e-9)); w = int(look * SR * os_)
    g = minimum_filter1d(g, 2 * w + 1); g = uniform_filter1d(g, w); g = g.reshape(-1, os_).min(1)[:len(x)]
    return x * g[:, None], 20 * np.log10(g.min())
MIX = VO + BED; gain = 0.0
for it in range(8):
    y, gr = limiter(MIX * db(gain)); L_ = lufs(y); T_ = tp(y)
    log(f"master iter {it}: gain {gain:+.2f} dB -> {L_:.2f} LUFS, TP {T_:.2f} dBTP, max GR {gr:.2f} dB")
    if abs(L_ + 15.5) < 0.05 and T_ <= -1.5: break
    gain += (-15.5 - L_)
y = np.clip(y, -1, 1)
edge = ns(0.012); y[:edge] *= np.linspace(0, 1, edge)[:, None]; y[-edge:] *= np.linspace(1, 0, edge)[:, None]     # click-free loop edges
sf.write(os.path.join(D, "cave", "cave_mix_master_v2.wav"), y.astype(np.float32), SR, subtype="PCM_24")
for k, x in (("music", M), ("sfx", S), ("amb", A), ("ui", U), ("bed", BED)): sf.write(os.path.join(OUTD, f"stem_{k}.wav"), (x * db(gain)).astype(np.float32), SR, subtype="FLOAT")
w0, w1 = ns(GATE0), ns(GATE1); bed_win = BED[w0:w1]
log("silence window %.3f-%.3f s: bed peak %.1f dBFS" % (GATE0, GATE1, 20 * np.log10(np.abs(bed_win).max() + 1e-12)))
F_, P_ = ss.welch(BED[:, 0] + BED[:, 1], SR, nperseg=8192); log("bed energy above 8 kHz: %.4f %%" % (100 * P_[F_ > 8000].sum() / P_.sum()))
a0 = 20 * np.log10(np.sqrt((y[:ns(0.5)] ** 2).mean()) + 1e-12); a1 = 20 * np.log10(np.sqrt((y[-ns(0.5):] ** 2).mean()) + 1e-12)
log("loop seam: first 0.5 s RMS %.1f dBFS | last 0.5 s RMS %.1f dBFS" % (a0, a1))
log("final integrated %.2f LUFS, TP %.2f dBTP, %.4f s" % (lufs(y), tp(y), len(y) / SR))
json.dump(LOG, open(os.path.join(OUTD, "g7c_v2_log.json"), "w"), indent=1)
