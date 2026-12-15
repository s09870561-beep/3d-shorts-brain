# mix_cactus_v6.py : v6 sound design + master for the cactus reel (locked VO never written).   python mix_cactus_v6.py [tag]
# What changed from v5 (mix_cactus.py, kept as is):
#  * PICTURE-LOCKED: every cue is placed from the animation maths (anim.py / anim_k.py / anim_h.py windows and easing), not the
#    shot table. Continuous actions (tent, tape rip, glue spread, peel, counter) follow the real progress curve of the picture.
#  * REAL FIRST: each beat is built from real CC0 recordings (assets/cactus/sfx, splinter, veins). ElevenLabs foley is only a
#    top sweetener now (most EL slots measured thin: 7-11 kHz centroid, -44..-60 dB rms). No tanh "phone body" saturation layers.
#  * MOTION-DRIVEN WHOOSHES: 18 camera moves measured from the final frames (frame-difference speed); each whoosh is stretched so
#    its peak lands on the move's fastest frame, its envelope follows the speed curve, and its level scales with speed.
#  * GRANULAR MICRO-FOLEY: barbs ratchet on in sequence, glochids bloom one by one, the snagging barbs tick at the animation's
#    snag rate, tape snaps the stubs as it passes, glochids tick out along the peel line, the counter clicks on its digits.
#  * REWIND = the actual attempt-1 sound scrubbed backwards along the picture's own rewind curve (tape-scrub, not a stock sfx).
#  * SCALE TRICK: the tiny spine creaks like a loaded rope under half a pound (rope-friction recording, pitched up), creaking
#    at each pendulum turnaround with the swing's own decay.
#  * MUSIC RIDE: bar-by-bar level ride (v5 lost the music in S03-S05: -22..-25 dB under the voice in the phone band).
import numpy as np, soundfile as sf, subprocess, json, re, os, math, sys
from scipy.signal import butter, sosfilt, sosfiltfilt, lfilter, fftconvolve, resample_poly
from scipy.ndimage import uniform_filter1d, maximum_filter1d, minimum_filter1d
TAG = sys.argv[1] if len(sys.argv) > 1 else "v6"
SR = 48000; NF = 894; NS = int(round(NF / 30 * SR)); RT = "D:/3d shorts/cactus/"; rg = np.random.default_rng(11)
EL = RT + "audio/sfx_el/"; VEL = "D:/3d shorts/veins/audio/sfx_el/"; FS = "D:/3d shorts/assets/splinter/sfx/"
VS = "D:/3d shorts/assets/veins/sfx/"; CS = "D:/3d shorts/assets/cactus/sfx/"
MUSIC = "D:/3d shorts/assets/derinkuyu/audio/the_mountain-discovery-509555.mp3"
FLOW = "D:/3d shorts/_temp/cactus_sd6/flow.json"
T = lambda f: (f - 1) / 30.; S = lambda f: int(round(T(f) * SR))
def easeio(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def ease5(x): x = min(1., max(0., x)); return x * x * x * (x * (x * 6 - 15) + 10)
def eout(x): x = min(1., max(0., x)); return 1 - (1 - x) ** 3
def ein(x): x = min(1., max(0., x)); return x ** 3
def seg(f, a, b): return (f - a) / float(b - a)
def dec(p, extra=()):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, *extra, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
_c = {}
def L(name):
    """cNNN cactus CC0 | fsNNN splinter CC0 | vNNN veins CC0 | k:<kit> veins kit | ve:<slot> veins EL | else cactus EL slot"""
    if name not in _c:
        if name.startswith("c") and name[1:].isdigit(): p = CS + f"fs_{name[1:]}.mp3"
        elif name.startswith("fs"): p = FS + f"fs_{name[2:]}.mp3"
        elif name.startswith("v") and name[1:].isdigit(): p = VS + f"fs_{name[1:]}.mp3"
        elif name.startswith("k:"): p = VS + f"kit/{name[2:]}.wav"
        elif name.startswith("ve:"): p = VEL + name[3:] + ".wav"
        else: p = EL + name + ".wav"
        assert os.path.exists(p), p
        _c[name] = dec(p)
    return _c[name]
def mono(x):
    c = np.corrcoef(x[:, 0], x[:, 1])[0, 1] if np.std(x[:, 1]) > 0 else 1.
    m = x.mean(1) if c > .6 else x[:, 0]; return np.stack([m, m], -1)
def filt(x, f, kind, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x, axis=0)
def nrm(x): return x / (np.abs(x).max() + 1e-9)
def cut(x, t0, d, fi=.003, fo=.05):
    y = x[int(max(0, t0) * SR):int((t0 + d) * SR)].copy(); n = len(y)
    k, m = max(1, min(n // 2, int(fi * SR))), max(1, min(n // 2, int(fo * SR)))
    y[:k] *= np.linspace(0, 1, k)[:, None]; y[-m:] *= (np.linspace(1, 0, m) ** 1.5)[:, None]; return y
def speed(x, sp):
    n = len(x); idx = np.arange(int(n / sp)) * sp; return np.stack([np.interp(idx, np.arange(n), x[:, c]) for c in range(x.shape[1])], -1)
def peak_t(x): e = uniform_filter1d(np.abs(x).mean(1), int(.01 * SR)); return np.argmax(e) / SR
def onset_t(x, th=-12):
    e = uniform_filter1d(np.abs(x).mean(1), int(.005 * SR)); return np.argmax(20 * np.log10(e / e.max() + 1e-9) > th) / SR

BUSES = ("fx", "hit", "wh", "hk", "hb", "tick", "amb", "pay", "gr")
PAD = SR * 6
BUS = {k: np.zeros((NS + PAD, 2)) for k in BUSES}
LOG = []
def put(bus, f, x, db, pan=0., at=0., norm=True):
    x = (nrm(x) if norm else x) * 10 ** (db / 20); i = S(f) - int(at * SR)
    if i < 0:                                          # circular: what starts before frame 1 comes from the end of the loop
        pre = x[:-i]; x = x[-i:]; j = NS + i; BUS[bus][j:j + len(pre)] += pre; i = 0
    n = min(len(x), len(BUS[bus]) - i)
    gl, gr = math.cos((pan + 1) * math.pi / 4) * 1.414, math.sin((pan + 1) * math.pi / 4) * 1.414
    BUS[bus][i:i + n, 0] += x[:n, 0] * gl; BUS[bus][i:i + n, 1] += x[:n, 1] * gr
    LOG.append((round(float(f), 2), bus, round(float(db), 1)))
def P(f, name, db, pan=0., align="onset", t0=0., d=None, sp=1., hi=None, lo=None, rev=False, bus="fx", st=False, vary=False, fo=None):
    x = L(name); x = x if st else mono(x)
    x = cut(x, t0, len(x) / SR - t0, fo=fo or .02) if d is None else cut(x, t0, d, fo=fo or .05)
    if vary: sp *= float(rg.uniform(.96, 1.04)); db += float(rg.uniform(-1.2, 1.2))
    if sp != 1.: x = speed(x, sp)
    if lo: x = filt(x, lo, "high")
    if hi: x = filt(x, hi, "low")
    if rev: x = x[::-1].copy()
    at = onset_t(x) if align == "onset" else peak_t(x) if align == "peak" else 0. if align == "start" else float(align)
    put(bus, f, x, db, pan, at)

# ---------------------------------------------------------------- impacts (ZAZZ CC0; left channel via mono()) - real, no saturation
IMP = ["v754420", "v754421", "v754422", "v754424"]; _ik = [0]
def hit(f, db, sub=True, sp=1., bus="hit", bright=.18):
    src = IMP[_ik[0] % len(IMP)]; _ik[0] += 1
    x = mono(cut(L(src), 0., 1.2, fo=.5)); x = speed(x, sp * float(rg.uniform(.97, 1.03)))
    x = x * np.exp(-np.arange(len(x)) / SR / .4)[:, None]                    # tight: no long rumble tail eating loudness
    mid = filt(filt(x, 140, "high", 2), 2500, "low", 2)                      # the recording's own low-mid body (phone-audible)
    y = nrm(mid) * .9 + (nrm(filt(x, 100, "low")) * .35 if sub else 0.) + nrm(filt(x, 2000, "high")) * bright
    put(bus, f, y, db, 0., onset_t(x))
def beat(f, db, sp=1., bus="hb"):                                            # one real lub-dub, light low-pass, no saturation
    x = mono(L(f"k:hb_{rg.integers(0, 10):02d}") * 1.); x = speed(x, sp * float(rg.uniform(.97, 1.03)))
    x = filt(filt(x, 40, "high"), 1800, "low"); put(bus, f, x, db, 0., onset_t(x))
def tweez(f, db, pan=0.):                                                    # real tweezers click + a single ratchet tick for edge
    P(f, "fs568984", db, t0=5.765, d=.3, align="onset", lo=400, pan=pan)
    P(f, "c855775", db - 7, t0=2.97, d=.08, align="onset", sp=1.25, lo=1500, pan=pan)

# ---------------------------------------------------------------- grains: real micro-transients sliced from recordings
def bank(name, t0=0., t1=None, dur=.06, th=-20., gap=.05, maxn=80, lo=None):
    x = mono(L(name))[:, 0]; x = x[int(t0 * SR):int(t1 * SR) if t1 else len(x)]
    if lo: x = sosfilt(butter(2, lo, "high", fs=SR, output="sos"), x)
    e = uniform_filter1d(np.abs(x), int(.002 * SR)); db = 20 * np.log10(e / e.max() + 1e-9)
    w = int(gap * SR); mx = maximum_filter1d(e, 2 * w + 1); idx = np.where((e == mx) & (db > th))[0]
    out = []; n = int(dur * SR); pre = int(.003 * SR)
    for i in idx[:maxn]:
        g = x[max(0, i - pre):i - pre + n].copy()
        if len(g) < n // 2: continue
        k = int(.001 * SR); g[:k] *= np.linspace(0, 1, k); g[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR)) ** 2
        out.append(g / (np.abs(g).max() + 1e-9))
    assert out, name
    return out
def grains(frames, gb, db, bus="gr", sp=(1., 1.), pan=0., spread=0., dbj=1.5, hi=None, lo=None, ramp=None):
    for j, f in enumerate(frames):
        g = gb[int(rg.integers(0, len(gb)))]
        s = sp[0] + (sp[1] - sp[0]) * (j / max(1, len(frames) - 1)) if len(sp) == 2 else sp[j]
        y = np.stack([g, g], -1); y = speed(y, s * float(rg.uniform(.97, 1.03)))
        if lo: y = filt(y, lo, "high")
        if hi: y = filt(y, hi, "low")
        d = db + float(rg.uniform(-dbj, dbj)) + (ramp[j] if ramp is not None else 0.)
        put(bus, f, y, d, float(np.clip(pan + rg.uniform(-spread, spread), -1, 1)), .003)

# ---------------------------------------------------------------- velocity-follow: a texture driven by the picture's progress curve
def vfollow(name, t0, f0, f1, prog, db, rate=(.85, 1.15), bus="fx", pan=0., lo=None, hi=None, pw=.7, floor=0., st=False, tail=.08):
    n = S(f1) - S(f0); fr = f0 + np.arange(n) / SR * 30.
    pk = np.array([prog(v) for v in fr[::48]]); p = np.interp(np.arange(n), np.arange(len(pk)) * 48, pk)
    v = np.maximum(np.gradient(p), 0); v = np.clip(uniform_filter1d(v, int(.012 * SR)), 0, None); v /= v.max() + 1e-12
    r = rate[0] + (rate[1] - rate[0]) * v; pos = t0 * SR + np.cumsum(r)
    x = L(name) if st else mono(L(name)); assert pos[-1] < len(x), (name, pos[-1] / SR, len(x) / SR)
    y = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in range(2)], -1)
    env = floor + (1 - floor) * v ** pw; y *= env[:, None]
    tl = int(tail * SR); y = np.concatenate([y, np.zeros((tl, 2))])
    k = int(.003 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]
    if lo: y = filt(y, lo, "high")
    if hi: y = filt(y, hi, "low")
    put(bus, f0, y, db, pan, 0.)

