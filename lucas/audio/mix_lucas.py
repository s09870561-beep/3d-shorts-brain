# LUCAS: full sound. Real recordings only (CC0 Freesound + Mixkit), music Paul Yudin "Discovery Epic" 162477 (Pixabay).
# Built on vest/audio/mix_vest.py (v3: camera-move whooshes from the measured camera path). The locked voice-over is only added, never processed.
# -> lucas/audio/lucas_mix_<VER>.wav + stems.   VER=v1 python mix_lucas.py
import numpy as np, subprocess, re, os, json
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
R = "D:/3d shorts/"; A = R + "assets/"; S = A + "sniper/sfx/"; K = A + "skybullet/sfx/"; O = R + "lucas/audio/"
VER = os.environ.get("VER", "v1"); MUSG = float(os.environ.get("MUSG", "0")); SFXG = float(os.environ.get("SFXG", "0"))
SR = 48000; N = 1062; L = N * SR // 30; X = L + 10 * SR
db = lambda v: 10 ** (v / 20); at = lambda f: int(round((f - 1) / 30 * SR))
_c = {}
def load(p):
    if p not in _c: _c[p] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    return _c[p].copy()
st = lambda x: np.stack([x, x], -1) if x.ndim == 1 else x
def mono(x): x = st(x); c = np.corrcoef(x[:, 0], x[:, 1])[0, 1] if x.std() > 0 else 1; return st(x.mean(1) if c > .6 else x[:, 0])
mk = lambda i: mono(load(S + f"mk_{i}.wav"))
def F(lib, i, keep=False): x = load(A + f"{lib}/sfx/fs_{i}.mp3"); return x if keep else mono(x)
def sk(i, keep=False): return F("skybullet", i, keep)
def filt(x, fc, k, o=2): return sosfilt(butter(o, fc, k, fs=SR, output="sos"), x, axis=0)
def cut(x, a, d, fi=.004, fo=.08):
    y = st(x)[int(a * SR):int((a + d) * SR)].copy(); n = len(y); t = np.arange(n) / SR; return y * (np.clip(t / fi, 0, 1) * np.clip((n / SR - t) / fo, 0, 1) ** 1.5)[:, None]
def lev(x, target, w=.1): x = st(x); e = uniform_filter1d((x ** 2).mean(1), max(1, min(int(w * SR), len(x)))); return x * db(target) / np.sqrt(e.max() + 1e-12)
def onset(x, th=.25): a = np.abs(st(x)).max(1); return int(np.argmax(a > th * a.max()))
def peak(x): a = uniform_filter1d(np.abs(st(x)).max(1), int(.02 * SR)); return int(a.argmax())
def dec(x, tau): x = st(x); return x * np.exp(-np.arange(len(x)) / SR / tau)[:, None]
def stretch(x, k): n = int(len(x) * k); i = np.linspace(0, len(x) - 1, n); return np.stack([np.interp(i, np.arange(len(x)), st(x)[:, c]) for c in (0, 1)], -1)
def sat(x, g): return np.tanh(x / (np.abs(x).max() + 1e-9) * g) / np.tanh(g)
def mixl(*p):
    n = max(len(x) + o for x, o in p); y = np.zeros((n, 2))
    for x, o in p: y[o:o + len(x)] += x
    return y
BUS = {k: np.zeros((X, 2)) for k in ("hit", "fx", "foley", "wh", "cam", "mus", "amb", "air")}
def put(b, x, f, pan=0., al=0):
    x = st(x) * [min(1, 1 - pan), min(1, 1 + pan)]; i = at(f) - al
    if i < 0: BUS[b][L + i:L] += x[:-i]; x = x[-i:]; i = 0
    n = min(len(x), X - i); BUS[b][i:i + n] += x[:n]
fr = 1 + np.arange(L) / SR * 30
def env(pts): k = sorted(pts); return np.interp(fr, k, [pts[q] for q in k])
def hp(x, f): return sosfiltfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)
def lp(x, f): return sosfiltfilt(butter(2, f, "low", fs=SR, output="sos"), x, axis=0)
# ---------------------------------------------------------------- instruments (sniper / DNA masters)
dr = mk(563); dr = dr[max(0, onset(dr, .4) - 48):int(2.4 * SR)]
def drum(g, low=False): x = filt(dr, 180, "low") if low else dr; return lev(x * np.clip(np.linspace(6, 0, len(x)), 0, 1)[:, None], g)
def big(g): x = mk(1686); x = cut(x[onset(x, .4):], 0, 2.0, .001, 1.2); return mixl((lev(x, g - 2), 0), (drum(g), 0))
def tick(f, g=-31, pan=.1): x = mk(2857); x = filt(cut(x, onset(x, .3) / SR - .002, .06, .001, .03), 900, "high"); put("fx", lev(x, g, .02), f, pan)
def whoosh(i, f, g, k=1., pan=0., mx=None, b="wh"):
    x = stretch(mk(i), k) if k != 1 else mk(i); p = peak(x)
    if mx: a = max(0, p - int(mx * SR)); x = x[a:]; p -= a; x = x * np.clip(np.arange(len(x)) / (.02 * SR), 0, 1)[:, None]
    put(b, lev(x, g), f, pan, p)
