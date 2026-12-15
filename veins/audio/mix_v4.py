# mix_v4.py : studio pass on the veins sound (v3 picture, unchanged). Voice file = locked take, never written.
# What changed from v3 (see the 2026-12-10 audit, _temp/sd_audit):
#  * phone-first: every hit/foley source is mono at the source (fs856174 has anti-phase lows), lows < 150 Hz mono on the master,
#    sub only on 4 story moments, every hit carries a 150-1400 Hz body a phone speaker can play
#  * music re-cut to the story by bars (build -> race -> false-win thin-out -> vacuum -> tear -> heal -> wonder -> seamless loop),
#    sub trimmed and mid harmonics added so it exists on a phone
#  * story devices: real recorded heartbeat (10 variants) with a tempo arc, an audible clock that stops dead on the seal
#  * one world: clinic room tone outside, a wet pressurised bed inside, two shared reverb spaces, a 0.55 s vacuum before the tear
#  * no copy-paste: round-robin variants with small level/pitch/timing changes
#  * light voice chain in the mix only (HPF, de-box, presence, de-ess, gentle compression);  python mix_v4.py rawvo -> A/B without it
import numpy as np, soundfile as sf, subprocess, json, re, os, math, sys
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, fftconvolve, resample_poly
from scipy.ndimage import uniform_filter1d, maximum_filter1d, minimum_filter1d
RAWVO = "rawvo" in sys.argv[1:]
SR = 48000; NF = 1076; NS = int(round(NF / 30 * SR)); RT = "D:/3d shorts/veins/"; rg = np.random.default_rng(11)
EL = RT + "audio/sfx_el/"; FS = "D:/3d shorts/assets/splinter/sfx/"; MK = "D:/3d shorts/assets/sniper/sfx/"; VS = "D:/3d shorts/assets/veins/sfx/"
MUSIC = "D:/3d shorts/assets/derinkuyu/audio/leberch-mystery-626023.mp3"
T = lambda f: (f - 1) / 30.; S = lambda f: int(round(T(f) * SR))
def dec(p, extra=()):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, *extra, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
_c = {}
def L(name):
    """sources: fsNNN (splinter CC0), mkNNN (Mixkit), vNNN (veins CC0), k:<kit>, else ElevenLabs slot"""
    if name not in _c:
        if name.startswith("fs"): p = FS + f"fs_{name[2:]}.mp3"
        elif name.startswith("mk"): p = MK + f"mk_{name[2:]}.wav"
        elif name.startswith("v"): p = VS + f"fs_{name[1:]}.mp3"
        elif name.startswith("k:"): p = VS + f"kit/{name[2:]}.wav"
        else: p = EL + name + ".wav"
        _c[name] = dec(p)
    return _c[name]
def mono(x):                                     # phase-safe fold: a decorrelated / anti-phase file keeps only its left channel
    c = np.corrcoef(x[:, 0], x[:, 1])[0, 1] if np.std(x[:, 1]) > 0 else 1.
    m = x.mean(1) if c > .6 else x[:, 0]; return np.stack([m, m], -1)