# ---------------------------------------------------------------- motion-driven whooshes (speed measured on the final frames)
MOT = uniform_filter1d(np.array(json.load(open(FLOW))["diff"][:NF], float), 3)
WH = {"fast": "ve:whoosh_fast", "in": "ve:whoosh_in", "heavy": "fs877977", "short": "fs523978", "vent": "fs569427"}
def mwhoosh(a, b, kind="fast", db=None, pan=0., low=0., rev=False, drift=0.):
    sg = MOT[a - 1:b]; p = a + int(np.argmax(sg)); pk = float(sg.max())
    if db is None: db = -17. + 11. * float(np.clip((pk - 6.) / 26., 0, 1))
    x = cut(L(WH[kind]), 0., len(L(WH[kind])) / SR, fo=.05); x = x[::-1].copy() if rev else x
    tp = peak_t(x); sp = float(np.clip(tp / max(.12, (p - a) / 30.), .6, 1.7)); x = speed(x, sp); tp = peak_t(x)
    tf = (np.arange(len(x)) / SR - tp) * 30. + p
    m = np.interp(tf, np.arange(1, NF + 1), MOT, left=0., right=0.) / pk
    env = uniform_filter1d(np.clip(.3 + .7 * m, 0, 1) ** .8, int(.02 * SR)); x = filt(x * env[:, None], 14000, "low")
    if drift:                                                                   # pan travels with the move
        pn = np.clip(np.linspace(-drift, drift, len(x)) + pan, -1, 1); x = np.stack([x[:, 0] * np.cos((pn + 1) * np.pi / 4) * 1.414, x[:, 1] * np.sin((pn + 1) * np.pi / 4) * 1.414], -1); pan = 0.
    put("wh", p, x, db, pan, tp)
    if low:                                                                     # weight layer under 450 Hz for big moves
        y = speed(cut(L("ve:whoosh_deep"), 0., 1.76, fo=.2), .8); y = filt(y, 450, "low"); put("wh", p, y, db + low, 0., peak_t(y))
    return p, pk

