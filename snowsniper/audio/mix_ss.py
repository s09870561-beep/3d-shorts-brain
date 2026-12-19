"""Snow sniper sound design v1. Real CC0 recordings only (assets/snowsniper/sfx + earlier kits, see SOURCES.md).
python snowsniper/audio/mix_ss.py OUT.wav [stems_dir]      (project root; needs snowsniper/audio/cam_motion.json)
Idea: the cold is the bed (wind over open snow, never silent); three rifle shots are the only loud things; every
giveaway (cloud, puff, flash, glint) gets a bright metallic ping as the enemy scope snaps onto it; the music cuts out on
"You fire first" and again on the impact; the hospital is a muffled room tone and a slow heart; a piano carries the
reveal and fades into the wind so the loop back to frame 1 is seamless. Every cue is timed from s_shots.py frames.
Levels are dB re the voice's speech level; helpers and master chain are the blister template (mix_blister.py)."""
import math, sys, os, subprocess, json, numpy as np
from scipy.signal import butter, sosfiltfilt, resample_poly, fftconvolve
from scipy.ndimage import uniform_filter1d, maximum_filter1d, minimum_filter1d, gaussian_filter1d

SR = 48000; NF = 1053; NS = int(round(NF / 30 * SR)); OUT = sys.argv[1]
DS = ['assets/snowsniper/sfx/', 'assets/blister/sfx/', 'assets/beesting/sfx/', 'assets/ingrown/sfx/', 'assets/skintag/sfx/', 'assets/veins/sfx/']
C = {}; USED = set()
S = lambda f: int(round((f - 1) / 30 * SR)); db = lambda g: 10 ** (np.asarray(g) / 20)
rms = lambda x: np.sqrt(np.mean(np.square(x)) + 1e-15); FR = np.arange(NS) / SR * 30 + 1


def rd(p):
    if p not in C:
        C[p] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                            capture_output=True).stdout, np.float32).reshape(-1, 2).astype(float)
    return C[p]


def P(i):
    USED.add(str(i))
    return next(d for d in DS if os.path.exists(f'{d}{i}.mp3')) + f'{i}.mp3'


def flt(x, t, f, o=2): return sosfiltfilt(butter(o, f, t, fs=SR, output='sos'), x, axis=0)
def ste(x, n=2400): return np.sqrt(np.maximum(uniform_filter1d(np.square(x).mean(1) if x.ndim > 1 else np.square(x), n), 0) + 1e-15)
def safe(x): return x if np.corrcoef(x[:, 0], x[:, 1])[0, 1] >= .6 else np.c_[x[:, 0], x[:, 0]]       # phones are mono


vo = rd('snowsniper/snowsniper_vo_LOCKED.wav')[:NS]; vo = np.pad(vo, ((0, NS - len(vo)), (0, 0)))
e_ = ste(vo, 4800); act = e_ > e_.max() * .06; VR = rms(vo[act])
act = uniform_filter1d(maximum_filter1d(act.astype(float), int(.12 * SR)), int(.08 * SR))
B = {k: np.zeros((NS, 2)) for k in ('hero', 'fx', 'wh', 'amb')}; LOG = []


def put(b, x, s):
    if s < 0: x = x[-s:]; s = 0
    m = min(len(x), NS - s)
    if m > 0: B[b][s:s + m] += x[:m]


def cue(i, f, g, a=0., d=None, at='pk', bus='fx', sp=1., lo=45, hi=None, fi=.004, fo=.08, pan=0., sat=0., env=None, tau=None):
    """i=file, f=frame, g=dB re voice, a/d=source window (s). at: 'pk' loudest 10 ms on the frame, 'in' starts there,
    'end' ends there, a number = that source second lands on the frame. pan: -1..1 or (from,to)"""
    x = rd(P(i)); x = safe(x[int(a * SR):int((a + d) * SR) if d else None].copy())
    if sp != 1: x = resample_poly(x, 200, int(round(200 * sp)), axis=0)
    if hi: x = flt(x, 'low', hi)
    x = flt(x, 'high', lo)
    if sat: k = np.max(abs(x)) + 1e-9; x = x * .8 + flt(np.tanh(x / k * 8), 'band', [140, 1400]) * sat * k
    n = len(x); w = np.ones(n); q = max(1, min(n, int(fi * SR))); w[:q] = np.linspace(0, 1, q)
    q = max(1, min(n, int(fo * SR))); w[-q:] *= np.linspace(1, 0, q) ** 1.3; x *= w[:, None]
    pk = int(np.argmax(uniform_filter1d(np.square(x).mean(1), 480)))
    if tau: t = np.maximum(0, np.arange(n) - pk) / SR; x *= np.exp(-t / tau)[:, None]
    if env: x *= db(np.interp(np.linspace(0, 1, n), [p for p, _ in env], [v for _, v in env]))[:, None]
    ref = ste(flt(x, 'high', 140) if not (hi and hi < 260) else x); x *= VR * db(g) / ref.max()
    p = np.linspace(*pan, n) if isinstance(pan, tuple) else np.full(n, pan); x *= np.c_[np.minimum(1, 1 - p), np.minimum(1, 1 + p)]
    off = pk if at == 'pk' else 0 if at == 'in' else n if at == 'end' else int((at - a) / sp * SR)
    put(bus, x, S(f) - off); LOG.append((float(f), str(i), bus, float(g), int(S(f) - off), len(x)))


