# VEST: full sound. Real recordings only (CC0 Freesound + Mixkit), music The Mountain "Discovery World" 158068 (Pixabay).
# Built on skybullet/audio/mix_sky.py. The locked voice-over is only added, never processed.
# -> vest/audio/vest_mix_<VER>.wav + stems.   VER=v1 python mix_vest.py
import numpy as np, subprocess, re, os, json
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
R = "D:/3d shorts/"; A = R + "assets/"; S = A + "sniper/sfx/"; K = A + "skybullet/sfx/"; O = R + "vest/audio/"
VER = os.environ.get("VER", "v1"); MUSG = float(os.environ.get("MUSG", "0")); SFXG = float(os.environ.get("SFXG", "0"))
SR = 48000; N = 1066; L = N * SR // 30; X = L + 10 * SR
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
V_ = lambda i, keep=False: F("vest", i, keep)
# ---------------------------------------------------------------- beds (frame -> amplitude, circular: f1066 meets f1)
street = loopbed(V_(882906, True), 10, 60)         # a real quiet town street by day
yard = loopbed(V_(366890, True), 5, 60)            # a real back yard
proj = loopbed(sk(412145, True), 8, 40)            # a real film projector (1970s beats)
B_ST = env({1: .8, 50: .7, 102: .5, 250: .5, 252: .25, 535: .25, 540: .6, 627: .6, 629: .1, 642: .1, 645: .85, 798: .85, 805: 0, 1045: 0, 1047: .8, 1066: .8})
B_YD = env({1: 0, 798: 0, 806: .9, 960: .9, 966: .6, 1045: .6, 1047: 0, 1066: 0})
B_PJ = env({1: 0, 798: 0, 806: .8, 870: .6, 960: .35, 1040: .3, 1046: 0, 1066: 0})
for x, e, g, b in ((street, B_ST, -29, "amb"), (yard, B_YD, -29, "amb"), (hp(proj, 300), B_PJ, -32, "amb")):
    BUS[b][:L] += x * e[:, None] * db(g)
# ---------------------------------------------------------------- cue sources
rv1 = V_(683175); rv2 = V_(683186); rvs = V_(541818); bh = V_(276600); pu = V_(411693); sock = V_(520943)
snap = V_(574752); crack = V_(269025); vel = V_(85709); vel2 = V_(536231); boots = V_(563968); cock = V_(402790)
thud = sk(732684); dull = sk(616295); creak = F("splinter", 536187); deep = F("splinter", 877977)
chime = F("cactus", 398496); ting = F("cactus", 170237); paper = F("cactus", 400927)
rng = np.random.default_rng(11)
def vesthit(f, g=-10, heavy=True, pan=0.):
    "a round into soft armour: a real body hit + a damp fabric slap, drum weight under it"
    hit_at(bh, 0, .8, .45, g, f, pan, "hit", .25); hit_at(sock, 0, 3, .35, g - 5, f, pan, "hit", .2)
    if heavy: put("hit", drum(g - 6, True), f)