# ======================================================================================== S01 (1-98): the spine holds half a pound
# f1: the tip bites into the rind (EMBED 1-9). This is also the loop landing of the fall from 877-894.
P(1, "c266890", -3, align="peak", sp=1.15, bus="hk")                        # wet skin smack (real meat slap)
P(1, "ve:needle_pop", -9, align="peak", sp=.9, bus="hk")                    # the puncture
P(1, "meat_pierce", -12, align="peak", bus="hk", lo=1500)                    # EL top: fine crunch of the tip
P(2, "fs649982", -13, align="onset", hi=5000, bus="hk")                      # wet settle
hit(1, -2, sub=True, bus="hk")                                               # cold-open / loop-landing hit
P(3, "fs536187", -16, t0=0., d=.45, align="start", sp=1.2, bus="hk")          # rind tightens around the tip (embed 1-9)
mwhoosh(10, 34, "short", db=-21, drift=.2)                                   # tilt up the shaft
tweez(37, -8, pan=.1)                                                        # tweezers bite before the press (37-42)
# load 40-50: the spine bows and the rind tents. Scale trick: the tiny spine creaks like a loaded mooring rope.
P(40, "c862995", -6, t0=1.54, d=.55, align="start", sp=1.35, bus="hk")
P(41, "rind_creak", -14, align="start", sp=.9, bus="hk", lo=600)
P(43, "c211605", -9, t0=2.10, d=.55, align="start", sp=.9, bus="hk", hi=6000)     # rind/fat sucks off the board (pivot 43-56)
P(48, "c177017", -12, t0=46.80, d=.6, align="start", bus="hk", hi=6000)
P(56, "c540077", -10, align="peak", sp=.85, bus="hk", hi=5000)               # last corner leaves the board: wet "thup"
mwhoosh(43, 70, "heavy", db=-8, low=-6, drift=.25)                            # the slab rushes past and the camera pulls back
P(62, "meat_swing", -14, align="start", bus="hk")
# free pendulum from 57: a = 11 deg * exp(-k/19) * sin(2 pi k / 17) -> load peaks at each turnaround (k = 4.25 + 8.5 n)
for _n in range(5):
    _f = 57 + 4.25 + 8.5 * _n; _a = math.exp(-(_f - 57) / 19.)
    _seg = (1.54, 2.98, 4.42, 5.86, 7.30)[_n]
    P(_f - 2, "c862995", -9 + 20 * math.log10(_a), t0=_seg, d=.42, align="start", sp=1.45 + .03 * _n, bus="hk", pan=(-.12, .12)[_n % 2])
    if _n < 3: P(_f - 1, "c557378", -20 + 20 * math.log10(_a), t0=(.36, 3.36, 7.42)[_n], d=.35, align="start", sp=1.6, bus="hk", lo=300)
# 65: "pound" -> the 1/2 LB pop (scale-in 65-71 with overshoot)
P(65, "stat_pop", -3, align="peak", bus="pay"); P(65, "fs253956", -8, align="onset", sp=.9, bus="pay")
hit(65, -6, sub=True, bus="pay")
P(65, "c678254", -14, t0=.82, d=.18, align="onset", sp=.9, bus="pay", lo=800)  # mechanical lock-in under the pop
P(93, "stat_pop", -17, align="peak", rev=True, sp=1.3)                       # pop shrinks away (93-98)

# ======================================================================================== S02 (99-199): the barbs, macro
mwhoosh(99, 122, "in", db=-9, low=-7, drift=-.2)                               # dive to the entry point (fastest 116)
P(121, "fs536187", -22, t0=.0, d=.3, align="start", sp=.8, lo=200)             # the camera "lands" in the macro world
# barbs ratchet on from the tip upward, 129-140, accelerating: zip-tie ratchet + zipper teeth (real barbs-on-a-shaft sound)
_bz = bank("c855775", 1.4, 9.0, dur=.05, th=-16, gap=.06, lo=700)
_zt = bank("c51176", .45, 1.45, dur=.05, th=-14, gap=.05)
_fr = [129 + 11 * (1 - (1 - j / 21) ** 1.4) for j in range(22)]
grains(_fr, _bz, -3, sp=(1.1, 1.45), spread=.15, ramp=np.linspace(-5, 0, 22))
grains(_fr[::2], _zt, -8, sp=(1.2, 1.5), spread=.1, ramp=np.linspace(-4, 0, 11))
P(129, "barb_zip", -9, align="start", sp=1.05, hi=11000)                     # EL zip as a high top layer
P(138, "fs168861", -12, align="onset", sp=1.3)                                # arrow springs up (eback 138-144)
P(138, "ve:whoosh_fast", -24, align="peak", sp=1.6, lo=2500, st=True)
P(165, "fs168861", -22, align="onset", sp=1.6, rev=True)                      # arrow shrinks (165-170)
P(149, "ve:shimmer", -15, align="start", sp=.92, st=True, hi=11000)            # peach outline glows on and sweeps 150-176
P(150, "c169853", -21, t0=.95, d=1.4, align="start", sp=1.0, st=True, lo=1500)
mwhoosh(141, 180, "vent", db=-23)                                              # the slow track along the shaft
mwhoosh(166, 178, "short", db=-17, pan=-.3, drift=.3)                          # the hook swings in from the left (168-181)
P(180, "hook_ting", -10, align="onset", st=True, d=.7, fo=.35)                                # settles in the same pose as a barb
P(181, "c593220", -13, align="peak", sp=1.5, lo=1500)
P(188, "hook_ting", -22, align="onset", sp=1.06, st=True)                     # small rock (181-190)
mwhoosh(191, 206, "fast", db=-7, low=-8, drift=-.3)                             # whip down the shaft, world swaps at 200
P(201, "fs515620", -17, align="onset", sp=.8, hi=3500)                         # soft wet arrival in the skin slice