def onsets(i, n, a=0., b=None, gap=.25, band=(300, 8000)):
    """the n strongest separated transients of a recording (s): crunches, cracks, ticks"""
    x = safe(rd(P(i)))[:, 0]; x = x[int(a * SR):int(b * SR) if b else None]; e = ste(flt(x, 'band', list(band)), 240)
    o = np.maximum(0, np.diff(e, prepend=e[0])); o = uniform_filter1d(o, 120); r = []
    for _ in range(n * 4):
        k = int(np.argmax(o))
        if o[k] <= 0: break
        r.append(a + k / SR); o[max(0, k - int(gap * SR)):k + int(gap * SR)] = 0
        if len(r) >= n: break
    return sorted(r)


# ------------------------------------------------ vocabulary
CR = onsets(559459, 14, 2, 60)            # hard crunchy snow
IC = onsets(342546, 8)                    # small ice cracks
TK = onsets(412751, 6, gap=.4, band=(1500, 9000))
def crunch(f, g, k=0, sp=1., pan=0., **q): t = CR[k % len(CR)]; cue(559459, f, g, t - .03, .22, at=t, sp=sp, lo=180, fi=.004, fo=.08, pan=pan, **q)
def crack(f, g, k=0, sp=1., pan=0., lo=700, **q): t = IC[k % len(IC)]; cue(342546, f, g, t - .01, .25, at=t, sp=sp, lo=lo, fo=.12, pan=pan, **q)
def tick(f, g, k=0, sp=1., pan=0.): t = TK[k % len(TK)]; cue(412751, f, g, t - .005, .07, at=t, sp=sp, lo=900, fo=.03, pan=pan)
def ping(f, g, sp=1., pan=0., **q): cue(349504, f, g, 0, 1.6, sp=sp, lo=1200, fo=.9, tau=.5, pan=pan, **q)          # the giveaway motif
def shine(f, g, sp=1., lo=1500, **q): cue(641389, f, g, 1.6, 2.6, sp=sp, lo=lo, fi=.3, fo=.6, **q)
def click(f, g, k=0, sp=1., **q): a = (2.03, 3.62, 1.10)[k % 3]; cue((263459, 370345, 263459)[k % 3], f, g, a, .14, sp=sp, lo=300, fo=.04, **q)
def slam(f, g=-6): cue(167080, f, g, 0, .5, bus='hero', lo=250)          # phone-band body for stat pops (thud + sub live under 600 Hz)
def sub(f, g, n=2, d=1.3, bus='hero'): cue(754419 + n, f, g, 0, d, at='in', hi=180, lo=32, bus=bus, fo=d * .7)
def thud(f, g, sp=1., **k): cue(369394, f, g, 0, 1.2, sp=sp, lo=55, bus=k.pop('bus', 'hero'), sat=k.pop('sat', .5), fo=.8, tau=.35, **k)


def shot(f, g, big=False):
    """the Mosin: a real .405 Winchester crack + a rifle report tail + snow-muffled weight, then the echo off the trees.
    Sources trimmed past their pre-roll (room tone / the previous shot's tail softened every transient)."""
    cue(49513, f, g, .125, 2.3, bus='hero', lo=60, fi=.001, fo=1.2, tau=.5)
    cue(238916, f, g - 4, .775, 2.1, at=.79, bus='hero', lo=80, fo=1.0, tau=.7)
    cue(163460, f, g - 7, 0, .66, bus='hero', lo=150, fo=.3)
    sub(f, g - (1 if big else 3), 3, 1.6)
    if big:   # one lone echo across the clearing, in the silence after the music cut (before "In", f691)
        cue(238916, 686, -8, 1.2, 2.5, at='in', bus='fx', lo=200, hi=2500, fi=.05, fo=1.2)
    else:
        cue(238916, f + 9, g - 14, 1.2, 2.5, at='in', bus='fx', lo=200, hi=3000, fi=.05, fo=1.2)      # slap-back off the far trees