# --- S01 (1-50): the bullet is already flying at the vest; it stops dead on "stopped" (f35)
passby(1, -21, -.3); rise(14, 35, -21, 2.0, 1714, 1.6)
vesthit(35, -8); put("hit", big(-14), 35); put("foley", lev(cut(paper, 0, .9, .005, .5), -27), 36, .2)
# --- v2 hook: the camera pulls back from the hit and swings to the side (f42-74); the vest PUNCHES 4 cm on "punch" (f95)
put("hit", drum(-16, True), 95); hit_at(pu, 0, .45, .4, -22, 95, 0, "foley", .2)
# --- S03 (v2 51-166): the section slices open f62-80, the 4 cm bulge, stat pop f99
label(99, -21); put("foley", lev(cut(creak, 0, 1.0, .02, .4), -27), 112, -.1)
# --- S04 (167-249): rewind, then side-track with the bullet; "1,400 km/h" (f179)
passby(175, -20, .4, 1.3); label(179, -20); put("hit", drum(-17), 179)
# --- S05 (250-355): dolly over the weave, "5x" (f292)
label(292, -20); put("hit", drum(-18, True), 292)
# --- S06 (356-397): the weave catches it like a net (yarns stretch, glow)
put("hit", lev(cut(dull, .05, 1.0, .002, .6), -13), 357, al=int(.02 * SR)); put("foley", lev(cut(creak, 0, 1.2, .01, .6), -23), 360, .1)
put("fx", lev(cut(chime, 0, 2.0, .001, 1.4), -27), 377, al=onset(chime, .3))
# --- S07 (398-485): the tip squashes flat (f409-440)
put("hit", mixl((lev(cut(thud, .2, .8, .003, .5), -12), 0), (lev(dec(cut(mk(1686), 0, 1.2, .001, .8), .4), -19), 0)), 409, al=int(.02 * SR))
put("foley", lev(cut(creak, 1.0, 1.0, .01, .5), -25), 414, -.1); put("hit", drum(-19, True), 424)
# --- S08 (486-535): pull back through the layers, arrows spread (f491-530)
rise(491, 503, -22, 2.0, 1490, 1.2); put("fx", lev(cut(ting, 0, 1.2, .001, .9), -24), 503, al=onset(ting, .3))
# --- S09 (536-583): whip behind the vest, music cut on "But"
put("hit", drum(-18, True), 549)
# --- S10 (584-642): the back face bulges into the ribs; cut to the lab clay dent, "44 mm" (f633)
put("wh", lev(cut(deep, 0, 1.1, .01, .6), -23), 598, al=peak(cut(deep, 0, 1.1)))
put("hit", lev(cut(dull, .05, 1.0, .002, .6), -12), 629, al=int(.02 * SR)); label(633, -20); put("hit", drum(-16), 633)
# --- S11 (643-798): stagger, X-ray bruise (f673), rib crack (f716), walks away (765-798), whip up
hit_at(bh, 0, .8, .4, -19, 650, -.1, "foley", .25)
rise(664, 676, -22, 2.0, 1490, 1.0); put("fx", lev(cut(chime, 0, 2.0, .001, 1.4), -27), 676, al=onset(chime, .3))
hit_at(crack, 0, .7, .5, -13, 716, .15, "hit", .3); hit_at(snap, 0, 2, .4, -19, 716, .15, "foley", .25); put("fx", lev(cut(ting, 0, .8, .001, .6), -25), 717, al=onset(ting, .3))
for k, f in enumerate(range(767, 798, 9)):
    t = 2 + 1.7 * k; hit_at(boots, t, t + 1.6, .35, -24 - 1.5 * k, f, -.15 + .1 * k, "foley", .2)
# --- S12 (799-869): 1970s back yard, whip down, push in
put("hit", drum(-18, True), 806)
# --- S13 (870-961): "RICHARD DAVIS" (f873), pizza box, "put one on" (pats + velcro 936-956)
label(873, -21); put("foley", lev(cut(paper, 1.0, .6, .005, .3), -28), 905, .2)
hit_at(vel, 0, .8, .7, -21, 937, .1, "foley", .3)
for f in (941, 947, 953): hit_at(sock, rng.uniform(0, 12), 14, .3, -25, f, .1, "foley", .15)
# --- S14 (962-1045): hammer back, the shot into his own vest (f969), the 1 -> 192 montage (999-1044)
hit_at(cock, 0, 2.3, .5, -19, 962, -.2, "foley", .3)
put("hit", lev(cut(rv1, max(0, onset(rv1, .3) / SR - .004), 2.7, .001, 1.6), -8), 969); vesthit(969, -12); put("hit", big(-14), 969); label(972, -24)
FIRES = [int(round(999 + 45 * (k / 13) ** .75)) for k in range(14)]
for j, f in enumerate(FIRES):
    t = rng.uniform(0, 6.5); hit_at(rvs, t, t + .5, .35 if j < 13 else 1.4, -13 - rng.uniform(0, 2), f, rng.uniform(-.25, .25), "hit", .2 if j < 13 else 1.0)
    hit_at(bh, 0, .8, .25, -21, f, 0, "foley", .15); tick(f + 1, -30, 0)