def rise(f0, f1, g, p=2., src=1714, k=1.6):
    x = stretch(mk(src), k)[::-1]; n = at(f1) - at(f0); q = peak(x); x = x[max(0, q - n):q]; x = x * np.linspace(0, 1, len(x))[:, None] ** p; put("wh", lev(x, g), f1, al=len(x))
# ---------------------------------------------------------------- v3: camera-move whooshes, own bus, level and shape from the measured camera speed
MOT = np.array(json.load(open(O + "cam_motion.json"))["m"])    # screen widths / s per frame, from scripts/campath.py + cam_motion.py
WH = dict(whip=1468, swish=1471, snap=2607, mid=2605, air=1474, deep=2604)
def mwhoosh(p, kind, dur=.4, g=None, pan=0., drift=0., low=None, rev=False, a=None, b=None):
    "a real whoosh whose peak lands on the camera's fastest frame p, stretched to the move and shaped by its speed curve"
    pk = max(MOT[p - 1], .2)
    if g is None: g = -13 + 7 * float(np.clip((np.log10(pk) - np.log10(.5)) / (np.log10(20) - np.log10(.5)), 0, 1))
    x = mk(WH[kind]); x = x[max(0, onset(x, .05) - 240):]; x = x[::-1].copy() if rev else x
    tp = peak(x) / SR; k = float(np.clip(dur * .55 / max(tp, .05), .6, 1.8)); x = stretch(x, k) if abs(k - 1) > .03 else x; q = peak(x)
    tf = (np.arange(len(x)) - q) / SR * 30 + p; m = np.interp(tf, np.arange(1, N + 1), MOT, left=0, right=0) / pk
    if a is not None: m = np.where((tf < a) | (tf > b), m * .3, m)
    e = uniform_filter1d(np.clip(.35 + .65 * m, 0, 1) ** .8, int(.02 * SR)); x = x * e[:, None]
    if drift:
        pn = np.clip(np.linspace(-drift, drift, len(x)) + pan, -1, 1); x = st(x) * np.stack([np.cos((pn + 1) * np.pi / 4), np.sin((pn + 1) * np.pi / 4)], -1) * 1.414; pan = 0.
    CAMQ.append((p, g)); put("cam", lev(x, g), p, pan, q)
    if low is not None:                            # weight layer under 450 Hz for moves of 0.4 s or more
        y = lp(stretch(mk(2604), 1.35 * max(.8, dur / .5) ** .5), 450); put("cam", lev(y, g + low), p, 0, peak(y))
CAMQ = []
pop = mono(load(A + "derinkuyu/audio/sfx/mixkit-explainer-video-pops-whoosh-light-pop-3005.wav"))
def label(f, g=-25, pan=0.): put("fx", lev(pop, g), f, pan, al=onset(pop, .3))
def hit_at(src, t0, t1, d=.35, g=-18, f=1, pan=0., b="foley", tail=.1):
    "the loudest transient of src between t0 and t1 s, landed on frame f"
    a = np.abs(src[int(t0 * SR):int(t1 * SR)]).max(1); p = int(t0 * SR) + int(a.argmax()); x = src[max(0, p - int(.008 * SR)):p + int(d * SR)]
    x = x * np.clip(np.linspace(d / tail, 0, len(x)), 0, 1)[:, None]; put(b, lev(x, g, .03), f, pan, al=min(p, int(.008 * SR)))