HB = [.05, 1.15, 1.95]
def heart(f, g, k=0, hi=900): cue(428874, f, g, HB[k % 3], .62, sp=1.18, sat=.8, hi=hi, fo=.12)


# ------------------------------------------------ music
def mus(i, a, f0, f1, g, fi=.3, fo=.5, lp=None):
    """recording i from source second a placed on f0..f1 (mono, faded)"""
    x = rd(P(i))[:, 0][int(a * SR):]; n = S(f1) - S(f0); x = x[:n]
    if lp: x = flt(x, 'low', lp)
    w = np.ones(len(x)); q = int(fi * SR); w[:q] = np.linspace(0, 1, q) ** 1.5; q = int(fo * SR); w[-q:] *= np.linspace(1, 0, q) ** 1.5
    x = x * w / rms(x[:min(len(x), 10 * SR)]) * db(g); y = np.zeros(NS); y[S(f0):S(f0) + len(x)] = x; return y


MU = (mus(387223, 0.0, 1, 671, 0, fi=.01, fo=.03)            # suspense: from frame 1 to "You fire first" (hard stop on the shot)
      + mus(350955, 30.0, 694, 834, -2, fi=1.2, fo=.03)       # the 100 days / 500 hits stretch, stops on the impact
      + mus(215767, 4.0, 905, 1053, -1, fi=1.4, fo=1.6))     # piano: the day the war ends -> the name -> fades into the wind
mu = np.c_[MU, MU]; mu = flt(mu, 'high', 40)
ride = np.interp(FR, [1, 12, 27, 195, 199, 214, 222, 226, 232, 240, 250, 370, 375, 384, 392, 426, 429, 444, 448, 600, 660, 662, 669, 694, 760, 790, 830, 905, 950, 990, 1053],
                     [-12, -10, 0, 0, -8, -8, 0, 0, -22, -22, 0, 0, -22, -20, 0, 0, -8, -8, 0, 0, 0, -12, -12, -1, 0, 1, 1.5, 0, 0, .5, 0])
mu *= VR * db(-9.5); h_ = flt(mu, 'high', 280); mu = (mu - h_) * db(-5.0 * act)[:, None] + h_ * db(-11.5 * act)[:, None]; mu *= db(ride)[:, None]


# ------------------------------------------------ beds
def bed(i, a, g, keys, x=1.2, hp=60, lp=None, sp=1.):
    """looping ambience with a level curve keys={frame:dB}; crossfaded with itself so the reel loops"""
    y = safe(rd(P(i))); y = y[int(a * SR):int(a * SR) + int((NS + x * SR) * sp) + SR]
    if sp != 1: y = resample_poly(y, 200, int(200 * sp), axis=0)
    while len(y) < NS + int(x * SR): y = np.concatenate([y, y])
    q = int(x * SR); r = y[:NS + q].copy(); w = np.sqrt(np.linspace(0, 1, q))[:, None]; r[:q] = r[:q] * w + r[NS:NS + q] * w[::-1]
    r = flt(r[:NS], 'high', hp); r = flt(r, 'low', lp) if lp else r; K_ = sorted(keys)
    ev = gaussian_filter1d(ste(r, 9600)[::480], 20).repeat(480)[:NS, None]; r = r / np.maximum(ev, .8 * np.median(ev))
    B['amb'][:] += r * VR * db(g) * db(np.interp(FR, K_, [keys[k] for k in K_]))[:, None]


OUTD = {1: 0, 290: 0, 300: -6, 317: -6, 372: 0, 660: 0, 662: -6, 669: -6, 672: 0, 690: 0, 700: 4, 780: 4, 800: 0, 856: 0, 863: -60, 928: -60, 934: 0, 1053: 0}
bed(117513, 40, -21, OUTD, hp=90)                                                   # wind over open snow
bed(405601, 10, -27, {1: -60, 690: -60, 705: 0, 780: 2, 795: -60, 1053: -60}, hp=120, lp=6000)   # time-lapse: the wind of 100 days
bed(670070, 5, -19, {1: -60, 860: -60, 866: 0, 924: 0, 930: -60, 1053: -60}, hp=50, lp=5000)       # field hospital room tone