def filt(x, f, kind, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x, axis=0)
def nrm(x): return x / (np.abs(x).max() + 1e-9)
def cut(x, t0, d, fi=.003, fo=.05):
    y = x[int(max(0, t0) * SR):int((t0 + d) * SR)].copy(); n = len(y)
    k, m = max(1, int(fi * SR)), max(1, min(n // 2, int(fo * SR))); y[:k] *= np.linspace(0, 1, k)[:, None]; y[-m:] *= (np.linspace(1, 0, m) ** 1.5)[:, None]; return y
def speed(x, sp):
    n = len(x); idx = np.arange(int(n / sp)) * sp; return np.stack([np.interp(idx, np.arange(n), x[:, c]) for c in range(x.shape[1])], -1)
def peak_t(x):
    e = uniform_filter1d(np.abs(x).mean(1), int(.01 * SR)); return np.argmax(e) / SR
def onset_t(x, th=-12):
    e = uniform_filter1d(np.abs(x).mean(1), int(.005 * SR)); return np.argmax(20 * np.log10(e / e.max() + 1e-9) > th) / SR
def body(x, drive=6., band=(150, 1400)):          # phone layer: harmonics of the lows, where a phone speaker can play them
    return filt(np.tanh(nrm(filt(x, 500, "low")) * drive), list(band), "band")

BUSES = ("fx", "hit", "wh", "hk", "hb", "tick", "amb")
BUS = {k: np.zeros((NS + SR * 4, 2)) for k in BUSES}
LOG = []
def put(bus, f, x, db, pan=0., at=0.):
    x = nrm(x) * 10 ** (db / 20); i = S(f) - int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(BUS[bus]) - i)
    gl, gr = math.cos((pan + 1) * math.pi / 4) * 1.414, math.sin((pan + 1) * math.pi / 4) * 1.414
    BUS[bus][i:i + n, 0] += x[:n, 0] * gl; BUS[bus][i:i + n, 1] += x[:n, 1] * gr
    LOG.append((f, bus, db))
def P(f, name, db, pan=0., align="onset", t0=0., d=None, sp=1., hi=None, lo=None, rev=False, bus="fx", st=False, vary=False, ph=0.):
    """st=False: mono (foley/hits). vary: +-1.5 dB, +-4 % speed. ph: add a phone body layer (dB re the source)"""
    x = L(name); x = x if st else mono(x)
    x = cut(x, t0, len(x) / SR - t0, fo=.02) if d is None else cut(x, t0, d)          # every cue gets a 3 ms fade-in: no clicks
    if vary: sp *= float(rg.uniform(.96, 1.04)); db += float(rg.uniform(-1.5, 1.5))
    if sp != 1.: x = speed(x, sp)
    if lo: x = filt(x, lo, "high")
    if hi: x = filt(x, hi, "low")
    if ph: x = nrm(x) + nrm(body(x)) * 10 ** (ph / 20)
    if rev: x = x[::-1].copy()
    at = onset_t(x) if align == "onset" else peak_t(x) if align == "peak" else 0. if align == "start" else float(align)
    put(bus, f, x, db, pan, at)

# ---------------------------------------------------------------- hits: mono, round-robin, sub only where the story earns it
IMP = ["v754420", "v754421", "v754422", "v754424", "fs856174"]; _ik = [0]
def hit(f, db, sub=False, sp=1., bus="hit"):
    src = IMP[_ik[0] % len(IMP)]; _ik[0] += 1
    x = mono(cut(L(src), 0., 1.6, fo=.6)); x = speed(x, sp * float(rg.uniform(.97, 1.03)))
    lo_ = filt(x, 140, "low"); bd = body(x, 8.)
    y = nrm(bd) * .85 + (nrm(lo_) * .55 if sub else 0.) + nrm(filt(x, 2000, "high")) * .12
    put(bus, f, y, db, 0., onset_t(x))
def thump(f, db, sp=1., bus="hb"):                 # real lub-dub (10 variants), plus a phone body
    x = L(f"k:hb_{rg.integers(0, 10):02d}") * 1.; x = speed(mono(x), sp * float(rg.uniform(.97, 1.03)))
    lo_ = filt(x, 600, "low"); bd = filt(np.tanh(nrm(lo_) * 6.), [160, 1000], "band")
    put(bus, f + float(rg.uniform(-.25, .25)), nrm(lo_) * .35 + nrm(bd) * .8, db + float(rg.uniform(-1., 1.)), 0., onset_t(x))

# ================================================================ S01 hook (own bus, light speech carve; levels from the v3 hook fix)
hit(1, 0, sub=True, bus="hk")
P(1, "latex_snap", -4, t0=.55, d=.4, align="peak", hi=9000, bus="hk"); P(1, "needle_pop", -6, sp=.6, align="onset", bus="hk")
P(1, "glove_rustle", -18, align="start", sp=1.2, bus="hk", pan=-.3, st=True)
_r = speed(L("whoosh_deep"), .5)[::-1].copy(); _r = filt(filt(_r, 9000, "low"), 220, "high")       # riser ending on the puncture
put("hk", 48.6, _r * np.linspace(.35, 1, len(_r))[:, None], -3, 0., len(_r) / SR - .01)
P(20, "fs876909", -10, sp=.8, hi=4000, align="start", bus="hk")
P(33, "skin_creak", -9, sp=.85, align="start", bus="hk")
for _b, _d in ((6, -7), (21, -6), (32, -5), (40, -4), (45.5, -3)): thump(_b, _d, bus="hk")
P(46, "needle_pop", -14, rev=True, align="peak", hi=7000, bus="hk")
P(49, "needle_pop", -1, align="onset", bus="hk"); P(49, "wet_tear", -7, t0=.6, d=.35, align="peak", bus="hk")
P(49, "fs649982", -10, align="onset", hi=6000, bus="hk"); hit(49, -1, sub=True, bus="hk")
P(49.5, "whoosh_fast", -12, align="start", pan=.3, bus="hk", hi=12000, st=True)
P(52, "glass_note", -24, sp=.5, align="onset", hi=3000, bus="hk")
P(58, "fs546279", -11, align="onset", hi=5000, bus="hk")
for _b, _d in ((62, -6), (77, -8)): thump(_b, _d, .95, bus="hk")
P(66, "ooze", -16, t0=0., d=1.0, align="start", bus="hk")
# ================================================================ S02 the two-minute question
P(97, "iris_open", -18, rev=True, align="peak", ph=-6)
P(109, "whoosh_deep", -20, sp=.7, align="peak", hi=1800, st=True, bus="wh")
P(124, "ooze", -17, t0=2.0, d=2.0, align="start"); P(143, "fs734835", -14, align="peak", hi=3500, ph=-4)       # bruise blooms
P(150, "tape_rewind", -1, align="start", hi=7000, ph=-5); hit(152, -3, sp=1.2)                                 # VHS snap back: must read on a phone
# ---------------------------------------------------------------- the clock: 1 tick per real second from "two", double time in the race, dead stop on the seal
TICKS = [93 + 30 * k for k in range(11) if 93 + 30 * k < 399] + list(range(399, 496, 15))
for k, q in enumerate(TICKS):
    tock = k % 2; fast = q >= 399
    P(q, f"k:tickB_{rg.integers(0, 8):02d}", -9 + (2 if fast else 0) - (1.5 if tock else 0), sp=(.93 if tock else 1.) * float(rg.uniform(.98, 1.02)),
      align="onset", lo=700, bus="tick")
for k in range(9):                                                   # "later": time-lapse flurry of ticks
    q = 640 + 16 * (1 - (1 - k / 8) ** 1.6)
    P(q, f"k:tickA_{rg.integers(0, 8):02d}", -14 + k * .5, sp=1.05, align="onset", lo=900, bus="tick", vary=True)
# ================================================================ S03 tourniquet, blood forced out the back
P(166, "fs876909", -23, sp=.9, align="start", hi=3000); P(177, "latex_snap", -9, align="peak", hi=7000)
P(205, "fs876909", -21, sp=.6, align="start", hi=2500)
P(228, "iris_open", -16, align="peak", ph=-6); P(234, "whoosh_in", -15, align="peak", st=True, bus="wh")
P(246, "blood_squirt", -2, align="peak", ph=-3); P(246, "fs649982", -10, align="onset", hi=3500)              # back-hole squirt: a phone must hear it
# ---------------------------------------------------------------- heartbeat with a story: racing into the seal, relief, the exposed beat, panic, calm
def beats(pts, f0, f1):
    out, f = [], f0
    while f < f1:
        out.append(f); bpm = np.interp(f, [p[0] for p in pts], [p[1] for p in pts]); f += 1800. / bpm
    return out
HB = [(b, np.interp(b, [224, 496, 560, 640], [-9, -6, -11, -14])) for b in beats([(224, 80), (399, 96), (496, 112), (560, 72), (640, 74)], 224, 662)]
HB += [(668, -3)]                                                                  # the one exposed beat in the vacuum
HB += [(b, np.interp(b, [688, 740, 800, 840], [-6, -7, -11, -18])) for b in beats([(688, 124), (740, 118), (810, 78), (840, 66)], 688, 846)]
LEAK = [(246, 430), (688, 742)]
for b, d in HB:
    thump(b, d)
    if any(a <= b <= z for a, z in LEAK) and b > 246:                               # each beat pushes blood out of the hole
        P(b + 1, "blood_squirt", d - 7, align="peak", pan=float(rg.uniform(-.15, .15)), vary=True, sp=float(rg.choice([.85, 1., 1.15])))
# ================================================================ S04 needle out, the front hole
P(266, "needle_out", -9, align="onset", hi=4500, d=.55, ph=-8); P(273, "fs792463", -18, align="onset", hi=3000)
P(306, "ooze", -14, t0=0., d=2.2, align="start"); P(307, "fs842164", -16, align="onset")
# ================================================================ S05 it spreads, "Now it's a race"
P(337, "ooze", -15, t0=.5, d=3.5, align="start"); P(352, "fs575333", -20, t0=8.3, d=1.2, align="start", hi=2500)
P(386, "whoosh_fast", -18, rev=True, align="peak", hi=5000, st=True, bus="wh")
hit(399, -4, sub=True)
# ================================================================ S06 platelets pile on, the net weaves shut (false win)
for k in range(11):
    q = 426 + k * 4 + rg.integers(0, 3)
    P(q, "fs882366", -24 + rg.uniform(-3, 2), sp=rg.uniform(1.3, 1.8), align="onset", pan=rg.uniform(-.4, .4))
P(436, "fs568984", -15, t0=5.765, d=.3, align="onset", lo=500)
P(494, "fibrin_weave", -9, align="peak", ph=-8)
P(496, "clot_seal", -6, align="onset", ph=-6); hit(496, -11, sp=.8)
P(500, "shimmer", -24, align="start", sp=.8, st=True, hi=8000)                        # relief: air opens up
# ================================================================ S07 the classic move: bend over the cotton
P(526, "glove_rustle", -13, align="start"); P(542, "cotton_press", -8, align="peak", ph=-8)
P(540, "iris_open", -18, rev=True, align="peak"); P(550, "glove_rustle", -17, align="start", sp=1.1)
P(576, "fs501015", -16, align="onset", hi=3500)
P(580, "skin_creak", -9, align="start", sp=.8, ph=-8); P(583, "fs536187", -14, align="onset", hi=4000)
P(596, "fs412919", -16, t0=1.82, d=.5, align="onset", hi=2000)
P(604, "whoosh_in", -10, align="peak", hi=7000, bus="wh", st=True); P(604, "whoosh_deep", -12, sp=.7, align="peak", hi=450, bus="wh")
hit(606, -14, sp=.8)
P(605.5, "fs649982", -19, align="onset", hi=1500)
P(607, "skin_creak", -15, align="start", sp=.7, hi=1800)
P(610, "fs412919", -16, t0=1.82, d=.5, align="onset", hi=1200)
hit(613.5, -2); P(613.5, "fs876909", -12, sp=.7, align="start", hi=1600, ph=-3)           # crook slam on "Cotton"
# ================================================================ S08 "later", the seal tears
P(636, "skin_creak", -14, rev=True, align="peak")
P(648, "shimmer", -15, align="peak", st=True)
P(662, "fs876909", -16, sp=.75, align="start", hi=2500)                                    # strain under the vacuum
P(681, "wet_tear", 4, align="peak", ph=0); hit(681, 3, sub=True); P(683, "fs515620", -10, align="onset", hi=3000)
P(681, "fs649982", -9, align="onset", hi=5000)
P(705, "ooze", -11, t0=0., d=1.15, align="start")
# ================================================================ S09 keep it straight, and press
P(740, "tape_rewind", -11, align="start", d=.55, sp=.6, hi=6000, ph=-8)
P(774, "skin_creak", -22, align="start", d=.6)
P(790, "glove_rustle", -19, align="start")
P(808.5, "cotton_press", 1, align="peak", ph=-2); P(809, "fs412919", -15, t0=1.82, d=.4, align="onset", hi=1800)
P(826, "chime", -11, align="onset", st=True)
# ================================================================ S10 your body eats the blood
P(838, "iris_open", -16, align="peak", ph=-8); P(850, "whoosh_in", -15, align="peak", st=True, bus="wh")
P(853, "gulp", -7, align="peak", ph=-8); P(866, "gulp", -14, align="peak", sp=.85, pan=.3, ph=-8)
P(884, "iris_open", -18, rev=True, align="peak")
# ================================================================ S11 red, purple, green, yellow: four rising glass notes
for q, semi in ((891, 0), (910, 2), (931, 4), (950, 7)):
    P(q + 2, "glass_note", -11 + semi * .15, sp=.5 * 2 ** (semi / 12), align="onset", lo=150, hi=4000, st=True)
for q in (905, 925, 945): P(q, "shimmer", -27, align="peak", sp=1.3, st=True)
# ================================================================ S12 robin reveal + loop
P(974, "tape_rewind", -13, d=.35, align="start", sp=1.2)
P(1012, "shimmer", -10, align="peak", st=True)
P(1026, "robin_song", -15, t0=.3, d=5.2, align="start", st=True)
P(1061, "whoosh_in", -14, align="peak", st=True, bus="wh"); P(1061, "egg_crack", 0, align="onset", ph=-3)
P(1075, "whoosh_deep", -14, rev=True, align="peak", st=True, bus="wh")

# ---------------------------------------------------------------- camera whooshes from the measured camera speed (round-robin, varied)
CAM = np.array([r[1] for r in json.load(open(RT + "render_v3/plan.json"))["cam"]])
for _f in (1014, 1060): CAM[_f - 1] = CAM[_f]
SKIP = [(48, 53), (148, 161), (598, 616), (662, 690), (738, 760), (972, 985), (1049, 1076)]
segs, on = [], False
for i, v in enumerate(CAM):
    f = i + 1
    if v > 15 and not on: a, on = f, True
    if (v <= 15 or f == NF) and on:
        b = f - 1; pk = a + int(np.argmax(CAM[a - 1:b])); segs.append((a, b, CAM[a - 1:b].max(), pk)); on = False
_vo = sf.read(RT + "veins_vo_LOCKED.wav")[0]; _vo = _vo if _vo.ndim == 1 else _vo[:, 0]
_ve = uniform_filter1d(np.abs(_vo), int(.08 * SR))
VOICE_ON = lambda f: _ve[min(len(_ve) - 1, S(f))] > .06 * _ve.max()
WH = {"short": ["whoosh_fast", "mk2604", "mk2607"], "long": ["whoosh_deep", "fs877977", "fs523978"]}
CHIRPS = []                                         # signature accent: one robin "che" syllable per camera move (10 slices, no back-to-back repeat)
def chirp(f, db, pan):
    global CHIRPS
    if not CHIRPS:
        last = LOG_CH[-1] if LOG_CH else -1; CHIRPS = [int(i) for i in rg.permutation(10)]
        if CHIRPS[0] == last: CHIRPS.append(CHIRPS.pop(0))
    i = CHIRPS.pop(0); LOG_CH.append(i)
    P(f, f"k:chirp_{i:02d}", db, align="peak", pan=pan * .6, bus="wh", st=True, vary=True, lo=1300)
LOG_CH = []
for k, (a, b, m, pk) in enumerate(segs):
    if b - a < 2 or any(x <= pk <= y for x, y in SKIP): continue
    dur = (b - a + 1) / 30.
    pool = WH["short" if dur < .55 else "long"]; src = pool[int(rg.integers(0, 3))]
    x = L(src); act = max(.2, (uniform_filter1d(np.abs(x).mean(1), int(.01 * SR)) > np.abs(x).mean(1).max() * .08).sum() / SR)
    sp = float(np.clip(act / max(dur, .25), .7, 1.4))
    db = float(np.clip(-13 + 6 * math.log10(max(m, 15) / 15.), -13, -6)) - (2. if VOICE_ON(pk) else 0.)
    P(pk, src, db, sp=sp, align="peak", pan=(.25 if k % 2 else -.25), bus="wh", hi=14000, st=True, vary=True)
    if dur >= .4: P(pk, "whoosh_deep", db - 4, sp=.75, align="peak", bus="wh", hi=450, vary=True)
    chirp(pk, db + 1 - (1.5 if VOICE_ON(pk) else 0.), (.25 if k % 2 else -.25))
for _k, _f in enumerate((892, 911, 932, 951)):
    P(_f, WH["short"][_k % 3], -15, sp=1.3, align="peak", pan=(.2 if _k % 2 else -.2), bus="wh", hi=14000, st=True, vary=True)
    chirp(_f, -14 - (1.5 if VOICE_ON(_f) else 0.), (.2 if _k % 2 else -.2))

# ---------------------------------------------------------------- worlds: clinic room outside, wet pressure inside
INSIDE = [(18, 92), (226, 534), (605, 746), (838, 886)]
ins = np.zeros(NS)
for a, b in INSIDE: ins[S(a):S(b)] = 1.
ins = uniform_filter1d(ins, int(.35 * SR))
def loop_to(x, n):
    reps = int(np.ceil(n / len(x))) + 1; return np.concatenate([x] * reps)[:n]
room = loop_to(cut(L("v670070"), 20., 60., fi=.5, fo=.5), NS); room = filt(filt(room, 160, "high", 4), 7000, "low")
room *= 10 ** (-44 / 20) / (np.sqrt(np.mean(room ** 2)) + 1e-12)
wet = loop_to(cut(L("fs504641"), 2., 40., fi=.5, fo=.5), NS); wet = filt(filt(wet, 90, "high", 4), 2200, "low")
wet *= 10 ** (-40 / 20) / (np.sqrt(np.mean(wet ** 2)) + 1e-12)
flow = loop_to(L("inside_flow"), NS); flow = filt(filt(flow, 55, "high", 4), 700, "low"); flow *= 10 ** (-38 / 20) / (np.sqrt(np.mean(flow ** 2)) + 1e-12)
BUS["amb"][:NS] += room * (1 - ins)[:, None] + (wet + flow) * ins[:, None]

# ---------------------------------------------------------------- shared spaces: one short room, one dark wet body space
def ir(rt, lp, hp, pre, seed):
    r = np.random.default_rng(seed); n = int(rt * 1.2 * SR); t = np.arange(n) / SR
    y = r.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]; y = filt(filt(y, lp, "low"), hp, "high")
    y = np.concatenate([np.zeros((int(pre * SR), 2)), y]); y[:, 1] = .7 * y[:, 1] + .3 * y[:, 0]       # partly correlated: mono-safe tail
    return y / np.sqrt((y ** 2).sum())