# ======================================================================================== S03 (200-330): rip, rewind, snap
# attempt 1 (a = f - 200): press 0-3, pull 3-38 with snags sin(2.6 a) (period 2.42 frames), rip at a = 39 (f 239)
tweez(200, -9)
vfollow("fs876909", .05, 203, 239, lambda f: (lambda a: .0018 * eout(seg(a, 3, 6)) + .0060 * ein(seg(a, 3, 38)) ** .8)(f - 200), -9,
        rate=(.75, 1.05), pw=.5, floor=.25, hi=7000)                           # the skin stretches (rubber stretch)
P(206, "flesh_strain", -15, align="start", sp=.85, hi=9000)
P(222, "fs536187", -12, t0=.0, d=1.0, align="start", sp=.95)                    # leather creak: the tent tightens
_sn = [200 + (2 * math.pi * k + math.pi / 2) / 2.6 for k in range(16)]; _sn = [f for f in _sn if 206 <= f <= 238]
grains(_sn, _bz, -16, sp=(1.0, 1.25), ramp=np.linspace(-6, 2, len(_sn)), lo=900)   # each barb snags and slips
for _b, _d in ((208, -16), (223, -13), (233, -11)): beat(_b, _d)               # pulse rises under the tension
# RIP at 239: the plug of flesh tears out on the barbs; 2-frame shake
P(239, "flesh_rip", -4, align="peak", hi=12000)
P(239, "ve:wet_tear", -5, align="peak")
P(239, "c177017", -6, t0=46.85, d=.55, align="start", hi=7000)
P(239, "fs649982", -9, align="onset", hi=6000)
hit(239, -3, sub=True)
mwhoosh(238, 248, "short", db=-19, drift=.2)                                    # the spine flies up wearing the tissue
P(241, "ve:ooze", -18, d=1.2, align="start")                                   # torn tissue wobbles (exp(-k/3.2))
P(244, "fs412919", -19, align="onset", sp=1.1)
P(251, "fs546279", -18, align="onset", sp=1.1); P(259, "fs842164", -21, align="onset", sp=1.25)   # it drips while we look
# REWIND 263-280: scrub the actual attempt-1 sound backwards along the picture's curve a = 62 (1 - ease5(k))
def scrub():
    src = (BUS["fx"] + BUS["gr"])[S(200):S(263)].copy()                       # foley only: no sub hits / beats
    n = S(281) - S(263); fr = 263 + np.arange(n) / SR * 30.
    a = np.array([62. * (1 - ease5(seg(v, 263, 280))) for v in fr[::48]]); a = np.interp(np.arange(n), np.arange(len(a)) * 48, a)
    pos = np.clip(a / 30. * SR, 0, len(src) - 1)
    y = np.stack([np.interp(pos, np.arange(len(src)), src[:, c]) for c in range(2)], -1)
    y = filt(y, 350, "high", 4); k = int(.01 * SR); y[:k] *= np.linspace(0, 1, k)[:, None]; y[-k:] *= np.linspace(1, 0, k)[:, None]
    put("fx", 263, y, -3, 0., 0.)
scrub()
P(263, "ve:tape_rewind", -6, align="start", hi=7000)
P(280, "c428336", -16, align="peak", sp=1.4, lo=300)                           # snaps back into place (280)
# attempt 2 (b = f - 281): press 289-291, grip and tent 292-297, SNAP at 298
tweez(289, -8)
vfollow("fs876909", 2.2, 292, 298.5, lambda f: ein(seg(f - 281, 11, 17)) ** .7, -12, rate=(1.0, 1.4), pw=.5, floor=.3, hi=7000)
P(293, "flesh_strain", -15, align="start", sp=1.5, d=.3)
P(298, "tip_snap", -3, align="peak", hi=12000)
P(298, "fs476831", -4, align="onset", hi=10000)
P(298, "fs683793", -14, t0=0., d=.25, align="onset", sp=1.2)
hit(298, -3, sub=True)
mwhoosh(297, 303, "short", db=-18, drift=-.3)                                   # the top flies out of frame
P(300, "c170237", -24, align="onset", sp=.5, st=True, lo=1200, fo=.8)          # ringing silence after the snap (music is cut)
mwhoosh(300, 338, "vent", db=-24)                                               # slow push onto the stub
P(313, "ve:glass_note", -15, sp=.6, align="onset", hi=3000, st=True)            # stub outline glows (313-319)
P(313, "c428337", -22, align="peak", sp=.7)

# ======================================================================================== S04 (331-430): prickly pear
mwhoosh(330, 339, "fast", db=-8, drift=.35)                                      # crane up off the slice into the sky (fastest 334)
mwhoosh(339, 352, "in", db=-12, low=-9, drift=-.2)                               # and down onto the pad + hand
P(342, "c616859", -18, t0=1.55, d=.5, align="start", sp=1.3, hi=6000)           # the pad sways into frame
mwhoosh(358, 393, "in", db=-12, low=-9)                                          # push into the areole (fastest ~383)
# 379-393: hundreds of glochids pop up, onsets spread evenly over 14 frames, each springs over 5 frames (eback overshoot)
_pc = bank("c400927", .5, 9.0, dur=.035, th=-24, gap=.02, maxn=120, lo=1500)
_on = sorted(379 + 14 * rg.random(70))
grains(_on, _pc, -10, sp=(1.5, 1.9), spread=.35, dbj=4, lo=1200)
grains(sorted(379 + 14 * rg.random(16)), _bz, -9, sp=(1.6, 2.0), spread=.3, dbj=3)
P(379, "bristle_fizz", -11, align="start", sp=.95, hi=12000)
vfollow("c863467", .8, 379, 398, lambda f: min(1, max(0, (f - 379) / 14.)), -16, rate=(1.2, 1.4), floor=.15, lo=1500, pw=.4)
P(394, "ve:whoosh_fast", -27, align="start", sp=.55, lo=3000, st=True)          # one human hair drifts across (394-414)
p_, _ = mwhoosh(403, 414, "fast", db=-6, low=-8, drift=.4)                       # swing to the fingertip press (fastest 409)
P(413, "skin_prick", -14, align="onset", lo=1500)                                # fingertips press into the tuft (413-417)
P(413, "fs689720", -13, align="onset")
P(413, "fs536187", -16, t0=.0, d=.35, align="start", sp=1.1)
_gc = bank("c863467", .5, 7.0, dur=.03, th=-18, gap=.02, maxn=60, lo=2000)
grains(sorted(413 + 4 * rg.random(14)), _gc, -16, sp=(1.6, 2.0), spread=.3)      # the tuft lets go into the skin
mwhoosh(418, 436, "heavy", db=-9, low=-8, drift=-.35)                            # hand swings to the camera (fastest ~424)
mwhoosh(438, 447, "in", db=-11, drift=.2)                                        # whip-push onto the palm

