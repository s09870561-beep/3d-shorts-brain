# SKY BULLET: full sound. Real recordings only (CC0 Freesound + Mixkit), music Paul Yudin "Discovery Epic" 162477 (Pixabay).
# Built on dna/audio/mix_dna.py + sniper/scripts/mix_final.py. The locked voice-over is only added, never processed.
# -> skybullet/audio/sky_mix_<VER>.wav + stems.   VER=v1 python mix_sky.py
import numpy as np, subprocess, re, os, json
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
R = "D:/3d shorts/"; A = R + "assets/"; S = A + "sniper/sfx/"; K = A + "skybullet/sfx/"; O = R + "skybullet/audio/"
VER = os.environ.get("VER", "v1"); MUSG = float(os.environ.get("MUSG", "0")); SFXG = float(os.environ.get("SFXG", "0"))
SR = 48000; N = 1201; L = N * SR // 30; X = L + 10 * SR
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
# ---------------------------------------------------------------- beds (frame -> amplitude, circular: f1201 meets f1)
crowd = loopbed(sk(133819, True), 2, 40)           # a real wedding reception
park = loopbed(F("dna", 128942, True), 5, 60)      # outdoor day: soft wind, birds, far road hum
sky = loopbed(F("freefall", 169913, True), 1, 20)  # real air rush (skydive)
hiw = loopbed(F("cactus", 697217, True), 2, 50)    # thin open wind for the dead hang
fw = loopbed(sk(724997, True), 30, 60)             # real New-Year fireworks ambience
sea = loopbed(sk(843074, True), 10, 60)            # calm sea, seagulls, light surf
proj = loopbed(sk(412145, True), 8, 40)            # 1919: a real film projector
B_CROWD = env({1: .8, 19: .8, 21: .22, 60: .15, 67: 0, 109: 0, 111: .3, 150: .3, 152: 0, 482: 0, 484: .5, 526: .5, 528: .45, 600: .3, 611: 0, 1192: 0, 1194: .8, 1201: .8})
B_PARK = env({1: .7, 67: .5, 69: 0, 109: 0, 111: .6, 150: .6, 152: 0, 482: 0, 484: .8, 610: .6, 612: 0, 680: 0, 700: .8, 745: .8, 747: 0, 1192: 0, 1194: .7, 1201: .7})
B_SKY = env({1: 0, 19: 0, 21: 1., 67: 1., 69: 1.15, 109: 1.1, 111: 0, 150: 0, 152: .8, 205: .5, 221: .12, 256: .12, 258: .25, 345: .25, 352: .8, 371: .7, 373: .55, 440: 1.1, 480: 1.25, 483: 0,
             566: 0, 572: .9, 610: .8, 612: .45, 690: .45, 730: .2, 745: 0, 1201: 0})
B_HIW = env({1: 0, 200: 0, 221: .9, 256: .9, 258: .5, 371: .3, 373: 0, 1201: 0})
B_FW = env({1: 0, 745: 0, 747: 1., 840: 1., 852: .35, 869: .25, 871: 0, 1201: 0})
B_SEA = env({1: 0, 869: 0, 872: .7, 973: .7, 1042: .55, 1044: .9, 1122: .9, 1124: .7, 1190: .7, 1193: 0, 1201: 0})
B_PROJ = env({1: 0, 869: 0, 871: .9, 905: .75, 972: .25, 1000: 0, 1201: 0})
for x, e, g, b in ((crowd, B_CROWD, -27, "amb"), (park, B_PARK, -31, "amb"), (hp(sky, 120), B_SKY, -23, "air"), (lp(hiw, 2500), B_HIW, -30, "air"),
                   (fw, B_FW, -26, "amb"), (sea, B_SEA, -27, "amb"), (hp(proj, 300), B_PROJ, -26, "amb")):
    BUS[b][:L] += x * e[:, None] * db(g)
