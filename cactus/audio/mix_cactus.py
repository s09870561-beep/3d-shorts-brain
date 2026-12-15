# mix_cactus.py : full sound design + master for the cactus reel (locked VO never written).
# Recipe = veins mix_v4 (passed the phone/mono audit): mono foley, phone-audible bodies on hits, sub only on story moments,
# split-band music duck at 280 Hz, own whoosh bus, light VO chain, monolow master, own BS.1770 loop to -14.5 LUFS / -1.7 dBTP.
# New here: the mix is circular (anything past the last frame wraps to frame 1, so the loop has no seam) and the music is a
#           15-bar re-cut of "Discovery" (The Mountain, Pixabay) time-stretched 1.8 % so its bar lines land on rip / snap / peel / 95 %.
# Sources: ElevenLabs foley (cactus/audio/sfx_el, gen_sfx_cactus.py) layered over real CC0 recordings (splinter / veins libraries);
#          every EL slot has a real-recording fallback so the mix always builds.   python mix_cactus.py [tag]
import numpy as np, soundfile as sf, subprocess, json, re, os, math, sys
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, fftconvolve, resample_poly
from scipy.ndimage import uniform_filter1d, maximum_filter1d, minimum_filter1d
TAG = sys.argv[1] if len(sys.argv) > 1 else "v1"
SR = 48000; NF = 894; NS = int(round(NF / 30 * SR)); RT = "D:/3d shorts/cactus/"; rg = np.random.default_rng(7)
EL = RT + "audio/sfx_el/"; VEL = "D:/3d shorts/veins/audio/sfx_el/"; FS = "D:/3d shorts/assets/splinter/sfx/"
VS = "D:/3d shorts/assets/veins/sfx/"; MK = "D:/3d shorts/assets/sniper/sfx/"
MUSIC = "D:/3d shorts/assets/derinkuyu/audio/the_mountain-discovery-509555.mp3"
T = lambda f: (f - 1) / 30.; S = lambda f: int(round(T(f) * SR))
def dec(p, extra=()):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, *extra, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
FALLBACK = {   # EL slot -> real recording used when the slot is missing
    "meat_pierce": "fs649982", "tweezer_tick": "fs199921", "rind_creak": "fs536187", "meat_lift": "fs734835", "meat_swing": "fs501015",
    "stat_pop": "fs253956", "barb_zip": "fs477717", "hook_ting": "ve:glass_note", "flesh_strain": "fs876909", "flesh_rip": "ve:wet_tear",
    "tip_snap": "fs476831", "pad_brush": "fs477717", "bristle_fizz": "fs382313", "skin_prick": "fs689720", "tape_slap": "fs445109",
    "tape_rip": "fs689720", "sting": "fs382313", "pluck": "fs253956", "glue_squeeze": "fs575333", "glue_spread": "fs412919",
    "gauze_pat": "ve:cotton_press", "glue_dry": "fs477717", "peel_long": "fs876909", "peel_snap": "ve:latex_snap",
    "counter_roll": "k:tickA_00", "sparkle": "ve:glass_note", "shine_sweep": "ve:shimmer", "spine_fall": "ve:whoosh_fast", "air_bed": "v744447"}
USED_FB = set()
BAD = {"air_bed", "pluck"}           # audited 2026-12-10: air_bed came out silent (-62 dB, 31 Hz), pluck near-silent (-60 dB)
_c = {}
def L(name):
    """fsNNN splinter CC0 | mkNNN Mixkit | vNNN veins CC0 | k:<kit> veins kit | ve:<slot> veins ElevenLabs | else cactus EL slot"""
    if name not in _c:
        if name.startswith("fs"): p = FS + f"fs_{name[2:]}.mp3"
        elif name.startswith("mk"): p = MK + f"mk_{name[2:]}.wav"
        elif name.startswith("v") and name[1:].isdigit(): p = VS + f"fs_{name[1:]}.mp3"
        elif name.startswith("k:"): p = VS + f"kit/{name[2:]}.wav"
        elif name.startswith("ve:"): p = VEL + name[3:] + ".wav"
        else:
            p = EL + name + ".wav"
            if not os.path.exists(p) or name in BAD: USED_FB.add(name); return L(FALLBACK[name])
        _c[name] = dec(p)
    return _c[name]