# ======================================================================================== S05 (431-514): tape makes it worse
P(439, "c369915", -18, t0=.05, d=.6, align="start", sp=1.0, hi=10000)           # tape approaches (438-447): crinkle
P(447, "c266890", -1, align="peak", sp=1.35)                                     # SLAP on "tape?" (447): skin smack
P(447, "tape_slap", -6, align="peak")
P(447, "c369915", -12, t0=2.85, d=.35, align="onset", sp=1.1)
hit(447, -10, sub=False)
P(452, "c369915", -24, t0=1.75, d=.4, align="start", sp=.9)                      # settles while the question hangs
# RIP 480-489: wp = ease5(seg(f, 480, 489)); stubs snap at the skin line as the edge passes (480-488)
vfollow("c618541", 1.70, 480, 490, lambda f: ease5(seg(f, 480, 489)), -3, rate=(.8, 1.2), pw=.6, floor=.05)
P(480, "c800275", -6, align="onset", t0=0., d=.5)                                # tape off skin
P(481, "tape_rip", -9, align="peak")
_ps = bank("fs476831", 0., None, dur=.05, th=-20, gap=.03, maxn=20) + bank("fs476830", 0., None, dur=.05, th=-20, gap=.03, maxn=20)
grains([480.5 + k * 1.0 + rg.uniform(-.3, .3) for k in range(8)], _ps, -13, sp=(1.8, 2.3), spread=.4, dbj=3)
mwhoosh(488, 500, "short", db=-17, drift=.4)                                     # tape flies off (489-499)
P(490, "c369915", -20, t0=2.4, d=.6, align="start", sp=1.2)
# 499-514 "worse": red inflammation blooms round every stub
P(499, "sting", -12, align="onset", hi=12000)
P(499, "fs382313", -12, align="start", d=1.4, lo=1200)
hit(499, -5, sub=True)
for _b, _d in ((499, -6), (514, -10)): beat(_b, _d, sp=.92)
mwhoosh(480, 514, "vent", db=-25)                                               # creeping dutch roll

# ======================================================================================== S06 (515-699): tweezers, glue, gauze, dry
mwhoosh(515, 531, "short", db=-19, drift=-.2)                                    # calm rise to overhead
_tg = [1., 1.122, 1.26]                                                           # each pluck a whole tone higher: satisfying
for _k, _f0 in enumerate((532, 549, 573)):
    pn = (-.12, .05, .22)[_k]
    P(_f0 - 10, "ve:whoosh_fast", -26, align="start", sp=1.5, lo=2500, pan=pn, st=True)  # tweezers glide in (f0-10..f0-3)
    tweez(_f0 - 3, -10, pan=pn)                                                    # close on the spine
    P(_f0 - 2, "fs536187", -19, t0=0., d=.15, align="start", sp=1.4, pan=pn)       # a squeeze of skin (f0-2..f0)
    vfollow("c51176", .5, _f0, _f0 + 9, lambda f, a=_f0: eout(seg(f, a, a + 9)) ** 1.2, -3, rate=(1.2 * _tg[_k], 1.7 * _tg[_k]),
            pw=.8, pan=pn, lo=900)
    P(_f0 + .5, "c848519", -6, align="peak", sp=1.5 * _tg[_k], pan=pn, hi=9000)   # crisp "schk" as it frees                                                # slides out along its axis (zipper teeth = barbs)
    P(_f0 + .5, "fs253956", -2, align="onset", sp=1.2 * _tg[_k], pan=pn)          # clean release pop
    P(_f0 + 1, "c170237", -13, align="onset", sp=1.6 * _tg[_k], pan=pn, st=True, fo=.4)
mwhoosh(588, 601, "short", db=-17, drift=.3)                                     # glue bottle swings in (588-600)
P(590, "c504951", -18, t0=13.05, d=.5, align="start")                            # plastic handling
P(601, "c445973", -6, align="peak")                                              # SQUEEZE (601-607)
P(602, "c567896", -8, t0=18.10, d=.7, align="start")                             # glue squirts out
P(603, "glue_squeeze", -16, align="onset", hi=10000)
P(606, "fs734835", -13, align="onset", sp=1.1)                                   # the bead lands (602-612)
mwhoosh(612, 627, "short", db=-19, drift=.35)                                    # bottle leaves (612-627)
vfollow("c211605", 5.2, 617, 641, lambda f: ease5(seg(f, 617, 640)), -3, rate=(.8, 1.1), pw=.6, floor=.1, hi=7000)  # spread 617-640
vfollow("fs575333", .5, 617, 641, lambda f: ease5(seg(f, 617, 640)), -8, rate=(.9, 1.1), pw=.6, floor=.1)
P(619, "glue_spread", -18, align="start", hi=10000)
# gauze 640-664: floats down; the centre lands first, edges flutter after
vfollow("c616859", 4.6, 640, 657, lambda f: ease5(seg(f, 640, 664)), -14, rate=(1.4, 1.8), pw=.6, floor=.2, hi=6000)
P(656, "c517729", -10, align="peak", sp=1.15)                                    # it lands (soft cloth)
P(658, "ve:cotton_press", -14, align="peak")
P(661, "fs546086", -19, align="onset", sp=1.2)                                    # wet contact with the glue
vfollow("glue_dry", .0, 662, 692, lambda f: ease5(seg(f, 660, 692)), -20, rate=(.9, 1.0), floor=.3, pw=.3)   # glue wicks up
# "let it dry" 685-699: time-lapse; ticks speed up, the glue goes matte (690-699) and tightens
for _k in range(10):
    q = 684 + 15 * (1 - (1 - _k / 9) ** 1.6)
    P(q, f"k:tickA_{rg.integers(0, 8):02d}", -16 + _k * .7, sp=1.05 + _k * .02, align="onset", lo=900, bus="tick", vary=True)