# ---------------------------------------------------------------- cue sources
bal = sk(415125); bal2 = sk(321670); thud = sk(732684); dull = sk(616295); plate = sk(784157); bigm = sk(329515); ric = sk(30932)
plop1 = sk(178735); plop2 = sk(178736); fwp = sk(453131); mg = sk(482122); fly = sk(886465)
ting = F("cactus", 170237); chime = F("cactus", 398496); paper = F("cactus", 400927); creak = F("splinter", 536187)
lasso = F("dna", 719638); deep = F("splinter", 877977); deep2 = F("splinter", 523978); gasp = F("ripcurrent", 488472); rev = F("freefall", 446010)
rng = np.random.default_rng(7)
# --- S01a (1-19): the shot on the wedding rooftop, confetti, the crowd reacts
put("hit", rifle(), 1); put("hit", big(-16), 1); label(1, -26)
put("foley", lev(cut(paper, 0, 1.2, .01, .5), -27), 4, .3)
hit_at(gasp, 0, 6, 1.4, -27, 9, -.2, "foley", .7)
# --- S01b (20-67): macro chase up through the balloons; pop f37
whoosh(2604, 20, -13, 1.0, 0, .25); passby(21, -18, -.4)
hit_at(bal, 0, .4, .4, -12, 37, .1, "hit", .2); hit_at(bal2, 0, .5, .35, -20, 37.6, -.2, "fx", .15); put("hit", drum(-19), 37)
whoosh(1469, 39, -20, .9, .2, .08)
# --- S02 (68-109): clock slam "49 s", side-track climb, clouds rush past
put("hit", big(-15), 68); label(68, -21)
for f, p in ((80, -.5), (94, .5)): whoosh(2605, f, -20, 1.3, p, .35)
for q in range(70, 109, 6): tick(q, -33)
# --- S03 (110-150): whip down to his face, the glint turns toward him (f136)
whoosh(2607, 111, -13, 1.0, 0, .25); put("hit", drum(-19, True), 112)
rise(121, 133, -22, 2.0, 1490, 1.2); put("fx", lev(cut(ting, 0, .7, .001, .5), -16), 133, al=onset(ting, .3)); put("hit", drum(-15, True), 133)
# --- S04 (151-256): crane-up wide, the ladder, "828 m" tower, "2.7 km" at the top, dead hang 204-238, music out on "stops" (f221)
whoosh(2604, 152, -13, 1.25, 0, .4); put("wh", lev(cut(deep, 0, 2.0, .01, 1.), -19), 152, al=peak(cut(deep, 0, 2.0)))
label(161, -24, -.3); label(198, -22, .3); put("hit", big(-15), 198); rise(185, 198, -21, 2.0, 1490, 1.2)
put("hit", lev(dec(cut(mk(1686), 0, 1.4, .001, .8), .5), -18), 221); label(221, -23)
for q in range(224, 257, 10): tick(q, -29, 0)
# --- S05 (257-371): macro orbit, the spin (lasso whirr), gyro ring f265, drops base first f347
wh = lp(cut(lasso, .2, 1.6, .2, .6), 2400); put("foley", lev(wh, -22), 262, .2); put("foley", lev(wh, -23), 300, -.2); put("foley", lev(wh, -24), 328, .15)
put("fx", lev(cut(chime, 0, 2.4, .001, 1.6), -25), 265, al=onset(chime, .3)); label(266, -26)
whoosh(1474, 344, -17, 1.3, 0, .3); put("wh", lev(cut(deep2, 0, 1.5, .005, .8), -18), 347, al=peak(cut(deep2, 0, 1.5))); put("hit", drum(-18, True), 347); label(347, -25)
# --- S06 (372-482): falling side-track, drag vs gravity arrows (f385), 330 km/h freeze (f418)
whoosh(2605, 373, -17, 1.2, 0, .3); label(385, -24, .3); label(392, -25, -.3)
rise(400, 418, -19, 2.2, 1714, 1.3); put("hit", big(-12), 418); label(418, -19)
# --- S07 (483-526): music cut f488, held breath, thud base first into the plank f505, clock stops
put("hit", mixl((lev(cut(thud, .2, .9, .003, .5), -10), 0), (lev(cut(dull, .05, 1.0, .002, .6), -13), 0)), 505, al=int(.022 * SR)); put("hit", drum(-17, True), 505)
put("foley", lev(cut(paper, 2.0, .5, .005, .3), -32), 506, .1); label(507, -24)
# --- S08a (527-610): rewind-whip back to the rifle, barrel tilts (537-558), fires f566, ride over the apex
x = stretch(mk(2604), 1.5)[::-1]; put("wh", lev(x, -13), 537, al=len(x) - int(.02 * SR))
put("foley", lev(cut(creak, 0, 1.0, .02, .4), -27), 540, -.1); whoosh(1474, 548, -21, 1.2, .1)
put("hit", rifle(b2, -17), 566); put("hit", big(-17), 566)
whoosh(2604, 572, -15, 1.1, .3, .3); passby(574, -21, .5, 1.2)
# --- S08b (611-745): ghost arc draws point first, "3 km" bracket f643, long push down to the street, glint f731
rise(611, 640, -19, 1.8, 1714, 1.6); label(643, -18); put("hit", big(-13), 643)
whoosh(2605, 681, -17, 1.6, 0, .6); put("wh", lev(cut(deep, 0, 2.2, .01, 1.2), -22), 700, al=peak(cut(deep, 0, 2.2))); whoosh(2607, 722, -18, 1.0, -.2, .3)
put("fx", lev(cut(ting, 0, 2.0, .001, 1.4), -19), 731, al=onset(ting, .3)); rise(735, 746, -19, 2.2, 1490, 1.0)
# --- S09 (746-869): night San Juan, fireworks, pin drops (f767), "19" (f801), "One died" (f849)
FW = (747, 758, 772, 784, 797, 806, 818, 829, 838, 846)
for i, f in enumerate(FW):
    t = rng.uniform(1, 140); hit_at(fwp, t, t + 3, .9, -22 - 2 * (i % 3), f + 4, rng.uniform(-.6, .6), "fx", .5)