# ------------------------------------------------ S01 frost face (nothing new on the first syllable "Minus", f2)
for k, f in enumerate((12, 15, 18, 21)): crack(f, -10 + k, k, sp=1.2, pan=.2, lo=2500, bus='hero')   # above the "forty" vowels
thud(16, -6, 1.1, sat=1.2); slam(16, -4); sub(16, -7, 1, .6, 'fx'); cue(519438, 36, -12, 0, 1.6, at='in', lo=200, fo=.5, sp=1.1)
# ------------------------------------------------ S02 breath out -> the cloud; glint plant
cue(519438, 46, -5, 0, 2.0, at='in', lo=120, fo=.6, sp=.9, bus='hero')
shine(70, -5, sp=1.1); ping(72, -9, 1.3)
# ------------------------------------------------ S03 dash to the enemy; S04 his scope locks onto the cloud
click(117, -8, 0, .9, bus='hero'); ping(121, -3, bus='hero'); thud(121, -9, 1.3)
# ------------------------------------------------ S05 a mitten of snow into the mouth
crunch(147, -8, 0, .95); crunch(150, -10, 3, 1.05); cue(320876, 156, -14, 13.1, .4, lo=150)
crunch(163, -9, 5, .85, pan=-.1); crunch(170, -13, 7, .9); crunch(178, -15, 9, .8)
for k in range(5): cue(378059, 150 + 2.3 * k, -21 + k, 0, .3, sp=1.3 + .1 * k, lo=400, pan=.3)
# ------------------------------------------------ S06 his scope searches: no cloud
click(201, -14, 1, 1.1); cue(865550, 197, -15, 20, 0.6, at='in', lo=150, hi=2500, fi=.2, fo=.3)
# ------------------------------------------------ S07 the shot blasts the snow into a white puff
cue(320876, 228, -13, 13.1, .3, lo=200)
shot(233, 2)
cue(457528, 233.5, -4, 0, 2.2, at=1.28, bus='hero', lo=80, fo=.8); cue(167080, 234, -6, 0, .8, bus='hero', lo=100)
for k in range(8): cue(378059, 243 + 3.1 * k, -18 - .6 * k, 0, .3, sp=1.15 + .07 * k, lo=300, pan=(-.4, .4)[k % 2])
# ------------------------------------------------ S08 his scope snaps onto the puff
click(295, -8, 0, 1.05); ping(298, -5, 1.0); thud(298, -10, 1.2, bus='fx')
# ------------------------------------------------ S09 pour water on it; it freezes
cue(351725, 318, -10, 0, 1.0, lo=300, fo=.3); cue(536953, 322, -16, 2.0, 1.2, lo=200, fo=.4)
cue(434144, 326, -6, 1.55, 2.1, at='in', lo=120, fi=.05, fo=.35, env=[(0, -2), (.75, 0), (1, -6)], bus='hero')
cue(268862, 356, -6, 10.0, 1.4, at='in', lo=600, fi=.02, fo=.5, bus='hero'); cue(369982, 358, -9, 8.9, 1.1, at='in', lo=900, fo=.5)
for k, f in enumerate((357, 359.5, 362, 365)): crack(f, -6 - k, k + 2, sp=.95 + .05 * k, pan=(-.3, .3, -.1, .2)[k])
for k, f in enumerate((362, 366, 369)): tick(f, -15 - k, k + 1, 1.3 + .1 * k, pan=(.3, -.2, .1)[k])   # the triangle stays the scope motif
# ------------------------------------------------ S10 same shot, nothing kicks up
shot(376, 1.5)
for k in range(5): crack(377 + 1.3 * k, -15 - k, k + 4, sp=1.25, pan=(-.2, .2)[k % 2])
# ------------------------------------------------ S11 the scope fogs, then flashes in the sun
cue(369982, 400, -2, 9.0, 1.4, at='in', lo=3000, fi=.15, fo=.5, sp=1.1, bus='hero'); crack(404, -15, 1, 1.4); crack(409, -16, 3, 1.5)
shine(433, 0, sp=.95, lo=4500, bus='hero'); ping(433, -3, 1.2, bus='hero'); sub(433, -9, 1, .8, 'fx')
# ------------------------------------------------ S12 his scope snaps onto the flash
click(450, -8, 0, 1.0); ping(453, -5, .95); thud(453, -10, 1.15, bus='fx')
# ------------------------------------------------ S13 plain iron sights
cue(320876, 474, -10, 13.1, .5, lo=150); click(484, -9, 2, .8); crunch(485, -14, 2, .8)
click(513, -6, 1, 1.2, bus='hero')                                            # notch and post align
# ------------------------------------------------ S14 head lower
cue(320876, 541, -12, 13.1, .35, lo=160, sp=.9); crunch(544, -12, 4, .75); crunch(548, -18, 6, .8)
# ------------------------------------------------ S15 that flash in the trees?
shine(579, 5, sp=1.15, lo=5000, bus="hero"); ping(579, 1, 1.1, bus="hero")      # in the gap after "flash"
# ------------------------------------------------ S16 the sniper hunting you: into his lens
cue(865550, 620, -12, 40, 1.4, at='in', lo=120, hi=3000, fi=.8, fo=.2, env=[(0, -8), (1, 0)]); ping(630, -9, .85)
# ------------------------------------------------ S17 you fire first
cue(320876, 662, -14, 13.1, .3, lo=200); shot(670, 3, big=True); thud(670, -6, .9)
# ------------------------------------------------ S18 100 days, 500 hits
thud(706, -5, 1.15); sub(706, -8, 1, .8, 'fx'); slam(706)
for k in range(15): tick(730 + round(k * 18 / 14), -11 + .4 * k, k, 1.0 + .02 * k, pan=.15 * (-1) ** k)   # the counter rolls f730-748
thud(752, -4, 1.0); slam(752)
# ------------------------------------------------ S19 an exploding bullet
cue(789222, 833, -6, 0, 1.3, at='end', sp=2.2, lo=150, fi=.3, fo=.02, bus='hero')        # slow-motion fly-by, lands on impact
cue(855248, 806, -14, 0, .08, sp=1.6, lo=300, fi=.01, fo=.05)
cue(457528, 833, 2, 0, 2.2, at=1.28, bus='hero', lo=60, fo=.8); cue(167080, 833.5, -4, 0, .8, bus='hero', lo=100); sub(833, -2, 3, 1.8)
cue(49513, 833, -4, .125, 1.0, bus='hero', lo=300, fo=.5, tau=.25)
cue(171255, 861, -14, 0, 1.1, at='end', lo=300, fi=.5, fo=.02, sp=.8, bus='wh')          # rush into the white-out
thud(853, -6, .8); sub(853, -6, 2, 1.0); cue(349504, 853, -14, 0, 3.0, at='in', sp=.62, lo=900, hi=5000, fi=.08, fo=1.4)
# ------------------------------------------------ S20 you wake up the day the war ends
heart(868, -12, 0); heart(892, -13, 1); heart(916, -14, 2)
cue(519438, 870, -15, 0, 2.0, at='in', lo=200, hi=3500, sp=1.2, fo=.6)
for k, f in enumerate((893, 897, 901, 905, 909)): cue((181773, 272028, 342541, 181773, 272028)[k], f, -7 - .4 * k, sp=(1.0, 1.1, .95, 1.15, 1.05)[k], lo=400, fo=.08, pan=(-.3, .3, -.2, .3, -.1)[k])
thud(913, -6, .85); slam(913, -8)
# ------------------------------------------------ S21 You are Simo Häyhä; S22 deadliest sniper in history
cue(171255, 930, -12, 0, 1.0, at='in', lo=300, fi=.05, fo=.6, sp=.9, bus='wh')
thud(952, -4, 1.0); sub(952, -6, 2, 1.2); slam(952)
thud(993, -3.5, .9); sub(993, -5, 3, 1.5); slam(993)
# ------------------------------------------------ space + whooshes + master (blister template)
WTRIM = {574: -12, 67: -4, 145: -3, 341: -3, 448: -3, 474: -4, 605: -4, 617: -3, 655: -3, 697: -3, 885: -3}                     # key glints win over their own camera whoosh
exec(open('snowsniper/audio/whoosh_engine.py', encoding='utf8').read())