vfollow("c863467", 2.0, 689, 700, lambda f: ease5(seg(f, 690, 699)), -17, rate=(1.0, 1.3), floor=.1, lo=1500)
P(686, "fs876909", -22, t0=4.0, d=.45, align="start", sp=1.3, hi=5000)           # it tightens
P(699, "ve:whoosh_in", -18, align="peak", st=True, hi=9000)                      # into the drop

# ======================================================================================== S07 (700-833): the peel
mwhoosh(700, 714, "heavy", db=-11, low=-9, drift=-.3)                            # drop to the grazing angle
P(706, "ve:whoosh_fast", -26, align="start", sp=1.5, lo=2500, st=True)
tweez(712, -7)                                                                   # pinch the corner (712)
P(708, "ve:chime", -14, align="onset", st=True)                                   # "fix set" chime in the gap after "dry"
P(716, "fs876909", -20, t0=4.0, d=.9, align="start", sp=.8, hi=4000)              # tension builds before the pull
# ONE SMOOTH PULL 741-776: wp = ease5(seg(f, 741, 776)) ** .9
_pp = lambda f: ease5(seg(f, 741, 776)) ** .9
vfollow("c569183", 1.6, 741, 777, _pp, 2, rate=(.8, 1.15), pw=.55, floor=.06)   # real tape peel, body ~1 kHz
vfollow("c142645", 1.0, 741, 777, _pp, -4, rate=(.85, 1.1), pw=.8, floor=.0, lo=1500)   # sticky crackle on top
vfollow("peel_long", .5, 741, 777, _pp, -14, rate=(.9, 1.1), pw=.8, hi=12000)
_pf = []; _acc = 0.
for _f in np.arange(741, 776, .25):                                              # glochids slide out along the peel line
    _acc += (_pp(_f + .25) - _pp(_f)) * 55
    while _acc > 1: _pf.append(float(_f + rg.uniform(0, .25))); _acc -= 1
grains(_pf, _gc, -12, sp=(1.7, 2.1), spread=.25, dbj=3, lo=2500)
P(776, "peel_snap", 0, align="peak")                                             # the last edge lets go (776)
P(776, "c848519", -2, align="peak", sp=1.1)
P(777, "fs253956", -17, sp=.8, align="onset")
# 778-812: the sheet lifts free and turns over; its studded underside catches the light
vfollow("c616859", 10.7, 778, 813, lambda f: ease5(seg(f, 778, 812)), -19, rate=(.9, 1.2), pw=.7, floor=.05, hi=5000)
mwhoosh(785, 810, "vent", db=-21, drift=.2)
P(784, "ve:shimmer", -14, align="start", sp=.85, st=True, hi=12000)               # "tiny spines" glint
P(790, "c398496", -22, t0=0., d=1.6, align="onset", sp=1.5, lo=1500)             # glass chime, a sparkle of glochids

# ======================================================================================== S08 (834-894): 95 %, gone, loop
hit(834, -1, sub=True, bus="pay")
P(834, "stat_pop", -2, align="peak", bus="pay")
P(834, "fs253956", -9, align="onset", sp=.85, bus="pay")
mwhoosh(834, 848, "fast", db=-8, drift=.4)                                       # tweezers whip the sheet up and out (834-846)
# counter: val = round(95 * ease5(seg(f, 834, 850))); a click on every 5th value, pitch rising with the count
_fg = np.arange(834, 850.001, .01); _val = np.round(95 * np.array([ease5(seg(v, 834, 850)) for v in _fg]))
_cf = [float(_fg[np.argmax(_val >= n)]) for n in range(5, 96, 5)]
_lk = bank("c678254", .2, 1.7, dur=.05, th=-14, gap=.08) + bank("c555322", 21.0, 40.0, dur=.05, th=-18, gap=.15, maxn=10)
grains(_cf, _lk, -9, bus="pay", sp=(1.0, 1.5), spread=.1, ramp=np.linspace(-6, 0, len(_cf)), lo=600)
P(850, "c678254", -2, t0=.80, d=.25, align="onset", sp=.85, bus="pay")           # 95 LOCKS (overshoot 850-855)
P(850, "stat_pop", -4, align="peak", sp=1.15, bus="pay")
hit(850, -8, sub=False, bus="pay")
vfollow("shine_sweep", .1, 846, 875, lambda f: ease5(seg(f, 846, 874)), -12, rate=(.55, .8), pw=.5, floor=.15, st=True)  # glint sweep
for _k, (_f0, _sp) in enumerate(((855, 1.), (861, 1.19), (867, 1.335))):      # three sparkles, a rising triad
    P(_f0 + 2, "sparkle", -9 - _k * .5, align="peak", sp=_sp, pan=(-.25, .25, 0)[_k])
    P(_f0 + 2, "c593220", -15 - _k * .5, align="peak", sp=1.7 * _sp, pan=(-.25, .25, 0)[_k])
P(872, "stat_pop", -18, align="peak", rev=True, sp=1.3, bus="pay")               # 95 % shrinks away (872-878)
mwhoosh(874, 882, "heavy", db=-7, low=-9, drift=-.4)                             # the hand pulls away (fastest 879)
P(877, "spine_fall", -10, align="start", st=True, hi=12000)                      # the last spine drops ...
mwhoosh(884, 894, "in", db=-9, drift=.15)                                         # ... the camera follows it down into frame 1

# ---------------------------------------------------------------- worlds: dry desert air outside, a soft wet bed inside the skin slice
def loop_to(x, n): reps = int(np.ceil(n / len(x))) + 1; return np.concatenate([x] * reps)[:n]
inside = np.zeros(NS); inside[S(200):S(331)] = 1.; inside = uniform_filter1d(inside, int(.3 * SR))
macro = np.zeros(NS); macro[S(122):S(192)] = 1.; macro = uniform_filter1d(macro, int(.4 * SR))
air = loop_to(cut(L("c697217"), .5, 40., fi=.8, fo=.8), NS); air = filt(filt(air, 160, "high", 4), 7500, "low")
air *= 10 ** (-43 / 20) / (np.sqrt(np.mean(air ** 2)) + 1e-12)
room = loop_to(cut(L("v744447"), 1., 25., fi=.5, fo=.5), NS); room = filt(filt(room, 120, "high", 4), 6000, "low")
room *= 10 ** (-47 / 20) / (np.sqrt(np.mean(room ** 2)) + 1e-12)
wet = loop_to(cut(L("fs504641"), 2., 40., fi=.5, fo=.5), NS); wet = filt(filt(wet, 90, "high", 4), 2200, "low")
wet *= 10 ** (-40 / 20) / (np.sqrt(np.mean(wet ** 2)) + 1e-12)
BUS["amb"][:NS] += air * ((1 - inside) * (1 - .5 * macro))[:, None] + room * macro[:, None] + wet * inside[:, None]