whoosh(1468, 767, -18, 1.0, 0, .25); put("hit", drum(-15, True), 767); label(768, -22)
rise(786, 801, -20, 2.0, 1490, 1.2); put("hit", big(-13), 801); label(801, -19)
put("hit", lev(dec(cut(mk(1686), 0, 1.6, .001, 1.), .7), -19), 849)
# --- S10 (870-972): 1919, sepia wipe, the projector rolls, "1919" (f873), "MIAMI" (f949)
whoosh(2607, 869, -16, 1.2, 0, .3); put("hit", drum(-16, True), 870); label(873, -21); put("hit", drum(-18), 873)
label(949, -22); put("hit", drum(-15, True), 949)
# --- S11 (973-1122): the gun hammers straight up (979-999), splashes ring the tower, two plops in the pail (1052, 1079)
pk = [.026, .117, .204, .289, .381, .47, .557, .644, .731, .824, .909, .995]
for j, f in enumerate(range(979, 1000, 2)):
    a = pk[j] - .004; d = .09 if f < 999 else 1.3
    put("hit", lev(cut(mg, a, d, .001, .03 if f < 999 else .9), -10 if j else -8), f, rng.uniform(-.1, .1))
put("hit", big(-14), 979); label(979, -21)
for f in (997.7, 998.2, 998.8, 1003.4, 1008.7, 1015.8, 1020.8, 1024.3, 1024.5, 1033.9, 1037.1):
    src = plop1 if rng.random() < .5 else plop2; t = .45 if src is plop1 else 2.3
    hit_at(hp(src, 700), t, t + .4, .5, -25 - rng.uniform(0, 5), f, rng.uniform(-.6, .6), "fx", .3)