IR_ROOM, IR_BODY = ir(.38, 6500, 250, .007, 1), ir(.75, 1600, 120, .012, 2)

# ---------------------------------------------------------------- music: re-cut by bars to the story
BEAT = .5805; BAR = 4 * BEAT; DB0 = .673; bar = lambda b: DB0 + b * BAR
MU = dec(MUSIC); SLOW = .5805 / .6000
MUS_SLOW = dec(MUSIC, ("-af", f"atempo={SLOW:.5f}"))
def seg_src(src_t, dur, mode):
    if mode == "slow": i = int(src_t / SLOW * SR); return MUS_SLOW[i:i + int(dur * SR)].copy()
    if isinstance(mode, float):
        i = int(src_t * SR); return speed(MU[i:i + int(dur * mode * SR) + 10], mode)[:int(dur * SR)]
    i = int(src_t * SR); return MU[i:i + int(dur * SR)].copy()
SEGS = [  # (target t0, t1, source t, mode)        story job
    (0.000, 1.250, bar(2), None),               # hook pulse, then the suck-out before the puncture
    (1.600, T(399), bar(16), (5 * BAR) / (T(399) - 1.6)),   # 5 building bars, downbeat lands on the race crash push
    (T(399), T(496), bar(44), None),            # the race: densest bar in the track
    (T(496), 22.10, bar(33), None),             # false win: thin, then strip away into the vacuum
    (T(681), T(681) + 8 * .6, bar(28), "slow"), # the tear: full energy back, 2 bars to the "press" chime
    (T(681) + 8 * .6, T(681) + 14 * .6, bar(37), "slow"),   # body eats the blood: sparse
    (T(681) + 14 * .6, NS / SR, bar(0), "slow"),            # wonder + robin; ends on bar 2's downbeat = frame 1 (seamless loop)
]
mus = np.zeros((NS, 2)); XF = int(.03 * SR)
for t0, t1, src, mode in SEGS:
    i0 = int(t0 * SR); n = int((t1 - t0) * SR) + (XF if t1 < NS / SR - .01 else 0)
    y = seg_src(src - XF / SR if i0 >= XF else src, n / SR + (XF / SR if i0 >= XF else 0), mode)
    a = i0 - XF if i0 >= XF else i0; y = y[:min(len(y), NS - a)]
    w = np.ones(len(y)); k = min(XF, len(y) // 2)
    if i0 >= XF: w[:k] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    if t1 < NS / SR - .01: w[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    mus[a:a + len(y)] += y * w[:, None]
# tone: trim the sub drone, add mid harmonics a phone can play, a little air
mus = filt(mus, 40, "high", 2)
def shelf(x, f0, g, kind):
    A = 10 ** (g / 40); w = 2 * np.pi * f0 / SR; c, s = np.cos(w), np.sin(w); al = s / 2 * np.sqrt(2); sA = 2 * np.sqrt(A) * al
    if kind == "low":
        b = [A * ((A + 1) - (A - 1) * c + sA), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sA)]; a = [(A + 1) + (A - 1) * c + sA, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sA]
    else:
        b = [A * ((A + 1) + (A - 1) * c + sA), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sA)]; a = [(A + 1) - (A - 1) * c + sA, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sA]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)