def wetsend(x, i, g, lo, hi):
    h = safe(rd(P(i))); k = int(np.argmax(abs(h).sum(1))); h = h[k + int(.004 * SR):k + int(1.2 * SR)].copy(); h *= np.linspace(1, 0, len(h))[:, None] ** 2
    y = np.stack([fftconvolve(x[:, c], h[:, c])[:NS] for c in (0, 1)], 1); y = flt(flt(y, 'high', lo), 'low', hi); return y * rms(x) / (rms(y) + 1e-12) * db(g)


gate = lambda a, b: np.interp(FR, a, b)[:, None]; dry = B['fx'] + B['hero']
INS = gate([1, 860, 866, 924, 930, 1053], [0, 0, 1, 1, 0, 0]); OUTS = 1 - INS
sp_ = wetsend(dry * OUTS, 797840, -13, 200, 7000) + wetsend(dry * INS, 465296, -10, 150, 3000)
def carve(x, d, lo=900, hi=5000): b = flt(x, 'band', [lo, hi]); return x - b * (1 - db(-d * act))[:, None]
E = 1.0
K = dict(fx=float(os.environ.get('K_FX', -4.5)), wh=float(os.environ.get('K_WH', -3.5)), hero=float(os.environ.get('K_HERO', -3.0)),
         mu=float(os.environ.get('K_MU', 6)), amb=float(os.environ.get('K_AMB', 0)))