def mono(x):
    c = np.corrcoef(x[:, 0], x[:, 1])[0, 1] if np.std(x[:, 1]) > 0 else 1.
    m = x.mean(1) if c > .6 else x[:, 0]; return np.stack([m, m], -1)
def filt(x, f, kind, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x, axis=0)
def nrm(x): return x / (np.abs(x).max() + 1e-9)
def cut(x, t0, d, fi=.003, fo=.05):
    y = x[int(max(0, t0) * SR):int((t0 + d) * SR)].copy(); n = len(y)
    k, m = max(1, int(fi * SR)), max(1, min(n // 2, int(fo * SR))); y[:k] *= np.linspace(0, 1, k)[:, None]; y[-m:] *= (np.linspace(1, 0, m) ** 1.5)[:, None]; return y
def speed(x, sp):
    n = len(x); idx = np.arange(int(n / sp)) * sp; return np.stack([np.interp(idx, np.arange(n), x[:, c]) for c in range(x.shape[1])], -1)
def peak_t(x): e = uniform_filter1d(np.abs(x).mean(1), int(.01 * SR)); return np.argmax(e) / SR
def onset_t(x, th=-12):
    e = uniform_filter1d(np.abs(x).mean(1), int(.005 * SR)); return np.argmax(20 * np.log10(e / e.max() + 1e-9) > th) / SR
def body(x, drive=6., band=(150, 1400)): return filt(np.tanh(nrm(filt(x, 500, "low")) * drive), list(band), "band")

BUSES = ("fx", "hit", "wh", "hk", "hb", "tick", "amb", "pay")
PAD = SR * 6
BUS = {k: np.zeros((NS + PAD, 2)) for k in BUSES}
LOG = []
def put(bus, f, x, db, pan=0., at=0.):
    x = nrm(x) * 10 ** (db / 20); i = S(f) - int(at * SR)
    if i < 0:                                          # circular: what starts before frame 1 comes from the end of the loop
        pre = x[:-i]; x = x[-i:]; j = NS + i; BUS[bus][j:j + len(pre)] += pre * np.array([1., 1.]); i = 0
    n = min(len(x), len(BUS[bus]) - i)
    gl, gr = math.cos((pan + 1) * math.pi / 4) * 1.414, math.sin((pan + 1) * math.pi / 4) * 1.414
    BUS[bus][i:i + n, 0] += x[:n, 0] * gl; BUS[bus][i:i + n, 1] += x[:n, 1] * gr
    LOG.append((f, bus, db))
def P(f, name, db, pan=0., align="onset", t0=0., d=None, sp=1., hi=None, lo=None, rev=False, bus="fx", st=False, vary=False, ph=0.):
    x = L(name); x = x if st else mono(x)
    x = cut(x, t0, len(x) / SR - t0, fo=.02) if d is None else cut(x, t0, d)
    if vary: sp *= float(rg.uniform(.96, 1.04)); db += float(rg.uniform(-1.5, 1.5))
    if sp != 1.: x = speed(x, sp)
    if lo: x = filt(x, lo, "high")
    if hi: x = filt(x, hi, "low")
    if ph: x = nrm(x) + nrm(body(x)) * 10 ** (ph / 20)
    if rev: x = x[::-1].copy()
    at = onset_t(x) if align == "onset" else peak_t(x) if align == "peak" else 0. if align == "start" else float(align)
    put(bus, f, x, db, pan, at)
IMP = ["v754420", "v754421", "v754422", "v754424"]; _ik = [0]
def hit(f, db, sub=False, sp=1., bus="hit"):
    src = IMP[_ik[0] % len(IMP)]; _ik[0] += 1
    x = mono(cut(L(src), 0., 1.6, fo=.6)); x = speed(x, sp * float(rg.uniform(.97, 1.03)))
    lo_ = filt(x, 140, "low"); bd = body(x, 8.)
    y = nrm(bd) * .85 + (nrm(lo_) * .55 if sub else 0.) + nrm(filt(x, 2000, "high")) * .12
    put(bus, f, y, db, 0., onset_t(x))
def thump(f, db, sp=1., bus="hb"):
    x = L(f"k:hb_{rg.integers(0, 10):02d}") * 1.; x = speed(mono(x), sp * float(rg.uniform(.97, 1.03)))
    lo_ = filt(x, 600, "low"); bd = filt(np.tanh(nrm(lo_) * 6.), [160, 1000], "band")
    put(bus, f, nrm(lo_) * .35 + nrm(bd) * .8, db, 0., onset_t(x))
def tweez(f, db, pan=0.):                               # real tweezers recording + EL tick on top
    P(f, "fs568984", db - 2, t0=5.765, d=.3, align="onset", lo=500, pan=pan); P(f, "tweezer_tick", db - 4, align="peak", lo=900, pan=pan, vary=True)
def wh(f, db, kind="fast", pan=0., sp=1.):
    src = {"fast": "ve:whoosh_fast", "deep": "ve:whoosh_deep", "in": "ve:whoosh_in", "deep2": "fs877977", "short": "fs523978"}[kind]
    P(f, src, db, sp=sp, align="peak", pan=pan, bus="wh", hi=14000, st=True, vary=True)
    if kind in ("deep", "deep2", "in"): P(f, "ve:whoosh_deep", db - 5, sp=.75, align="peak", bus="wh", hi=450, vary=True)

# ================================================================ S01 hook: the spine is already in the meat; the lift
hit(1, -1, sub=True, bus="hk")                                          # cold-open hit on frame 1 (the loop lands here too)
P(1, "meat_pierce", -3, align="peak", bus="hk", ph=-4); P(1, "fs649982", -11, align="onset", hi=5000, bus="hk")
P(894, "ve:whoosh_in", -9, align="peak", bus="hk", st=True, hi=9000)   # the drop at the end flies into frame 1 (wraps)
wh(24, -16, "deep", pan=-.2)                                            # climb up the shaft
tweez(39, -6, pan=.15)                                                  # tweezers bite (press 37-42)
P(41, "rind_creak", -9, align="start", sp=.9, bus="hk", ph=-8); P(42, "fs876909", -16, sp=.8, align="start", hi=3500, bus="hk")
P(46, "meat_lift", -6, align="onset", bus="hk", ph=-6)                  # slab peels off the board
wh(55, -12, "deep2", pan=.2)                                            # pull back to the hanging slab
P(62, "meat_swing", -12, align="start", bus="hk", ph=-10)
P(65, "stat_pop", -2, align="peak", bus="hk", ph=-6); hit(65, -6, sub=True, bus="hk"); P(65, "fs253956", -10, align="onset", hi=8000, bus="hk")
P(93, "stat_pop", -16, align="peak", rev=True, sp=1.3)                  # pop shrinks away
# ================================================================ S02 the barbs (macro)
wh(114, -9, "in", pan=-.15)                                             # dive to the barbs
P(138, "stat_pop", -9, align="peak", sp=1.25, ph=-8)                    # arrow "backward"
P(150, "barb_zip", -1, align="start", sp=1.15, ph=-8); P(150, "fs882366", -18, align="onset", sp=1.4)
P(152, "ve:shimmer", -22, align="start", sp=1.2, st=True, hi=9000)
wh(171, -16, "fast", pan=.25)                                           # pan to the hook
P(180, "hook_ting", -7, align="onset", st=True); P(183, "ve:glass_note", -20, sp=1.5, align="onset", lo=600, st=True)
wh(199, -9, "fast", pan=-.25)                                           # match cut into the skin
# ================================================================ S03 yank -> rip, rewind, yank -> snap
tweez(200, -8)
P(205, "flesh_strain", -9, align="start", sp=.95, ph=-8); P(222, "fs876909", -13, sp=.85, align="start", hi=3000, ph=-8)
P(230, "flesh_strain", -12, align="start", sp=1.2)
P(239, "flesh_rip", -1, align="peak", ph=-2); hit(239, -3, sub=True); P(239, "fs649982", -10, align="onset", hi=6000)
P(244, "ve:ooze", -17, d=1.0, align="start")                            # torn tissue wobbles
P(263, "ve:tape_rewind", -1, align="start", hi=7000, ph=-6)
tweez(289, -8)
P(292, "flesh_strain", -11, align="start", sp=1.4, d=.5)
P(298, "tip_snap", -1, align="peak", ph=-3); P(298, "fs476831", -6, align="onset", hi=9000); hit(298, -4, sub=True)
P(313, "ve:glass_note", -16, sp=.6, align="onset", hi=3000, st=True)    # the stub glows: it's still in there
# ================================================================ S04 prickly pear
wh(341, -8, "deep", pan=.2)                                             # crane up and over into the hand world
P(352, "air_bed", -30, d=1.0, align="start", st=True)
wh(381, -15, "in", pan=-.2)
P(379, "bristle_fizz", -12, align="start", ph=-10, sp=.9); P(381, "fs382313", -22, align="start", d=1.2, lo=3000)
P(394, "ve:shimmer", -24, align="start", st=True, hi=9000, sp=1.3)
wh(409, -6, "fast", pan=.3); P(410, "pad_brush", -8, align="onset", ph=-10)
P(413, "skin_prick", -8, align="onset", ph=-8); P(413, "fs689720", -16, align="onset")
wh(426, -12, "deep2", pan=-.2); wh(443, -9, "in", pan=.15)              # swoop round the thumb, whip in
# ================================================================ S05 tape makes it worse
P(447, "tape_slap", -1, align="peak", ph=-4); hit(447, -9)
P(481, "tape_rip", -1, align="peak", ph=-4); P(481, "fs689720", -11, align="onset", sp=1.3)
P(490, "tip_snap", -16, align="peak", sp=1.5, hi=9000); P(493, "tip_snap", -18, align="peak", sp=1.8, hi=9000, pan=.2)
P(499, "sting", -3, align="onset", ph=-4); hit(499, -4, sub=True); P(499, "fs382313", -14, align="start", d=1.4, lo=1500)
for _b, _d in ((499, -5), (514, -9)): thump(_b, _d)
# ================================================================ S06 tweezers, glue, gauze, dry
wh(523, -16, "short", pan=-.2)
for _k, _f0 in enumerate((532, 549, 573)):
    pn = (-.15, .1, .2)[_k]
    tweez(_f0 - 3, -9, pan=pn); P(_f0, "pluck", -5, align="peak", pan=pn, ph=-8, vary=True); P(_f0 + 1, "fs253956", -18, align="onset", sp=1.3, pan=pn)
    wh(_f0 - 6, -20, "short", pan=pn)
wh(594, -14, "fast", pan=.3)                                            # glue bottle swings in
P(601, "glue_squeeze", -1, align="onset", ph=-8); P(604, "fs575333", -14, align="start", d=1.0)
P(617, "glue_spread", -3, align="start", ph=-8); P(620, "fs412919", -16, align="onset", d=.8)
wh(622, -18, "short", pan=-.3)
P(645, "gauze_pat", -5, align="onset", ph=-8); P(652, "ve:cotton_press", -12, align="peak")
P(664, "ve:ooze", -19, d=1.2, align="start")                            # glue wicks into the gauze
for _k in range(9):                                                     # "let it dry": time-lapse ticks speeding up
    q = 684 + 15 * (1 - (1 - _k / 8) ** 1.5)
    P(q, f"k:tickA_{rg.integers(0, 8):02d}", -15 + _k * .6, sp=1.05, align="onset", lo=900, bus="tick", vary=True)
P(690, "glue_dry", -10, align="start", ph=-10)
P(708, "ve:chime", -12, align="onset", st=True)                         # fix set: chime in the gap after "dry"
# ================================================================ S07 the peel (money shot)
wh(707, -13, "deep2", pan=.2)                                           # crane down to the graze
tweez(712, -7)
P(741, "peel_long", 1, t0=.45, align="start", sp=1.6, ph=-6)                   # one smooth pull, 741-776
P(741, "fs876909", -10, sp=1.3, align="start", hi=4000, d=1.2)
P(776, "peel_snap", -3, align="peak", ph=-6); P(777, "fs253956", -16, sp=.8, align="onset")
P(786, "bristle_fizz", -16, align="start", sp=1.2, d=1.0, hi=9000)      # the tiny spines come with it
wh(796, -17, "deep", pan=-.2)
# ================================================================ S08 95 % gone, loop
hit(834, 0, sub=True, bus="pay"); P(834, "stat_pop", 0, align="peak", bus="pay", ph=-3)
P(834, "counter_roll", -6, align="start", bus="pay", d=.55, ph=-10)     # counter 0 -> 95 over 834-850
P(850, "stat_pop", -6, align="peak", sp=1.15, bus="pay", ph=-6)         # lands on 95
wh(839, -9, "fast", pan=.3)                                             # the sheet whips away
P(848, "shine_sweep", -10, align="start", hi=12000)
for _k, (_f0, _sp) in enumerate(((855, 1.), (861, 1.19), (867, 1.41))):
    P(_f0 + 4, "sparkle", -6.5 - _k * .5, align="peak", sp=_sp, pan=(-.25, .25, 0)[_k], ph=-14)
wh(866, -18, "short", pan=-.2)                                          # last spine carried in
P(875, "spine_fall", -10, align="start", st=True, hi=12000)             # "gone": it drops
wh(878, -10, "fast", pan=.35)                                           # the hand pulls away
wh(884, -14, "deep", pan=0.)                                            # falling into the pork world

# ---------------------------------------------------------------- worlds: bright air outside, a soft wet bed in the skin slice
def loop_to(x, n): reps = int(np.ceil(n / len(x))) + 1; return np.concatenate([x] * reps)[:n]
inside = np.zeros(NS); inside[S(200):S(331)] = 1.; inside = uniform_filter1d(inside, int(.3 * SR))
air = loop_to(cut(L("air_bed"), 0., len(L("air_bed")) / SR, fi=.3, fo=.3), NS); air = filt(filt(air, 150, "high", 4), 9000, "low")
air *= 10 ** (-42 / 20) / (np.sqrt(np.mean(air ** 2)) + 1e-12)
wet = loop_to(cut(L("fs504641"), 2., 40., fi=.5, fo=.5), NS); wet = filt(filt(wet, 90, "high", 4), 2200, "low")
wet *= 10 ** (-41 / 20) / (np.sqrt(np.mean(wet ** 2)) + 1e-12)
BUS["amb"][:NS] += air * (1 - inside)[:, None] + wet * inside[:, None]

def ir(rt, lp, hp, pre, seed):
    r = np.random.default_rng(seed); n = int(rt * 1.2 * SR); t = np.arange(n) / SR
    y = r.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]; y = filt(filt(y, lp, "low"), hp, "high")
    y = np.concatenate([np.zeros((int(pre * SR), 2)), y]); y[:, 1] = .7 * y[:, 1] + .3 * y[:, 0]
    return y / np.sqrt((y ** 2).sum())
IR_ROOM, IR_SLICE = ir(.42, 7000, 250, .008, 1), ir(.65, 1800, 120, .012, 2)

# ---------------------------------------------------------------- music: 15-bar re-cut, bar lines on rip / snap / peel / 95 %
SRC_BEAT0, SRC_BAR = 1.045, 4 * 60 / 123.05; DST_BAR = NS / SR / 15.; SLOW = SRC_BAR / DST_BAR
MU = dec(MUSIC, ("-af", f"atempo={SLOW:.5f}"))
sbar = lambda b: (SRC_BEAT0 + b * SRC_BAR) / SLOW                       # source bar b in the stretched file (s)
SEGS = [(0, 4, 16), (4, 2, 40), (6, 2, 42), (8, 4, 48), (12, 2, 44), (14, 1, 52)]   # (dst bar, n bars, src bar)
mus = np.zeros((NS, 2)); XF = int(.025 * SR)
for d0, nb, s0 in SEGS:
    a = int(d0 * DST_BAR * SR); n = int(nb * DST_BAR * SR); i = int(sbar(s0) * SR)
    y = MU[i - XF:i + n + XF].copy(); w = np.ones(len(y)); w[:2 * XF] = np.sin(np.linspace(0, np.pi / 2, 2 * XF)) ** 2; w[-2 * XF:] = np.cos(np.linspace(0, np.pi / 2, 2 * XF)) ** 2
    j = a - XF
    if j < 0: mus[NS + j:] += (y[:-j] * w[:-j, None])[:NS - (NS + j)]; y, w, j = y[-j:], w[-j:], 0
    k = min(len(y), NS - j); mus[j:j + k] += y[:k] * w[:k, None]
    if j + len(y) > NS: mus[:j + len(y) - NS] += y[k:] * w[k:, None]          # crossfade tail wraps onto frame 1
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
mus = shelf(mus, 140, -5, "low"); mus = peq(mus, 260, -4.5, .8)
def env(keys):
    t = np.arange(NS) / SR; return np.interp(t, [k[0] for k in keys], [k[1] for k in keys])
bt = lambda b: b * DST_BAR
auto = env([(0, 1.6), (3.0, 1.5), (3.4, 1.2), (bt(4) - .36, 1.15), (bt(4) - .33, 0.), (bt(4) - .005, 0.), (bt(4), 1.25), (bt(5) - .27, 1.1), (bt(5) - .25, 0.),
            (bt(5) - .005, 0.), (bt(5), 1.2), (bt(6), 1.0), (bt(8) - .1, 1.1), (16.18, 1.1), (16.2, 0.), (T(499) - .005, 0.), (T(499), 1.3),
            (bt(9), 1.1), (bt(12) - .05, 1.1), (bt(12), .8), (bt(14) - .3, .95), (bt(14) - .28, 0.), (bt(14) - .005, 0.), (bt(14), 1.35),
            (NS / SR - .3, 1.25), (NS / SR, 1.2)])
mus *= auto[:, None]
rb, re_ = S(263), S(281); rv = mus[rb:re_][::-1] * .6                   # rewind: the music runs backwards with the picture
mus[rb:re_] = mus[rb:re_] * .1 + rv * np.hanning(re_ - rb)[:, None]
lpm = sosfiltfilt(butter(2, 2400, "low", fs=SR, output="sos"), mus, axis=0)   # inside the skin slice: a little muffled
mus = mus * (1 - .45 * inside)[:, None] + lpm * (.45 * inside)[:, None]

# ---------------------------------------------------------------- voice: locked take; light chain in the mix only
vo, s0 = sf.read(RT + "cactus_vo_LOCKED.wav"); assert s0 == SR, s0
vo = vo if vo.ndim == 1 else vo[:, 0]; vo = np.pad(vo, (0, max(0, NS - len(vo))))[:NS]
def comp(x, th_db, ratio, att, rel, det=.01):
    hop = int(.001 * SR); e = np.sqrt(uniform_filter1d(x ** 2, int(det * SR)))[::hop]; L_ = 20 * np.log10(e + 1e-9)
    gr = np.maximum(0, L_ - th_db) * (1 - 1 / ratio); g = np.zeros_like(gr); aa, rr = math.exp(-1 / (att * 1000)), math.exp(-1 / (rel * 1000)); s = 0.
    for i, v in enumerate(gr): s = aa * s + (1 - aa) * v if v > s else rr * s + (1 - rr) * v; g[i] = s
    return x * 10 ** (-np.interp(np.arange(len(x)), np.arange(len(g)) * hop, g) / 20), g
v = sosfilt(butter(2, 75, "high", fs=SR, output="sos"), vo)
v = peq(v, 320, -2.5, 1.0); v = peq(v, 3600, 2., .9); v = shelf(v, 9500, 2., "high")
sib = sosfiltfilt(butter(2, [5000, 9500], "band", fs=SR, output="sos"), v)
es = np.sqrt(uniform_filter1d(sib ** 2, int(.004 * SR))); ef = np.sqrt(uniform_filter1d(v ** 2, int(.02 * SR)))
gds = np.clip(20 * np.log10((es + 1e-9) / (ef + 1e-9)) + 4., 0, 6); gds = uniform_filter1d(maximum_filter1d(gds, int(.006 * SR)), int(.004 * SR))
v = v - sib * (1 - 10 ** (-gds / 20))
act0 = np.sqrt(uniform_filter1d(v ** 2, int(.03 * SR))); th = 20 * np.log10(np.percentile(act0[act0 > act0.max() * .05], 70) + 1e-9)
vo, GR = comp(v, th, 2.5, .006, .09)
vo = vo / np.abs(vo).max() * .89

# ---------------------------------------------------------------- mix
rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
ve = np.sqrt(uniform_filter1d(vo ** 2, int(.03 * SR))); act = uniform_filter1d(maximum_filter1d((ve > .04 * ve.max()).astype(float), int(.12 * SR)), int(.12 * SR))
vr = rms(vo[act > .9])
phb = lambda x: sosfiltfilt(butter(4, [300, 7000], "band", fs=SR, output="sos"), x, axis=0)
vph = rms(phb(vo)[act > .9]); gap = (act < .05) & (auto > .5)
mus *= vph * 10 ** (-10.5 / 20) / rms(phb(mus)[gap].mean(1))
hiM = sosfiltfilt(butter(2, 280, "high", fs=SR, output="sos"), mus, axis=0)
mus = mus - hiM * (1 - 10 ** (-10 * act / 20))[:, None] - (mus - hiM) * (1 - 10 ** (-4 * act / 20))[:, None]
G = vr / .1 * .75
def wrap(b):                                                            # circular bus: the tail past frame 894 plays over frame 1
    y = b[:NS].copy(); t = b[NS:]; y[:len(t)] += t[:NS]; return y
def carve(x, lo, hi, dbv):
    m = sosfiltfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0); return x - m * (1 - 10 ** (-dbv / 20)) * act[:, None]