def peq(x, f0, g, q):
    A = 10 ** (g / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    return lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)
mus = shelf(mus, 150, -8, "low"); mus = peq(mus, 270, -3.5, .8)
exc = filt(np.tanh(nrm(filt(filt(mus, 110, "high"), 450, "low")) * 5.), [500, 4500], "band")
mus = mus + exc * (np.sqrt(np.mean(mus ** 2)) / (np.sqrt(np.mean(exc ** 2)) + 1e-12)) * .55
mus = shelf(mus, 4000, 3, "high")
# inside the arm: lightly muffled (POV), never so dark that a phone loses it
lpm = sosfiltfilt(butter(2, 2600, "low", fs=SR, output="sos"), mus, axis=0)
insm = ins.copy(); insm[:S(96)] = 0.; insm = uniform_filter1d(insm, int(.2 * SR))
mus = mus * (1 - .4 * insm)[:, None] + lpm * (.4 * insm)[:, None]
def env(keys):
    t = np.arange(NS) / SR; return np.interp(t, [k[0] for k in keys], [k[1] for k in keys])
auto = env([(0, 1.5), (1.05, 1.5), (1.25, 0.), (1.6, 0.), (1.62, 1.05), (T(399) - .05, 1.25), (T(399), 1.4), (T(496) - .02, 1.4),
            (T(496), .9), (20.3, .8), (22.05, 0.), (T(681) - .01, 0.), (T(681), 1.45), (24.6, 1.15), (T(681) + 8 * .6, 1.),
            (T(681) + 14 * .6, .9), (34.6, 1.15), (35.3, 1.15), (NS / SR, .95)])