LOWOK = gate([1, 74, 76, 96, 98, 134, 136, 151, 153, 689, 691, 792, 794, 1053], [0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 0, 0])   # whoosh LOW layer only on the launch, the reverse fly-through and the S18 crane
wh_ = B['wh'] * LOWOK + flt(B['wh'], 'high', 110) * (1 - LOWOK)
WH_POST = lambda W: carve(W * LOWOK + flt(W, 'high', 110) * (1 - LOWOK), 14, 600, 5000) * db(-3 * act)[:, None]   # vest recipe: HP 110 + deep voice-band carve
st = dict(fx=carve(B['fx'], np.where(FR < 137, 4.0, 10.0)) * db(-1.5 * act)[:, None] * db(K['fx']), whoosh=carve(wh_, 14, 600, 5000) * db(-3 * act)[:, None] * db(K['wh']),
          hero=carve(B['hero'], 3) * db(K['hero']), space=carve(sp_, 9, 400, 5000), amb=B['amb'] * db(3 - 6 * act)[:, None] * db(K['amb']),
          music=mu * db(K['mu']))
WH_FINISH()
mix = vo + sum(st.values()); side = (mix[:, 0] - mix[:, 1]) / 2; mid = mix.mean(1); side = flt(side, 'high', 150); mix = flt(np.c_[mid + side, mid - side], 'high', 32)


def lufs(x):
    o = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode().split('Summary')[-1]
    g = lambda k: float(o.split(k)[1].split()[0]); return g('I:'), g('LRA:'), g('Peak:')


def limit(x, c):
    u = np.max(abs(resample_poly(x, 4, 1, axis=0)), 1).reshape(-1, 4).max(1); g = np.minimum(1, c / (u + 1e-12)); n = int(.004 * SR)
    g = uniform_filter1d(minimum_filter1d(g, 2 * n + 1), n); return x * g[:, None], g


g = 1.
for _ in range(7):
    y, gr = limit(mix * g, db(-2.6)); I, L, Pk = lufs(y)
    if abs(I + 14.8) < .06: break
    g *= db(-14.8 - I)
wr = lambda p, z: subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'pcm_s24le', p],
                                 input=z.astype(np.float32).tobytes(), check=True)
wr(OUT, y)
if len(sys.argv) > 2:
    os.makedirs(sys.argv[2], exist_ok=True); wr(sys.argv[2] + '/voice.wav', vo * g); [wr(f'{sys.argv[2]}/{k}.wav', v * g) for k, v in st.items()]
    json.dump(sorted(LOG), open(sys.argv[2] + '/cues.json', 'w')); json.dump(sorted(USED), open(sys.argv[2] + '/used.json', 'w'))
ph = lambda z: flt(z.mean(1), 'band', [300, 7000]); a = act > .9; vr = rms(ph(vo)[a])
print(f'LUFS {I:.1f} LRA {L:.1f} TP {Pk:.1f} | limiter max {20 * math.log10(gr.min()):.1f} dB, active {100 * (gr < .94).mean():.1f} % | {len(LOG)} cues, {len(USED)} recordings')
for n, z in st.items():
    w = ph(z); q = ste(w)
    print(f'{n:7s} phone band re voice: speaking {20 * np.log10(rms(w[a]) / vr):6.1f}  gaps {20 * np.log10(rms(w[act < .1]) / vr):6.1f}  loudest {20 * np.log10(q.max() / vr):6.1f} at f{int(q.argmax() / SR * 30 + 1)}')