def ir(rt, lp, hp, pre, seed):
    r = np.random.default_rng(seed); n = int(rt * 1.2 * SR); t = np.arange(n) / SR
    y = r.standard_normal((n, 2)) * np.exp(-6.9 * t / rt)[:, None]; y = filt(filt(y, lp, "low"), hp, "high")
    y = np.concatenate([np.zeros((int(pre * SR), 2)), y]); y[:, 1] = .7 * y[:, 1] + .3 * y[:, 0]
    return y / np.sqrt((y ** 2).sum())
IR_ROOM, IR_SLICE = ir(.42, 7000, 250, .008, 1), ir(.65, 1800, 120, .012, 2)

# ---------------------------------------------------------------- music: 15-bar re-cut (v5), bar lines on rip / snap / peel / 95 %
SRC_BEAT0, SRC_BAR = 1.045, 4 * 60 / 123.05; DST_BAR = NS / SR / 15.; SLOW = SRC_BAR / DST_BAR
MU = dec(MUSIC, ("-af", f"atempo={SLOW:.5f}"))
sbar = lambda b: (SRC_BEAT0 + b * SRC_BAR) / SLOW
SEGS = [(0, 4, 16), (4, 2, 40), (6, 2, 42), (8, 4, 48), (12, 2, 44), (14, 1, 52)]
mus = np.zeros((NS, 2)); XF = int(.025 * SR)
for d0, nb, s0 in SEGS:
    a = int(d0 * DST_BAR * SR); n = int(nb * DST_BAR * SR); i = int(sbar(s0) * SR)
    y = MU[i - XF:i + n + XF].copy(); w = np.ones(len(y)); w[:2 * XF] = np.sin(np.linspace(0, np.pi / 2, 2 * XF)) ** 2; w[-2 * XF:] = np.cos(np.linspace(0, np.pi / 2, 2 * XF)) ** 2
    j = a - XF
    if j < 0: mus[NS + j:] += (y[:-j] * w[:-j, None])[:NS - (NS + j)]; y, w, j = y[-j:], w[-j:], 0
    k = min(len(y), NS - j); mus[j:j + k] += y[:k] * w[:k, None]
    if j + len(y) > NS: mus[:j + len(y) - NS] += y[k:] * w[k:, None]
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
phb = lambda x: sosfiltfilt(butter(4, [300, 5000], "band", fs=SR, output="sos"), x, axis=0)
# bar ride: level each bar's phone-band energy to a story curve (dB), so the bed never vanishes mid-reel
RIDE = [0, -.5, -.5, -1., -2.5, -1.5, 0., 0., -1., -.5, -.5, -.5, 0., 0., 1.]
pm = phb(mus).mean(1); bl = []
for b in range(15):
    q = pm[int(b * DST_BAR * SR):int((b + 1) * DST_BAR * SR)]; bl.append(20 * np.log10(np.sqrt(np.mean(q ** 2)) + 1e-9))
ref = float(np.median(bl)); gb = np.clip(np.array(RIDE) - (np.array(bl) - ref), -8, 8)
gcurve = np.interp(np.arange(NS) / SR, (np.arange(15) + .5) * DST_BAR, gb); gcurve = uniform_filter1d(gcurve, int(.6 * SR))
mus *= (10 ** (gcurve / 20))[:, None]
print("music bars (dB rel median):", " ".join(f"{v - ref:+.1f}" for v in bl), "| ride:", " ".join(f"{v:+.1f}" for v in gb))
def env(keys):
    t = np.arange(NS) / SR; return np.interp(t, [k[0] for k in keys], [k[1] for k in keys])
bt = lambda b: b * DST_BAR
auto = env([(0, 1.4), (3.0, 1.3), (3.4, 1.1), (bt(4) - .36, 1.1), (bt(4) - .33, 0.), (bt(4) - .005, 0.), (bt(4), 1.2), (bt(5) - .27, 1.05), (bt(5) - .25, 0.),
            (T(310) - .005, 0.), (T(310) + .6, .8), (bt(6), 1.0), (bt(8) - .1, 1.05), (T(480) - .05, 1.05), (T(480) - .03, 0.), (T(499) - .005, 0.), (T(499), 1.25),
            (bt(9), 1.05), (bt(12) - .05, 1.05), (bt(12), .85), (bt(14) - .3, .95), (bt(14) - .28, 0.), (bt(14) - .005, 0.), (bt(14), 1.3),
            (NS / SR - .3, 1.2), (NS / SR, 1.15)])
mus *= auto[:, None]
rb, re_ = S(263), S(281); rv = mus[rb:re_][::-1] * .6                   # rewind: the music runs backwards with the picture
mus[rb:re_] = mus[rb:re_] * .1 + rv * np.hanning(re_ - rb)[:, None]
lpm = sosfiltfilt(butter(2, 2400, "low", fs=SR, output="sos"), mus, axis=0)   # inside the skin slice: a little muffled
mus = mus * (1 - .4 * inside)[:, None] + lpm * (.4 * inside)[:, None]

# ---------------------------------------------------------------- voice: locked take; light chain in the mix only (v5 chain)
vo, s0 = sf.read(RT + "cactus_vo_LOCKED.wav"); assert s0 == SR, s0
vo = vo if vo.ndim == 1 else vo[:, 0]; vo = np.pad(vo, (0, max(0, NS - len(vo))))[:NS]
def comp(x, th_db, ratio, att, rel, det=.01):
    hop = int(.001 * SR); e = np.sqrt(uniform_filter1d(x ** 2, int(det * SR)).clip(0))[::hop]; L_ = 20 * np.log10(e + 1e-9)
    gr = np.maximum(0, L_ - th_db) * (1 - 1 / ratio); g = np.zeros_like(gr); aa, rr = math.exp(-1 / (att * 1000)), math.exp(-1 / (rel * 1000)); s = 0.
    for i, v in enumerate(gr): s = aa * s + (1 - aa) * v if v > s else rr * s + (1 - rr) * v; g[i] = s
    return x * 10 ** (-np.interp(np.arange(len(x)), np.arange(len(g)) * hop, g) / 20), g