fx = carve(wrap(BUS["fx"]) * G, 900, 4500, 5)
hitb = carve(wrap(BUS["hit"]) * G, 900, 4500, 4)
amb = carve(wrap(BUS["amb"]) * G, 700, 5000, 7)
hb = wrap(BUS["hb"]) * G * 10 ** (-3 / 20)
tick = carve(wrap(BUS["tick"]) * G * 10 ** (-6 / 20), 1500, 4500, 6)
whb = carve(wrap(BUS["wh"]) * G, 1200, 4000, 4)
hk = carve(wrap(BUS["hk"]) * G * 10 ** (1.5 / 20), 1500, 4000, 3)
pay = carve(wrap(BUS["pay"]) * G * 10 ** (-.5 / 20), 1500, 4000, 3)
dry = fx + hitb + hb + hk + pay
send_room = dry * ((1 - inside) * .14)[:, None]; send_slice = dry * (inside * .2)[:, None]
verb = fftconvolve(np.concatenate([send_room[-SR:], send_room]), IR_ROOM, axes=0)[SR:SR + NS] + \
       fftconvolve(np.concatenate([send_slice[-SR:], send_slice]), IR_SLICE, axes=0)[SR:SR + NS]          # circular reverb tails
sfx = fx + hitb + hb + tick + whb + amb + verb + hk + pay
sfx = sosfiltfilt(butter(2, 32, "high", fs=SR, output="sos"), sfx, axis=0); sfx = peq(sfx, 250, -3., .9)
SUBW = np.zeros(NS)
for _f in (1, 65, 239, 298, 499, 834): SUBW[max(0, S(_f) - int(.12 * SR)):S(_f) + int(1.2 * SR)] = 1.
SUBW = uniform_filter1d(SUBW, int(.1 * SR))
sfx = sfx - sosfiltfilt(butter(4, 70, "low", fs=SR, output="sos"), sfx, axis=0) * (1 - SUBW)[:, None]
def limit(x, c):
    g = np.minimum(1, c / np.maximum(np.abs(resample_poly(x, 4, 1, axis=0)).reshape(-1, 4, 2).max((1, 2)), 1e-9))
    w = int(.004 * SR); g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w); return x * g[:, None]