put("hit", big(-12), FIRES[-1]); label(FIRES[-1], -21)
# ---------------------------------------------------------------- v3 camera moves (peak frame = fastest frame of each move, cam_motion.json)
mwhoosh(20, "air", 1.0, -15, drift=.35, a=1, b=34)                 # S01: tracking the bullet in
mwhoosh(43, "mid", .5, drift=-.3)                                  # the pull-back off the hit
mwhoosh(62, "air", .8, low=-3, drift=.4)                           # swing round to the side, section opens
mwhoosh(118, "deep", 1.8, -16, a=84, b=150)                        # slow push in on the 4 cm bulge (a swell, not a whip)
mwhoosh(171, "deep", .35, -7, rev=True); mwhoosh(171, "whip", .2, -9, drift=-.4)     # rewind whip S03>S04
mwhoosh(253, "snap", .67, low=-4, drift=.3)                        # S04>S05 onto the weave
mwhoosh(357, "swish", .3)                                          # S05>S06
mwhoosh(401, "whip", .37, -10, drift=-.3)                               # S06>S07 down to the tip
mwhoosh(486, "snap", .4, low=-4, drift=.3)                         # S07>S08 pull back through the layers
mwhoosh(543, "snap", .4, -7, low=-3, drift=.5)                     # S08>S09 whip behind the vest, in the music gap
mwhoosh(584, "swish", .3, -12)                                     # S09>S10 settle onto the bulge
mwhoosh(627, "whip", .15, -12, drift=-.3)                           # S10>S10L whip to the lab block
mwhoosh(642, "snap", .25, -7, low=-4, drift=.3)                    # S10L>S11 whip back to the street
mwhoosh(792, "whip", .3, -8, drift=-.2)                            # whip up to the sky
mwhoosh(805, "snap", .3, -7, low=-3, drift=.2)                     # whip down into the 1970s yard
mwhoosh(907, "air", .8, -14, drift=.2)                             # S13 drift across the table
mwhoosh(939, "swish", .47, -13, drift=-.2)                         # S13 move onto the vest
mwhoosh(964, "whip", .3, -11.5, drift=.3)                             # S13>S14 onto the shot
mwhoosh(1001, "air", 1.3, -15, low=-4)                             # montage push
rise(1049, 1066, -16, 2.2, 1474, 1.0); mwhoosh(1058, "deep", .6, -15, a=1046, b=1064)   # the loop move rising into f1
# ---------------------------------------------------------------- music: The Mountain "Discovery World" 158068; every re-entry follows a silence
MU = load(A + "derinkuyu/audio/the_mountain-discovery-world-158068.mp3")
def norm(m): lv = np.sqrt(uniform_filter1d((m ** 2).mean(1), 3 * SR))[:, None] + 1e-4; m = m / lv ** .5; return m / np.sqrt((m[SR * 30:SR * 90] ** 2).mean())
MU = norm(MU); fm = int(.012 * SR)
def mseg(pos, a, b, fi=fm, fo=fm, g=1.):
    i, j = at(a), (at(b) if b <= N else L); k = int(pos * SR); y = MU[k:k + j - i].copy(); n1, n2 = max(fi, 1), max(fo, 1)
    y[:n1] *= np.sin(np.linspace(0, 1, n1) * np.pi / 2)[:, None]; y[-n2:] *= np.cos(np.linspace(0, 1, n2) * np.pi / 2)[:, None]; BUS["mus"][i:i + len(y)] += y * g
TA = 40.0
mseg(TA, 1, 24, 1, int(.04 * SR))                                   # hook, drops out 0.37 s before the hit
mseg(TA + 50 / 30, 51, 531, int(.2 * SR), int(.03 * SR))            # back on "bullet", runs through the science, cut before "But"
mseg(8.0, 549, 750, int(.25 * SR), int(.3 * SR))                    # darker, thinner: the push, the bulge, the bruise
mseg(52.0, 750, 962, int(.05 * SR), int(.03 * SR))                  # relief lift on "but they walk away" -> Davis
mseg(64.0, 996, 1045, int(.02 * SR), int(.08 * SR))                 # the montage
mseg(TA - (L - at(1049)) / SR, 1049, N + 1, int(.2 * SR), 1)        # pre-roll of the bars that open f1: seamless loop
MV = {1: 1., 24: 1., 51: .8, 102: .75, 166: .85, 249: .8, 355: .85, 409: .9, 530: .9, 549: .5, 640: .55, 700: .5, 749: .5, 750: .85, 798: .85, 806: .6,
      870: .6, 960: .7, 996: 1., 1045: 1., 1049: .5, 1066: 1.}