v = sosfilt(butter(2, 75, "high", fs=SR, output="sos"), vo)
v = peq(v, 320, -2.5, 1.0); v = peq(v, 3600, 2., .9); v = shelf(v, 9500, 2., "high")
sib = sosfiltfilt(butter(2, [5000, 9500], "band", fs=SR, output="sos"), v)
es = np.sqrt(uniform_filter1d(sib ** 2, int(.004 * SR)).clip(0)); ef = np.sqrt(uniform_filter1d(v ** 2, int(.02 * SR)).clip(0))
gds = np.clip(20 * np.log10((es + 1e-9) / (ef + 1e-9)) + 4., 0, 6); gds = uniform_filter1d(maximum_filter1d(gds, int(.006 * SR)), int(.004 * SR))
v = v - sib * (1 - 10 ** (-gds / 20))
act0 = np.sqrt(uniform_filter1d(v ** 2, int(.03 * SR)).clip(0)); th = 20 * np.log10(np.percentile(act0[act0 > act0.max() * .05], 70) + 1e-9)
vo, GR = comp(v, th, 2.5, .006, .09)
vo = vo / np.abs(vo).max() * .89

# ---------------------------------------------------------------- mix
rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
ve = np.sqrt(uniform_filter1d(vo ** 2, int(.03 * SR)).clip(0)); act = uniform_filter1d(maximum_filter1d((ve > .04 * ve.max()).astype(float), int(.12 * SR)), int(.12 * SR))
vr = rms(vo[act > .9])
vph = rms(phb(vo)[act > .9]); gap = (act < .05) & (auto > .5)
mus *= vph * 10 ** (-11.5 / 20) / rms(phb(mus)[gap].mean(1))
hiM = sosfiltfilt(butter(2, 280, "high", fs=SR, output="sos"), mus, axis=0)
mus = mus - hiM * (1 - 10 ** (-9 * act / 20))[:, None] - (mus - hiM) * (1 - 10 ** (-4 * act / 20))[:, None]
G = vr / .1 * .75
def wrap(b):
    y = b[:NS].copy(); t = b[NS:]; y[:len(t)] += t[:NS]; return y
def carve(x, lo, hi, dbv):
    m = sosfiltfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0); return x - m * (1 - 10 ** (-dbv / 20)) * act[:, None]
fx = carve(wrap(BUS["fx"]) * G, 900, 4500, 5)
_pw = np.zeros(NS); _pw[S(741):S(778)] = 1.; _pw = uniform_filter1d(_pw, int(.05 * SR))        # "one smooth pull": the peel body
def _pcarve(x, dbv):                                                                              # (~1 kHz) and its crackle get out of
    m_ = sosfiltfilt(butter(2, [300, 6000], "band", fs=SR, output="sos"), x, axis=0); return x - m_ * ((1 - 10 ** (-dbv / 20)) * act * _pw)[:, None]
fx = _pcarve(fx, 3)                                                                                # the words, full-size between them
gr = carve(wrap(BUS["gr"]) * G, 1500, 4500, 4)
hitb = carve(wrap(BUS["hit"]) * G, 900, 4500, 4)
amb = carve(wrap(BUS["amb"]) * G, 700, 5000, 7)
hb = wrap(BUS["hb"]) * G * 10 ** (-3 / 20)
tick = carve(wrap(BUS["tick"]) * G * 10 ** (-6 / 20), 1500, 4500, 6)
whb = carve(wrap(BUS["wh"]) * G, 1200, 4000, 4)
hk = carve(wrap(BUS["hk"]) * G * 10 ** (1. / 20), 1500, 4000, 3)
pay = carve(wrap(BUS["pay"]) * G * 10 ** (-.5 / 20), 1500, 4000, 3)
dry = fx + gr + hitb + hb + hk + pay
send_room = dry * ((1 - inside) * .12)[:, None]; send_slice = dry * (inside * .2)[:, None]
verb = fftconvolve(np.concatenate([send_room[-SR:], send_room]), IR_ROOM, axes=0)[SR:SR + NS] + \
       fftconvolve(np.concatenate([send_slice[-SR:], send_slice]), IR_SLICE, axes=0)[SR:SR + NS]
sfx = fx + gr + hitb + hb + tick + whb + amb + verb + hk + pay
sfx = sosfiltfilt(butter(2, 32, "high", fs=SR, output="sos"), sfx, axis=0); sfx = peq(sfx, 250, -3., .9)
SUBW = np.zeros(NS)
for _f in (1, 65, 239, 298, 409, 499, 834): SUBW[max(0, S(_f) - int(.12 * SR)):S(_f) + int(1.2 * SR)] = 1.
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
tmp = f"D:/3d shorts/_temp/cactus_mix_raw_{TAG}.wav"; out = RT + f"audio/cactus_mix_{TAG}.wav"
m = monolow(vo[:, None] + mus + sfx)
m = shelf(m, 70, -1.0, "low"); m = peq(m, 3000, .8, .7)                    # master: a touch less 63 Hz, a touch more presence
g = 1.
for _ in range(6):
    y = limit(m * g, 10 ** (-2.4 / 20)); sf.write(tmp, y, SR, subtype="PCM_24"); I, LRA, TP = meas(tmp); g *= 10 ** ((-14.5 - I) / 20)
    if abs(I + 14.5) < .1: break
assert np.isfinite(y).all(); sf.write(out, y, SR, subtype="PCM_24")
for nm, x in (("vo", vo[:, None] * np.ones(2) * g), ("music", mus * g), ("sfx", sfx * g)): sf.write(RT + f"audio/stem_{nm}_{TAG}.wav", x, SR, subtype="PCM_24")
json.dump({"cues": LOG}, open(RT + f"audio/cues_{TAG}.json", "w"))
print(TAG, "LUFS", I, "LRA", LRA, "TP", TP, "| cues", len(LOG))
if os.environ.get("BUSDBG"):
    a, b = S(int(os.environ["BUSDBG"].split(",")[0])), S(int(os.environ["BUSDBG"].split(",")[1]))
    for nm, x in (("fx", fx), ("gr", gr), ("hit", hitb), ("hb", hb), ("tick", tick), ("wh", whb), ("amb", amb), ("verb", verb), ("hk", hk), ("pay", pay), ("music", mus), ("vo", vo[:, None] * np.ones(2))):
        w = x[a:b] * g; lo_ = filt(w, 150, "low", 4)
        print(f"  {nm:6s} full {20*np.log10(rms(w)):6.1f}  <150Hz {20*np.log10(rms(lo_)):6.1f}")