label(1046, -22)
for f in (1052, 1079): hit_at(plop1, .4, .9, 1.1, -14, f, 0, "hit", .6); put("fx", lev(cut(ting, 0, .6, .001, .4), -32), f + 1)
# --- S12 (1123-1201): pull back to the soldiers under the steel plate, clang + spark f1168, ricochet up, back to the rooftop (1193)
whoosh(2605, 1124, -16, 1.3, 0, .4)
whoosh(1471, 1167, -20, .8, .2, .15)
put("hit", mixl((lev(cut(plate, 0, .77, .001, .5), -8), 0), (lev(cut(bigm, 0, .7, .001, .45), -14), 0)), 1168); put("hit", big(-12), 1168)
hit_at(ric, .5, 1.5, 1.0, -18, 1171, .4, "fx", .8)
whoosh(2604, 1190, -14, 1.1, 0, .3)
# ---------------------------------------------------------------- v2 camera-move whooshes (2026-12-19, user: "a whoosh on every camera moment").
# Moves measured with optical flow of SKYBULLET_FINAL_v2 (audio/flow_v2.json, caption bands masked): peak = fastest frame, envelope =
# the measured speed curve, travel follows the picture (drift sign = pan direction). The cue whooshes above stay; these fill every
# move they did not cover. Own "cam" bus with a voice-band carve, so the words stay on top.
WH = dict(whip=1468, swish=1471, snap=2607, mid=2605, air=1474, deep=2604)
_fl = json.load(open(O + "flow_v2.json")); MOT = uniform_filter1d(np.array([q["mag"] for q in _fl]), 3)
def mwhoosh(p, kind, dur=.4, g=-15, pan=0., drift=0., low=None, rev=False, a=None, b=None):
    pk = max(MOT[p - 1], .2)
    x = mk(WH[kind]); x = x[max(0, onset(x, .05) - 240):]; x = x[::-1].copy() if rev else x
    tp = peak(x) / SR; k = float(np.clip(dur * .55 / max(tp, .05), .6, 1.8)); x = stretch(x, k) if abs(k - 1) > .03 else x; q = peak(x)
    tf = (np.arange(len(x)) - q) / SR * 30 + p; m = np.interp(tf, np.arange(1, N + 1), MOT, left=0, right=0) / pk
    if a is not None: m = np.where((tf < a) | (tf > b), m * .3, m)
    e = uniform_filter1d(np.clip(.35 + .65 * m, 0, 1) ** .8, int(.02 * SR)); x = x * e[:, None]
    if drift:
        pn = np.clip(np.linspace(-drift, drift, len(x)) + pan, -1, 1); x = st(x) * np.stack([np.cos((pn + 1) * np.pi / 4), np.sin((pn + 1) * np.pi / 4)], -1) * 1.414; pan = 0.
    CAMQ.append((p, g)); put("cam", lev(x, g), p, pan, q)
    if low is not None: y = lp(stretch(mk(2604), 1.35 * max(.8, dur / .5) ** .5), 450); put("cam", lev(y, g + low), p, 0, peak(y))
CAMQ = []
CAMW = [((69, "air", .4, -15), dict()),                              # clock slam -> side-track climb starts
        ((130, "air", .5, -18), dict()),                             # tilt down as the glint turns toward him
        ((180, "mid", 1.4, -19), dict(a=158, b=203)),                # crane-up push past the 828 m tower to 2.7 km
        ((366, "snap", .3, -9), dict(low=-4)),                       # the whip down out of the spin (fastest move in the reel)
        ((461, "air", .9, -17), dict()),                             # slow sink at 330 km/h
        ((533, "whip", .3, -10), dict(drift=-.2, low=-5)),           # rewind-whip back to the rifle
        ((747, "snap", .35, -14), dict()),                           # into night San Juan
        ((815, "air", 1.6, -18), dict(a=790, b=860)),                # slow push over the city as the count rises
        ((993, "air", .6, -18), dict()),                             # tilt up with the gun hammering skyward
        ((1087, "swish", .35, -16), dict(drift=.25)),                # small move to the pail
        ((1127, "deep", .7, -16), dict(low=-3))]                     # big pull-back to the soldiers under the plate
for args, kw in CAMW: mwhoosh(*args, **kw)
for f, g in ((257, -15), (483, -19), (611, -16)):      # (973 left dry: "Over" starts on the cut)     # plain shot changes: reversed swish sucks into the cut + low thump
    x = stretch(mk(1471), 1.1)[::-1]; put("cam", lev(x, g), f, 0, len(x) - int(.01 * SR)); put("hit", drum(g - 2, True), f)
