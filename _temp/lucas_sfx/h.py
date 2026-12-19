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