mus *= auto[:, None]
cl = env([(0, 0), (20.3, 0), (22.05, 1), (T(681) - .01, 1), (T(681), 0), (40, 0)])          # filter closes into the vacuum, reopens on the tear
mus = mus * (1 - cl)[:, None] + sosfiltfilt(butter(2, 380, "low", fs=SR, output="sos"), mus, axis=0) * cl[:, None]
rb = S(152); re_ = S(164); rv = mus[rb:re_][::-1] * .5                                     # VHS rewind: music runs backwards 0.4 s
mus[rb:re_] = mus[rb:re_] * .08 + rv * np.hanning(re_ - rb)[:, None]

# ---------------------------------------------------------------- voice: locked take; light chain in the mix only
vo, s0 = sf.read(RT + "veins_vo_LOCKED.wav"); assert s0 == SR
vo = vo if vo.ndim == 1 else vo[:, 0]; vo = np.pad(vo, (0, max(0, NS - len(vo))))[:NS]
def comp(x, th_db, ratio, att, rel, det=.01):
    hop = int(.001 * SR); e = np.sqrt(uniform_filter1d(x ** 2, int(det * SR)))[::hop]; L_ = 20 * np.log10(e + 1e-9)
    gr = np.maximum(0, L_ - th_db) * (1 - 1 / ratio); g = np.zeros_like(gr); aa, rr = math.exp(-1 / (att * 1000)), math.exp(-1 / (rel * 1000)); s = 0.
    for i, v in enumerate(gr): s = aa * s + (1 - aa) * v if v > s else rr * s + (1 - rr) * v; g[i] = s
    return x * 10 ** (-np.interp(np.arange(len(x)), np.arange(len(g)) * hop, g) / 20), g