# ---------------------------------------------------------------- pause-trim edit (EDIT=edit_sky): every bus so far is cut old -> new timeline
# with 12 ms crossfades; music, gains and the voice below are placed on the NEW timeline via at() = old frame -> new sample.
NO = N; L0 = L; EDIT = os.environ.get("EDIT")
if EDIT:
    import sys, importlib; sys.path.insert(0, R + "skybullet/scripts"); ED = importlib.import_module(EDIT)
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
# ---------------------------------------------------------------- music: Paul Yudin "Discovery Epic" (~143.5 BPM); every re-entry follows a silence
# v3 (2026-12-19, user: v3 sound "cannot hook the viewers all the time"): measured music 8 dB under the DNA fix (median -29.9 vs -22.3 dB)
# -> the sniper reel's driving pulse (leberch "Suspense Mystery" 375354; this reel is the sniper follow-up), beat-tracked, full from
# frame 1 at -18 dB, only the two story drops kept ("stops dead", the thud) + the comic beat before "Two".
import librosa
MU = load(A + "derinkuyu/audio/leberch-suspense-mystery-375354.mp3")
_y = MU.mean(1)[::2].astype(np.float32); _t, _bf = librosa.beat.beat_track(y=_y, sr=SR // 2, start_bpm=120); BT = librosa.frames_to_time(_bf, sr=SR // 2)
def norm(m): lv = np.sqrt(uniform_filter1d((m ** 2).mean(1), 3 * SR))[:, None] + 1e-4; m = m / lv ** .5; return m / np.sqrt((m[SR * 20:SR * 90] ** 2).mean())
MU = norm(MU); fm = int(.012 * SR); bn = lambda t: float(BT[np.argmin(np.abs(BT - t))])
def mseg(pos, a, b, fi=fm, fo=fm, g=1.):
    i, j = at(a), (at(b) if b <= NO else L); k = int(pos * SR); y = MU[k:k + j - i].copy(); n1, n2 = max(fi, 1), max(fo, 1)
    y[:n1] *= np.sin(np.linspace(0, 1, n1) * np.pi / 2)[:, None]; y[-n2:] *= np.cos(np.linspace(0, 1, n2) * np.pi / 2)[:, None]; BUS["mus"][i:i + len(y)] += y * g
TA = bn(6.0)                                                         # the rifle at f1 lands on a beat
mseg(TA, 1, 221, 1, int(.04 * SR))                                   # hook drive -> hard drop on "stops"
P2 = bn(TA + 40.) - (at(347) - at(257)) / SR                        # fresh bars; a beat lands on the base-first drop (f347)
mseg(P2, 257, 488, int(.08 * SR), int(.03 * SR))                     # back in on "Still spinning", builds through the fall, cut before the thud
P3 = bn(TA + 75.) - (at(566) - at(527)) / SR                        # a beat lands on the second shot (f566)
mseg(P3, 527, 1040, int(.04 * SR), int(.08 * SR))                    # second shot -> arc -> San Juan -> 1919, out for the comic beat before "Two"
mseg(TA - (L - at(1088)) / SR, 1088, NO + 1, int(.25 * SR), 1)       # pre-roll of the bars that open f1: seamless loop
MV = {1: 1.05, 67: 1.0, 68: 1.15, 109: 1.1, 110: .9, 150: .95, 151: 1.1, 198: 1.15, 220: 1.15, 221: 0, 256: 0, 257: .75, 345: .9, 347: 1.05, 372: 1.0, 418: 1.15, 487: 1.15, 488: 0,
      526: 0, 527: .9, 566: 1.2, 643: 1.15, 745: 1.05, 746: .85, 801: 1.05, 849: .7, 869: .7, 870: .8, 949: .9, 979: 1.0, 1039: .9, 1040: 0, 1087: 0, 1088: .6,
      1150: .9, 1168: 1.1, 1192: 1.05, NO: 1.05}
BUS["mus"][:L] *= env(MV)[:, None] * db(-18 + MUSG)
# motion air: a real air-rush layer whose level follows the measured camera speed, so every move is heard, not only the big ones
_mo = np.interp(fr if not EDIT else np.array([ED.frames()[min(int(q) - 1, ED.N - 1)] for q in fr]), np.arange(1, NO + 1), MOT)
_me = uniform_filter1d(np.clip(_mo / 7., 0, 1) ** .7, int(.12 * SR))
_air = hp(lp(loopbed(F("freefall", 169913, True), 3, 20), 6000), 250)[:L]
BUS["cam"][:L] += _air * _me[:, None] * db(-21)
# ---------------------------------------------------------------- hierarchy, wrap, duck, sum
TRIM = dict(hit=-4.5 + SFXG, fx=1. + SFXG, foley=-2. + SFXG, wh=-5. + SFXG, cam=float(os.environ.get("CAMG", "-4")) + SFXG, amb=0., air=0., mus=0.)
HERO = {1: 4, 37: 3, 68: 2, 133: 2.5, 200: 1.5, 221: 2, 347: 2, 418: 2.5, 505: 5, 566: 3.5, 643: 2, 767: 2, 801: 2.5, 873: 2, 979: 4, 1052: 3, 1079: 3, 1168: 6}
gain = np.zeros(X)
for f_, g_ in HERO.items(): i_ = at(f_) - int(.02 * SR); j_ = at(f_) + int(.4 * SR); gain[i_:j_] = np.maximum(gain[i_:j_], g_)
gain = uniform_filter1d(gain, int(.03 * SR)); hook = np.interp(1 + np.arange(X) / SR * 30, [1, at(100) / SR * 30 + 1, at(110) / SR * 30 + 1, 1e5], [1.5, 1.5, 0, 0])
for k_, v_ in TRIM.items(): BUS[k_] *= db(v_ + np.zeros(X) + (hook if k_ != "mus" else 0) + (gain if k_ == "hit" else gain * .4 if k_ in ("fx", "wh") else 0))[:, None]
for k in BUS: b = BUS[k]; e = b[L:2 * L]; b[:len(e)] += e; BUS[k] = b[:L]
v = subprocess.run(["ffmpeg", "-v", "error", "-i", R + "skybullet/skybullet_vo_LOCKED.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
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
actc = uniform_filter1d(maximum_filter1d(np.clip(ve / db(-34), 0, 1), int(.06 * SR)), int(.03 * SR))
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
g = 1.; OUT = O + f"sky_mix_{VER}.wav"
for q in range(8):
    y, gr = lim(mix * g, db(-3.0)); save(y, OUT); I, lra, tp = meas(OUT); print("I", I, "LRA", lra, "TP", tp, "maxGR", round(-20 * np.log10(gr.min()), 1))
    if abs(I + 14.5) < .12: break
    g *= db(-14.5 - I)
os.makedirs(O + "stems", exist_ok=True)
for k, b in B.items(): save(b * g, O + f"stems/{VER}_{k}.wav")
# ---------------------------------------------------------------- report
bp = lambda x: sosfilt(butter(2, [600, 5000], "band", fs=SR, output="sos"), x, axis=0); ph = lambda x: sosfilt(butter(4, [300, 7000], "band", fs=SR, output="sos"), x, axis=0)
rms = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)
W = json.load(open(R + "skybullet/skybullet_timestamps.json", encoding="utf-8"))["words"]
if EDIT: W = [dict(w, start=ED.t_new(w["start"]), end=ED.t_new(w["end"]), frame_start=ED.snap(w["frame_start"])) for w in W]; W = [w for w in W if w["start"] is not None and w["end"] is not None]
V, Bd = bp(vo), bp(bed)
mg_ = [(rms(V[int(w["start"] * SR):int(w["end"] * SR)]) - rms(Bd[int(w["start"] * SR):int(w["end"] * SR)]), w["word"], w["frame_start"]) for w in W]
print("speech margin 600-5k: median %.1f dB" % np.median([x[0] for x in mg_]), "| worst", [(w, f, round(x, 1)) for x, w, f in sorted(mg_)[:10]])
P = ph(y.mean(1)); Pv = ph(vo.mean(1) * g); vpk = max(rms(Pv[at(w["frame_start"]):at(w["frame_start"]) + 9600]) for w in W)
print("voice phone-band peak (200 ms)", round(vpk, 1))
for f in sorted(HERO): a = at(f); print(f"{f:5d} full {rms(y[a:a + 9600]):6.1f} phoneMono {rms(P[a:a + 9600]):6.1f}")
print("seam step", np.abs(y[0] - y[-1]).max().round(4), "typ", np.abs(np.diff(y[:4800], axis=0)).max().round(4))
mm = (y[:, 0] + y[:, 1]) / 2; print("mono fold-down vs stereo (dB):", round(rms(mm) - rms(y), 2))