def meas(p):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]
    return [float(re.search(k + r":\s+(-?[\d.]+)", s).group(1)) for k in ("I", "LRA", "Peak")]
def monolow(x, fc=150):
    M = x.mean(1); Sd = (x[:, 0] - x[:, 1]) / 2; Sd = sosfiltfilt(butter(4, fc, "high", fs=SR, output="sos"), Sd)
    return np.stack([M + Sd, M - Sd], -1)
os.makedirs(RT + "audio", exist_ok=True)
tmp = f"D:/3d shorts/_temp/cactus_mix_raw_{TAG}.wav"; out = RT + f"audio/cactus_mix_{TAG}.wav"
m = monolow(vo[:, None] + mus + sfx)
g = 1.
for _ in range(6):
    y = limit(m * g, 10 ** (-2.4 / 20)); sf.write(tmp, y, SR, subtype="PCM_24"); I, LRA, TP = meas(tmp); g *= 10 ** ((-14.5 - I) / 20)
    if abs(I + 14.5) < .1: break
sf.write(out, y, SR, subtype="PCM_24")
for nm, x in (("vo", vo[:, None] * np.ones(2) * g), ("music", mus * g), ("sfx", sfx * g)): sf.write(RT + f"audio/stem_{nm}_{TAG}.wav", x, SR, subtype="PCM_24")
json.dump({"cues": LOG, "fallbacks": sorted(USED_FB)}, open(RT + f"audio/cues_{TAG}.json", "w"))
print(TAG, "LUFS", I, "LRA", LRA, "TP", TP, "| cues", len(LOG), "| fallbacks used:", sorted(USED_FB))