if not RAWVO:
    pk0 = np.abs(vo).max()
    v = sosfilt(butter(2, 75, "high", fs=SR, output="sos"), vo)
    v = peq(v, 320, -2.5, 1.0); v = peq(v, 3600, 2., .9); v = shelf(v, 9500, 2., "high")
    sib = sosfiltfilt(butter(2, [5000, 9500], "band", fs=SR, output="sos"), v)                  # de-esser: only the sibilant band moves
    es = np.sqrt(uniform_filter1d(sib ** 2, int(.004 * SR))); ef = np.sqrt(uniform_filter1d(v ** 2, int(.02 * SR)))
    ex = 20 * np.log10((es + 1e-9) / (ef + 1e-9)) + 4.; gds = np.clip(ex, 0, 6); gds = uniform_filter1d(maximum_filter1d(gds, int(.006 * SR)), int(.004 * SR))
    v = v - sib * (1 - 10 ** (-gds / 20))
    act0 = np.sqrt(uniform_filter1d(v ** 2, int(.03 * SR))); th = 20 * np.log10(np.percentile(act0[act0 > act0.max() * .05], 70) + 1e-9)
    v, GR = comp(v, th, 2.5, .006, .09)
    print("VO chain: de-ess max", round(float(gds.max()), 1), "dB | comp GR p50/p95/max", *[round(float(np.percentile(GR[GR > .05], q)), 1) for q in (50, 95)], round(float(GR.max()), 1))
    vo = v