def loopbed(x, a, d, xf=.5):
    "seamless loop of x[a:a+d] covering the whole reel (circular), unit RMS"
    x = st(x)[int(a * SR):int((a + d) * SR)]; e = np.sqrt(uniform_filter1d((x ** 2).mean(1), SR // 2)); x = x / (e[:, None] + 1e-4); n = int(xf * SR); r = np.linspace(0, 1, n)[:, None]; y = x
    while len(y) < L + n: y = np.concatenate([y[:-n], y[-n:] * (1 - r) ** .5 + x[:n] * r ** .5, x[n:]])
    y = y[:L + n]; y[:n] = y[:n] * r ** .5 + y[L:L + n] * (1 - r) ** .5; y = y[:L]; return y / np.sqrt((y ** 2).mean())
bar = F("sniper", 169170); b1 = cut(bar, 14.15, 1.6, .002, .5); b2 = cut(bar, 25.15, 1.4, .002, .5); tailr = F("sniper", 876002)
def rifle(src=b1, tail=-16):                       # real rifle close + real open-air echo + drum weight (sniper recipe)
    o = onset(src, .3); s = sat(src[max(0, o - 96):], 2.6); low = filt(mk(563)[onset(mk(563), .4):], 110, "low"); t = cut(tailr, .12, 6.0, .06, 2.5)
    return mixl((lev(s, -9.5, .05), 0), (lev(low[:int(1.5 * SR)], -15), 60), (lev(t, tail), int(.05 * SR)))
def passby(f, g, pan, k=1.):                       # recorded bullet pass: starts at the crack, pitch falls away
    x = F("sniper", 505238); x = x[int(.585 * SR):]; x = stretch(x, k); w = np.linspace(0, 1, len(x)) ** .4; pn = pan * .2 + (pan - pan * .2) * w
    x = x * np.stack([np.minimum(1, 1 - pn), np.minimum(1, 1 + pn)], -1); put("hit", lev(x, g, .05), f)
L_ = lambda i, keep=False: F("lucas", i, keep)
V_ = lambda i, keep=False: F("vest", i, keep)
# ---------------------------------------------------------------- beds (frame -> amplitude, circular: f1062 meets f1)
fuse = loopbed(L_(45650, True), .3, 7.5, .3)       # a real burning fuse
wind = loopbed(L_(376534, True), 1, 18)            # real wind (Soundfield), the island + the drop zone
gale = loopbed(L_(344887, True), 1, 17)            # real strong wind: the open door and the fall
prop = loopbed(L_(162243, True), 2, 40)            # real military aircraft drone
flap = loopbed(L_(701647, True), 1, 12, .2)        # real fabric flapping: the streamer that never opens
yard = loopbed(V_(366890, True), 5, 60)            # a real back yard (the South Lawn)
flag = loopbed(L_(386796, True), 0, 6.2, .3)       # real flag flap
B_FU = env({1: .9, 31: 1., 60: .55, 146: .5, 246: .45, 286: .45, 287: 0, 322: 0, 334: .35, 384: .3, 392: .15, 400: 0, 1052: 0, 1056: .5, 1062: .9})
B_FM = env({1: 0, 240: 0, 252: 1, 286: 1, 287: 0, 1062: 0})          # the grenade under his chest: muffled
B_WI = env({1: .55, 287: .5, 300: .8, 360: .45, 566: .45, 583: 0, 728: 0, 751: .0, 752: .5, 812: .5, 822: 0, 1056: 0, 1062: .55})
B_GA = env({1: 0, 567: 0, 578: .7, 584: .15, 600: .3, 606: .65, 638: .8, 641: 1., 700: 1., 728: .9, 742: .6, 750: .55, 751: 0, 1062: 0})
B_PR = env({1: 0, 580: 0, 586: .9, 640: .8, 660: .4, 690: 0, 1062: 0})
B_FL = env({1: 0, 646: 0, 652: .7, 672: 1., 735: 1., 748: .6, 751: 0, 1062: 0})
B_YD = env({1: 0, 819: 0, 826: .9, 1046: .9, 1056: 0, 1062: 0})
fu_m = lp(fuse, 700)
for x, e, g, b in ((fuse, B_FU, -27, "fx"), (fu_m, B_FM, -27, "fx"), (hp(wind, 120), B_WI, -30, "amb"), (gale, B_GA, -27, "air"),
                   (prop, B_PR, -26, "air"), (hp(flap, 200), B_FL, -24, "air"), (yard, B_YD, -30, "amb"), (hp(flag, 250), B_YD * .6, -32, "amb")):
    BUS[b][:L] += x * e[:, None] * db(g)
# ---------------------------------------------------------------- cue sources
stk = L_(319214); stk2 = L_(319216); clank = L_(640204); bf = L_(504626); dirt = L_(210867); deb = L_(461697); bag = L_(392008)
ex1 = L_(516914); ex2 = L_(563010); ex3 = L_(232398); ex4 = L_(165911); chute = L_(382675); gasp = L_(389996); gasp2 = L_(249925)
bulb = L_(595044); clap = L_(219241); clap2 = L_(169834); boots = V_(563968)
chime = F("cactus", 398496); ting = F("cactus", 170237)
rng = np.random.default_rng(7)
def distant(f, g=-33, pan=0., src=None):
    "far-off artillery: a real explosion, low-passed and delayed"
    x = src if src is not None else (ex3 if rng.uniform() < .5 else ex4); x = lp(x[max(0, onset(x, .3) - 200):int(4 * SR)], 380); put("amb", lev(dec(x, 1.4), g), f, pan)
def farshot(f, g=-37, pan=0.):
    x = lp(b1, 1400); put("amb", lev(x, g, .05), f, pan, al=onset(x, .3))
# --- the island at war (1-566): far artillery and rifles under everything
for f, g, pan in ((22, -34, -.5), (96, -35, .5), (203, -33, -.3), (338, -34, .6), (372, -36, -.4), (466, -35, .3), (541, -36, -.5)): distant(f, g, pan)
for f in (61, 66, 140, 190, 197, 232, 318, 324, 361, 420, 425, 512, 520, 530): farshot(f, -37 - rng.uniform(0, 4), rng.uniform(-.6, .6))
# --- S01 (1-48): the camera rides grenade A down; A lands f31, B f41
whoosh(1474, 18, -15, 1.0, -.2)
whoosh(1471, 35, -20, 1.3, .35)                                      # v2: grenade B is in the air from frame 1 too, lands f41 (right)
hit_at(stk, 9.8, 10.8, .4, -13, 31, -.05, "hit", .2); hit_at(clank, 0, .7, .35, -16, 31, 0, "hit", .2); put("hit", drum(-15, True), 31)
hit_at(stk, 7.0, 7.8, .35, -17, 41, .2, "hit", .2); hit_at(clank, 0, .7, .3, -21, 41, .2, "foley", .15)
# --- S02 (49-109): whip to Jack, "seventeen" pop f79
label(79, -21); put("hit", drum(-17), 79)
# --- S03 (110-145): the dive, body into the ash on "both" (f128)
hit_at(bf, 0, 1, .6, -11, 128, 0, "hit", .3); hit_at(dirt, .5, 1.5, .8, -17, 129, .1, "foley", .4); put("hit", drum(-16, True), 128)
# --- S04 (146-252): rams one into the ash with the rifle (f159, f176), pulls the other under his chest (f249)
for f, t in ((159, 1.8), (176, 4.8)):
    hit_at(stk2, t, t + 1.5, .35, -15, f, -.1, "hit", .2); hit_at(clank, 0, .7, .25, -24, f, -.1, "foley", .12)
hit_at(dirt, 1.5, 2.5, .5, -20, 226, .1, "foley", .3)
hit_at(deb, 0, .5, .7, -14, 249, 0, "hit", .35)
# --- S05 (253-350): one explodes (f287), music already out; debris rain; his friends run (310-345)
rise(266, 287, -22, 2.4, 1714, 1.2)
put("hit", mixl((lev(cut(ex1, max(0, onset(ex1, .3) / SR - .004), 4.5, .001, 2.5), -6), 0), (lev(cut(ex2, max(0, onset(ex2, .2) / SR - .01), 4.5, .002, 2.8), -10), 0)), 287)
put("hit", big(-11), 287); put("foley", lev(cut(deb, .3, 4.0, .02, 2.0), -19), 296, .2)
for k, f in enumerate(range(314, 346, 5)):
    t = 2 + 1.1 * k; hit_at(boots, t, t + 1.0, .3, -24 - 1.2 * k, f, .15 + .08 * k, "foley", .2)
# --- S06 (351-456): the other grenade fizzles out (392-400), he breathes (f434)
hit_at(dirt, 0, 1, .4, -27, 398, -.1, "foley", .3)
put("foley", lev(cut(gasp, 1.1, 1.5, .05, .8), -22), 432, -.05, al=int(.35 * SR))
# --- S07 (457-566): X-ray scan (470-483), 200 fragments count up (478-499)
rise(462, 476, -22, 2.0, 1490, 1.2); put("fx", lev(cut(chime, 0, 2.0, .001, 1.4), -25), 476, al=onset(chime, .3))
for k, f in enumerate(range(478, 500)): tick(f, -30 + 4 * (k / 21), rng.uniform(-.3, .3))
label(499, -20); put("hit", drum(-16, True), 499); put("fx", lev(cut(ting, 0, 1.2, .001, .9), -24), 500, al=onset(ting, .3))
# --- S08a/S08 (567-678): whip up into the cloud, "1961" (f574), the C-130, the door, the jump (f640)
rise(567, 578, -19, 2.0, 1474, 1.0); label(574, -20); put("hit", drum(-17), 574)
put("hit", drum(-17, True), 640)
# --- S09 (679-728): both chutes fail: the reserve spills out (699-715) and never fills
hit_at(chute, 3.6, 5.6, 1.3, -14, 702, .2, "air", .8)
# --- S10 (729-822): impact (f751), the wind stops dead; he sits up (788)
put("hit", mixl((lev(cut(bf, max(0, onset(bf, .3) / SR - .004), 1.5, .001, .8), -9), 0), (lev(cut(bag, 21.0, 1.8, .002, 1.0), -14), 0)), 751, al=int(.004 * SR))
put("hit", big(-14), 751); hit_at(dirt, .5, 1.5, .9, -17, 752, .1, "foley", .5)
put("foley", lev(cut(gasp2, 13.2, 1.6, .05, .8), -21), 785, .05, al=int(.3 * SR))
# --- S11 (823-987): the South Lawn, 1945: "JACK LUCAS" (f849), flash bulbs, the medal fastened (880-902), applause
label(849, -21); put("hit", drum(-17), 849)
for f, a in ((861, 1.6), (908, 4.6), (946, 7.6)): hit_at(bulb, a, a + 1.6, .9, -23, f, rng.uniform(-.3, .3), "fx", .6)
put("foley", lev(cut(ting, 0, .6, .001, .5), -30), 900, .05, al=onset(ting, .3))
put("amb", lev(cut(clap, 0, 8.5, .6, 3.0), -31), 905, -.2); put("amb", lev(cut(clap2, 0, 6.0, .5, 2.0), -33), 925, .25)
# --- S12 (988-1062): "Sir, I'll swap you" -> a laugh of applause, whip up, back to the trench
put("amb", lev(cut(clap, 2.0, 2.8, .15, 1.0), -27), 1050, .1)

# camera moves: Iwo frames from the measured path (audio/cam_motion.json); the sky section is placed by hand
# (the camera rides a plane at 60 m/s there, so the screen-speed measure saturates)
# v3 (2026-12-19, user: "a whoosh at every camera moment, as the most experienced sound designer"): the camera path was
# re-measured after the shake fix (scripts/campath.py) and cross-checked with optical flow of the FINAL video (flow_final.json);
# every move (33) gets a whoosh whose peak sits on the fastest frame, length = the move, travel = the picture's direction
# (drift sign = flow pan sign), loudness from the speed; sub layer on whips/dives; shot changes get a suck-in + hit (CUTS).
CAMW = [((15, "air", .55, -12), dict(drift=-.35)),                   # riding grenade A down (image drifts left)
        ((50, "whip", .25, -10), dict(drift=-.3, low=-6)),            # whip to Jack
        ((95, "mid", 1.2, -16), dict(drift=.15, a=66, b=104)),        # NEW slow push on the face, "seventeen-year-old"
        ((114, "snap", .35, -9), dict(low=-4, drift=.3)),             # whip-dolly down the trench into the dive
        ((157, "swish", .35, -12), dict(drift=.35)),                  # NEW push into "rams one" (lands on the ram hit)
        ((207, "whip", .5, -12), dict(drift=-.5, low=-7)),            # NEW fast pan, "rifle"
        ((240, "swish", .35, -16), dict(drift=.35)),                  # NEW small pan to the other grenade
        ((265, "air", .7, -14), dict(drift=-.15)),                    # NEW pull-back after "his chest"
        ((317, "air", 1.6, -14), dict(a=286, b=340)),                 # crane up over the blast: friends run
        ((370, "whip", .5, -11), dict(drift=.35, low=-5)),            # swoop down onto the hand
        ((420, "swish", .7, -14), dict(drift=-.35)),                  # slide to his face
        ((471, "air", 1.2, -13), dict(drift=.2)),                     # rise to the X-ray top view
        ((569, "snap", .4, -8), dict(low=-3, drift=.3)),              # whip up into the cloud (flow peak 566-571)
        ((591, "air", .5, -14), dict(drift=-.2)),                     # out of the cloud onto the C-130
        ((603, "mid", .4, -12), dict()),                              # NEW push to the door
        ((622, "deep", 1.1, -13), dict(drift=-.3, low=-6)),           # vertigo push + pan over the door
        ((643, "whip", .35, -10), dict(drift=.3)),                    # the jump
        ((662, "snap", .45, -9), dict(low=-3, drift=-.45)),           # camera dives out after him (pans left)
        ((684, "air", .6, -11), dict(drift=.35)),                     # swing right: the streamer
        ((713, "swish", .5, -12), dict(drift=.45)),                   # NEW second swing right: the reserve fails
        ((745, "deep", .5, -15), dict(low=-3)),                       # NEW the ground rushes in (impact f751)
        ((781, "air", .6, -15), dict(drift=.25)),                     # crane down into the grass
        ((796, "mid", .7, -15), dict(drift=.15)),                     # NEW slow push as he sits up
        ((813, "whip", .3, -9), dict(drift=.3)),                      # whip up, cloud
        ((845, "snap", .3, -9), dict(low=-4, drift=-.1)),             # into the medal macro (was 12 f early at 833)
        ((904, "air", 1.2, -12), dict(drift=-.25)),                   # pull back over the President's shoulder (was 888)
        ((1014, "swish", .8, -16), dict(drift=.2)),                   # S12 move (was 1032)
        ((1056, "snap", .3, -8), dict(low=-3, drift=.2))]             # whip back to the trench = frame 1
CUTS = [(253, -15), (823, -16)]                                       # shot changes with no whip: suck-in + small hit
for f, g in CUTS:
    x = stretch(mk(1471), 1.1)[::-1]; q = len(x) - int(.01 * SR); put("cam", lev(x, g), f, 0, q)
    put("hit", drum(g - 1, True), f)
rise(1049, 1062, -17, 2.2, 1474, 1.0)
# ---------------------------------------------------------------- v3-style camera-move whooshes (peak frame = fastest frame of each move, cam_motion.json)
for args, kw in CAMW:
    mwhoosh(*args, **kw)
# ---------------------------------------------------------------- pause-trim edit (EDIT=edit_lucas): every bus so far is cut old -> new
# timeline with 12 ms crossfades; music, gains, carves and the voice below are placed on the NEW timeline via at() = old frame -> new sample.
NO = N; L0 = L; EDIT = os.environ.get("EDIT")
if EDIT:
    import sys, importlib; sys.path.insert(0, R + "lucas/scripts"); ED = importlib.import_module(EDIT)
    XF = int(.012 * SR); _r = np.linspace(0, 1, XF)[:, None]; SEG = [(at(a), at(b + 1)) for a, b in ED.KEEP]; SEG[-1] = (SEG[-1][0], None)
    def ecut(b):
        out = []
        for k, (i, j) in enumerate(SEG):
            y = b[i:j].copy()
            if k > 0: y[:XF] *= np.sin(_r * np.pi / 2)
            if k < len(SEG) - 1: y[-XF:] *= np.cos(_r * np.pi / 2)
            out.append(y)
        return np.concatenate(out)
    for k in BUS: BUS[k] = ecut(BUS[k])
    at0 = at; at = lambda f: at0(ED.snap(f) if f <= NO else f - (NO - ED.N))
    N = ED.N; L = N * SR // 30; X = len(BUS["hit"]); fr = 1 + np.arange(L) / SR * 30
    def env(pts): k = sorted(pts); return np.interp(fr, [ED.snap(q) for q in k], [pts[q] for q in k])
# ---------------------------------------------------------------- music: Paul Yudin "Discovery Epic" (~143.5 BPM); every re-entry follows a silence or a whip
# v5 (2026-12-19, user: yes to the music fix): the old bed sat 7 dB under the DNA fix (median -29.1 vs -22.3 dB). Now the sniper
# reel's driving pulse (leberch "Suspense Mystery" 375354), beat-tracked, full from frame 1 at -18 dB. Story drops kept: the blast
# (281-369, re-enters quietly on "The other never goes off"), the fall impact (742-783) and the comic beat before "Sir," (1006-1049).
import librosa
MU = load(A + "derinkuyu/audio/leberch-suspense-mystery-375354.mp3")
_y = MU.mean(1)[::2].astype(np.float32); _t, _bf = librosa.beat.beat_track(y=_y, sr=SR // 2, start_bpm=120); BT = librosa.frames_to_time(_bf, sr=SR // 2)
def norm(m): lv = np.sqrt(uniform_filter1d((m ** 2).mean(1), 3 * SR))[:, None] + 1e-4; m = m / lv ** .5; return m / np.sqrt((m[SR * 20:SR * 90] ** 2).mean())
MU = norm(MU); fm = int(.012 * SR); bn = lambda t: float(BT[np.argmin(np.abs(BT - t))])
def mseg(pos, a, b, fi=fm, fo=fm, g=1.):
    i, j = at(a), (at(b) if b <= NO else L); k = int(pos * SR); y = MU[k:k + j - i].copy(); n1, n2 = max(fi, 1), max(fo, 1)
    y[:n1] *= np.sin(np.linspace(0, 1, n1) * np.pi / 2)[:, None]; y[-n2:] *= np.cos(np.linspace(0, 1, n2) * np.pi / 2)[:, None]; BUS["mus"][i:i + len(y)] += y * g
TA = bn(6.0) - (at(31) - at(1)) / SR                                # a beat lands on the grenades hitting the ground (f31)
TA = TA if TA > 0 else bn(8.0) - (at(31) - at(1)) / SR
mseg(TA, 1, 281, 1, int(.03 * SR))                                   # hook drive -> hard cut 0.2 s before the blast
P2 = bn(TA + 28.) - (at(499) - at(370)) / SR                        # a beat lands on the 200 tally (f499)
mseg(P2, 370, 578, int(.45 * SR), int(.08 * SR))                     # back in, quiet, on "The other never goes off"; lifts on "He lives"
P3 = bn(TA + 48.) - (at(640) - at(576)) / SR                        # a beat lands on the jump (f640)
mseg(P3, 576, 742, int(.06 * SR), int(.03 * SR))                     # whip into 1961: the door, the fall; cut 0.3 s before the impact
P4 = bn(TA + 68.) - (at(849) - at(784)) / SR                       # a beat lands on JACK LUCAS (f849)
mseg(P4, 784, 1006, int(.25 * SR), int(.12 * SR))                    # "and lives again" -> the South Lawn; out before "Sir,"
mseg(TA - (L - at(1050)) / SR, 1050, NO + 1, int(.25 * SR), 1)       # pre-roll of the bars that open f1: seamless loop
MV = {1: 1.05, 30: 1.1, 49: 1.0, 140: 1.0, 146: 1.05, 250: 1.1, 280: 1.15, 281: 0, 369: 0, 370: .45, 440: .55, 456: .7, 470: .85, 499: 1.0, 566: 1.0, 576: 1.05, 640: 1.15, 700: 1.15, 741: 1.2,
      742: 0, 783: 0, 784: .8, 822: .85, 849: 1.0, 980: .85, 1005: .8, 1006: 0, 1049: 0, 1050: .6, NO: 1.05}
BUS["mus"][:L] *= env(MV)[:, None] * db(-18 + MUSG)

# ---------------------------------------------------------------- hierarchy, wrap, duck, sum
TRIM = dict(hit=-4.5 + SFXG, fx=1. + SFXG, foley=-2. + SFXG, wh=-5. + SFXG, cam=float(os.environ.get("CAMG", "-4")) + SFXG, amb=0., air=0., mus=0.)
HERO = {31: 4.5, 41: 2, 79: 2, 128: 3, 159: 2, 176: 2, 249: 2.5, 287: 6, 499: 2, 574: 2, 640: 2.5, 702: 2, 751: 4, 849: 2}
gain = np.zeros(X)
for f_, g_ in HERO.items(): i_ = at(f_) - int(.02 * SR); j_ = at(f_) + int(.4 * SR); gain[i_:j_] = np.maximum(gain[i_:j_], g_)
gain = uniform_filter1d(gain, int(.03 * SR)); hook = np.interp(1 + np.arange(X) / SR * 30, [1, at(95) / SR * 30 + 1, at(105) / SR * 30 + 1, 1e5], [1.5, 1.5, 0, 0])
for k_, v_ in TRIM.items(): BUS[k_] *= db(v_ + np.zeros(X) + (hook if k_ != "mus" else 0) + (gain if k_ == "hit" else gain * .4 if k_ in ("fx", "wh") else 0))[:, None]
def wcarve(bus, f0, f1, dbv):                        # hits that land ON a word ("his chest", "hits"): keep the weight, open the voice band
    i0, i1 = at(f0), at(f1); seg = BUS[bus][i0:i1]; bnd = sosfiltfilt(butter(2, [600, 5000], "band", fs=SR, output="sos"), seg, axis=0)
    BUS[bus][i0:i1] = seg - bnd * (1 - db(-dbv)) * np.sin(np.linspace(0, np.pi, i1 - i0))[:, None]
for bus_, f0_, f1_, d_ in (("hit", 243, 258, 6), ("hit", 745, 762, 8), ("air", 745, 762, 6), ("foley", 745, 762, 6)): wcarve(bus_, f0_, f1_, d_)
for k in BUS: b = BUS[k]; e = b[L:2 * L]; b[:len(e)] += e; BUS[k] = b[:L]
v = subprocess.run(["ffmpeg", "-v", "error", "-i", R + "lucas/lucas_vo_LOCKED.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
vo = np.frombuffer(v, np.float32).reshape(-1, 2).astype(float); vo = np.pad(vo, ((0, max(0, L0 + 10 * SR - len(vo))), (0, 0)))
if EDIT: vo = ecut(vo)
vo = np.pad(vo, ((0, max(0, L - len(vo))), (0, 0)))[:L]
ve = np.sqrt(uniform_filter1d((vo ** 2).mean(1), int(.03 * SR))); ve = maximum_filter1d(ve, int(.16 * SR)); ve = uniform_filter1d(ve, int(.07 * SR)); act = np.clip(ve / db(-24), 0, 1)
SOSL = butter(2, 280, "low", fs=SR, output="sos")
def duck(x, lo, hi, a=act): l = sosfiltfilt(SOSL, x, axis=0); return l * db(-lo * a)[:, None] + (x - l) * db(-hi * a)[:, None]
for k_, c_ in (("hit", db(-5.5)), ("cam", db(-7)), ("wh", db(-10)), ("foley", db(-12)), ("fx", db(-14))): BUS[k_] = np.tanh(BUS[k_] / c_) * c_
h = np.abs(BUS["hit"]).max(1); hs = uniform_filter1d(h, int(.004 * SR)); tr = hs > 2.2 * np.roll(uniform_filter1d(h, int(.12 * SR)), int(.07 * SR)) + db(-26)
gate = maximum_filter1d(tr.astype(float), int(.06 * SR)); gate = uniform_filter1d(gate, int(.012 * SR)); acth = act * (1 - .75 * gate)
CAMV = float(os.environ.get("CAMV", "16")); CAMB = float(os.environ.get("CAMB", "4"))
def carve(x, a=act):                               # voice band (600-5k) dips under speech, the body of the whoosh stays heard
    bnd = sosfiltfilt(butter(2, [600, 5000], "band", fs=SR, output="sos"), x, axis=0); return (x - bnd + bnd * db(-CAMV * a)[:, None]) * db(-CAMB * a)[:, None]
actc = uniform_filter1d(maximum_filter1d(np.clip(ve / db(-34), 0, 1), int(.06 * SR)), int(.03 * SR))   # cam carve: reacts to short, quiet words too
B = dict(hit=duck(BUS["hit"], 1.5, 10, acth), cam=carve(BUS["cam"], actc), fx=duck(BUS["fx"], 2, 9), foley=duck(BUS["foley"], 1.5, 8), wh=duck(BUS["wh"], 1, 4), mus=duck(BUS["mus"], 3, 11), amb=duck(BUS["amb"], 2, 8), air=duck(BUS["air"], 2, 7))
bed = sum(B.values()); mono_low = lambda x: np.stack([(x[:, 0] + x[:, 1]) / 2 + hp((x[:, 0] - x[:, 1]) / 2, 150), (x[:, 0] + x[:, 1]) / 2 - hp((x[:, 0] - x[:, 1]) / 2, 150)], -1)
bed = mono_low(bed); mix = vo + bed
def save(x, p): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", p], input=x.astype(np.float32).tobytes(), check=True)
def meas(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], stderr=subprocess.PIPE, text=True, encoding="utf8", errors="ignore").stderr[-900:]
    return [float(re.search(k + r":\s+(-?[\d.]+)", e).group(1)) for k in (" I", "LRA", "Peak")]
def lim(x, c):
    pk_ = np.abs(x).max(1); w = int(.005 * SR); g = np.minimum(1, c / np.maximum(maximum_filter1d(pk_, 2 * w + 1, mode="wrap"), 1e-9)); a = np.exp(-1 / (.06 * SR)); y = np.empty_like(g); s = 1.
    for i in range(len(g)): s = g[i] if g[i] < s else 1 - (1 - s) * a if 1 - (1 - s) * a < g[i] else g[i]; y[i] = s
    return x * uniform_filter1d(y, w, mode="wrap")[:, None], y
g = 1.; OUT = O + f"lucas_mix_{VER}.wav"
for q in range(8):
    y, gr = lim(mix * g, db(-3.0)); save(y, OUT); I, lra, tp = meas(OUT); print("I", I, "LRA", lra, "TP", tp, "maxGR", round(-20 * np.log10(gr.min()), 1))
    if abs(I + 14.5) < .12: break
    g *= db(-14.5 - I)
os.makedirs(O + "stems", exist_ok=True)
for k, b in B.items(): save(b * g, O + f"stems/{VER}_{k}.wav")
# ---------------------------------------------------------------- report
bp = lambda x: sosfilt(butter(2, [600, 5000], "band", fs=SR, output="sos"), x, axis=0); ph = lambda x: sosfilt(butter(4, [300, 7000], "band", fs=SR, output="sos"), x, axis=0)
rms = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)
W = json.load(open(R + "lucas/lucas_timestamps.json", encoding="utf-8"))["words"]
if EDIT: W = [dict(w, start=ED.t_new(w["start"]), end=ED.t_new(w["end"]), frame_start=ED.snap(w["frame_start"])) for w in W]; W = [w for w in W if w["start"] is not None and w["end"] is not None]
V, Bd = bp(vo), bp(bed)
mg_ = [(rms(V[int(w["start"] * SR):int(w["end"] * SR)]) - rms(Bd[int(w["start"] * SR):int(w["end"] * SR)]), w["word"], w["frame_start"]) for w in W]
print("speech margin 600-5k: median %.1f dB" % np.median([x[0] for x in mg_]), "| worst", [(w, f, round(x, 1)) for x, w, f in sorted(mg_)[:10]])
P = ph(y.mean(1)); Pv = ph(vo.mean(1) * g); vpk = max(rms(Pv[at(w["frame_start"]):at(w["frame_start"]) + 9600]) for w in W)
print("voice phone-band peak (200 ms)", round(vpk, 1))
for f in sorted(HERO): a = at(f); print(f"{f:5d} full {rms(y[a:a + 9600]):6.1f} phoneMono {rms(P[a:a + 9600]):6.1f}")
Cm = B["cam"] * g
for f_, g_ in CAMQ: a = at(f_) - 3600; print(f"cam f{f_:5d} set {g_:6.1f}  whoosh-vs-mix {rms(Cm[max(0, a):a + 7200]) - rms(y[max(0, a):a + 7200]):6.1f} dB")
print("seam step", np.abs(y[0] - y[-1]).max().round(4), "typ", np.abs(np.diff(y[:4800], axis=0)).max().round(4))
mm = (y[:, 0] + y[:, 1]) / 2; print("mono fold-down vs stereo (dB):", round(rms(mm) - rms(y), 2))