BUS["mus"][:L] *= env(MV)[:, None] * db(-21 + MUSG)
# ---------------------------------------------------------------- hierarchy, wrap, duck, sum
TRIM = dict(hit=-4.5 + SFXG, fx=1. + SFXG, foley=-2. + SFXG, wh=-5. + SFXG, cam=float(os.environ.get("CAMG", "-4")) + SFXG, amb=0., air=0., mus=0.)
HERO = {35: 4.5, 95: 2, 179: 2, 292: 2, 357: 2.5, 409: 3, 549: 2, 629: 3, 716: 3, 969: 5, 1044: 3}
gain = np.zeros(X)
for f_, g_ in HERO.items(): i_ = at(f_) - int(.02 * SR); j_ = at(f_) + int(.4 * SR); gain[i_:j_] = np.maximum(gain[i_:j_], g_)
gain = uniform_filter1d(gain, int(.03 * SR)); hook = np.interp(1 + np.arange(X) / SR * 30, [1, 95, 105, 1e5], [1.5, 1.5, 0, 0])
for k_, v_ in TRIM.items(): BUS[k_] *= db(v_ + np.zeros(X) + (hook if k_ != "mus" else 0) + (gain if k_ == "hit" else gain * .4 if k_ in ("fx", "wh") else 0))[:, None]
for k in BUS: b = BUS[k]; e = b[L:2 * L]; b[:len(e)] += e; BUS[k] = b[:L]
v = subprocess.run(["ffmpeg", "-v", "error", "-i", R + "vest/vest_vo_LOCKED.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], stdout=subprocess.PIPE, check=True).stdout
vo = np.frombuffer(v, np.float32).reshape(-1, 2).astype(float); vo = np.pad(vo, ((0, max(0, L - len(vo))), (0, 0)))[:L]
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
g = 1.; OUT = O + f"vest_mix_{VER}.wav"
for q in range(8):
    y, gr = lim(mix * g, db(-3.0)); save(y, OUT); I, lra, tp = meas(OUT); print("I", I, "LRA", lra, "TP", tp, "maxGR", round(-20 * np.log10(gr.min()), 1))
    if abs(I + 14.5) < .12: break
    g *= db(-14.5 - I)
os.makedirs(O + "stems", exist_ok=True)
for k, b in B.items(): save(b * g, O + f"stems/{VER}_{k}.wav")
# ---------------------------------------------------------------- report
bp = lambda x: sosfilt(butter(2, [600, 5000], "band", fs=SR, output="sos"), x, axis=0); ph = lambda x: sosfilt(butter(4, [300, 7000], "band", fs=SR, output="sos"), x, axis=0)
rms = lambda z: 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)
W = json.load(open(R + "vest/vest_timestamps.json", encoding="utf-8"))["words"]; V, Bd = bp(vo), bp(bed)
mg_ = [(rms(V[int(w["start"] * SR):int(w["end"] * SR)]) - rms(Bd[int(w["start"] * SR):int(w["end"] * SR)]), w["word"], w["frame_start"]) for w in W]
print("speech margin 600-5k: median %.1f dB" % np.median([x[0] for x in mg_]), "| worst", [(w, f, round(x, 1)) for x, w, f in sorted(mg_)[:10]])
P = ph(y.mean(1)); Pv = ph(vo.mean(1) * g); vpk = max(rms(Pv[at(w["frame_start"]):at(w["frame_start"]) + 9600]) for w in W)
print("voice phone-band peak (200 ms)", round(vpk, 1))
for f in sorted(HERO): a = at(f); print(f"{f:5d} full {rms(y[a:a + 9600]):6.1f} phoneMono {rms(P[a:a + 9600]):6.1f}")
Cm = B["cam"] * g
for f_, g_ in CAMQ: a = at(f_) - 3600; print(f"cam f{f_:5d} set {g_:6.1f}  whoosh-vs-mix {rms(Cm[max(0, a):a + 7200]) - rms(y[max(0, a):a + 7200]):6.1f} dB")
print("seam step", np.abs(y[0] - y[-1]).max().round(4), "typ", np.abs(np.diff(y[:4800], axis=0)).max().round(4))
mm = (y[:, 0] + y[:, 1]) / 2; print("mono fold-down vs stereo (dB):", round(rms(mm) - rms(y), 2))