vo = vo / np.abs(vo).max() * .89

# ---------------------------------------------------------------- mix: duck, carve, spaces, master
rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
ve = np.sqrt(uniform_filter1d(vo ** 2, int(.03 * SR))); act = uniform_filter1d(maximum_filter1d((ve > .04 * ve.max()).astype(float), int(.12 * SR)), int(.12 * SR))
vr = rms(vo[act > .9])
phb = lambda x: sosfiltfilt(butter(4, [300, 7000], "band", fs=SR, output="sos"), x, axis=0)
# music: in voice gaps the phone band sits ~9 dB under the voice, under the voice ~16-17 dB (split-band duck)
vph = rms(phb(vo)[act > .9]); gap = (act < .05) & (auto > .5)
mus *= vph * 10 ** (-8.5 / 20) / rms(phb(mus)[gap].mean(1))
hiM = sosfiltfilt(butter(2, 280, "high", fs=SR, output="sos"), mus, axis=0)
mus = mus - hiM * (1 - 10 ** (-10 * act / 20))[:, None] - (mus - hiM) * (1 - 10 ** (-4 * act / 20))[:, None]
VAC = 1 - .94 * np.clip(env([(0, 0), (21.95, 0), (22.10, 1), (T(681) - .005, 1), (T(681), 0), (40, 0)]), 0, 1)   # the vacuum (everything but the voice)
G = vr / .1 * .75
def carve(x, lo, hi, dbv):
    m = sosfiltfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0); return x - m * (1 - 10 ** (-dbv / 20)) * act[:, None]
fx = carve(BUS["fx"][:NS] * G, 900, 4500, 5)
hitb = carve(BUS["hit"][:NS] * G, 900, 4500, 4)
amb = carve(BUS["amb"][:NS] * G, 700, 5000, 7)
hb = BUS["hb"][:NS] * G * 10 ** (-3 / 20)
tick = carve(BUS["tick"][:NS] * G * 10 ** (-6 / 20), 1500, 4500, 6)
wh = carve(BUS["wh"][:NS] * G, 1200, 4000, 4)
hk = carve(BUS["hk"][:NS] * G * 10 ** (-4 / 20), 1500, 4000, 3)
dry = fx + hitb + hb + hk
send_room = dry * ((1 - ins) * .16)[:, None]; send_body = dry * (ins * .22)[:, None]
verb = fftconvolve(send_room, IR_ROOM, axes=0)[:NS] + fftconvolve(send_body, IR_BODY, axes=0)[:NS]
sfx = (fx + hitb + hb + tick + wh + amb + verb) * VAC[:, None] + hk
sfx = sosfiltfilt(butter(2, 32, "high", fs=SR, output="sos"), sfx, axis=0)
SUBW = np.zeros(NS)                                                # sub budget: below 70 Hz only on the 4 story moments
for _f in (1, 49, 399, 681): SUBW[max(0, S(_f) - int(.12 * SR)):S(_f) + int(1.3 * SR)] = 1.
SUBW = uniform_filter1d(SUBW, int(.1 * SR))
sfx = sfx - sosfiltfilt(butter(4, 70, "low", fs=SR, output="sos"), sfx, axis=0) * (1 - SUBW)[:, None]
mus = mus * VAC[:, None]
def limit(x, c):
    g = np.minimum(1, c / np.maximum(np.abs(resample_poly(x, 4, 1, axis=0)).reshape(-1, 4, 2).max((1, 2)), 1e-9))
    w = int(.004 * SR); g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w); return x * g[:, None]
def meas(p):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]
    return [float(re.search(k + r":\s+(-?[\d.]+)", s).group(1)) for k in ("I", "LRA", "Peak")]
def monolow(x, fc=150):                                       # lows mono: phones, club subs and Bluetooth speakers all agree
    M = x.mean(1); Sd = (x[:, 0] - x[:, 1]) / 2; Sd = sosfiltfilt(butter(4, fc, "high", fs=SR, output="sos"), Sd)
    return np.stack([M + Sd, M - Sd], -1)
tag = "v4_rawvo" if RAWVO else "v4"
tmp = f"D:/3d shorts/_temp/veins_mix_raw_{tag}.wav"; out = RT + f"audio/veins_mix_{tag}.wav"
m = monolow(vo[:, None] + mus + sfx)
k = int(.004 * SR); fi = np.ones(NS); fi[:k] = np.linspace(0, 1, k); fi[-k:] = np.linspace(1, 0, k); m *= fi[:, None]
g = 1.
for _ in range(6):
    y = limit(m * g, 10 ** (-1.7 / 20)); sf.write(tmp, y, SR, subtype="PCM_24"); I, LRA, TP = meas(tmp); g *= 10 ** ((-14.5 - I) / 20)
    if abs(I + 14.5) < .1: break
sf.write(out, y, SR, subtype="PCM_24")
for nm, x in (("vo", vo[:, None] * np.ones(2) * g), ("music", mus * g), ("sfx", sfx * g)): sf.write(RT + f"audio/stem_{nm}_{tag}.wav", x, SR, subtype="PCM_24")
print(tag, "LUFS", I, "LRA", LRA, "TP", TP, "| cues", len(LOG), "whoosh segs", len(segs), "heartbeats", len(HB) + 7, "ticks", len(TICKS) + 9, "chirps", len(LOG_CH))
