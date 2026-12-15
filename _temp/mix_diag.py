# mix_v3.py : full sound design for the veins reel (v3 picture). Voice = locked take, untouched.
# Sources: ElevenLabs SFX (veins/audio/sfx_el), CC0 Freesound (assets/splinter/sfx), Mixkit (assets/sniper/sfx),
# music: leberch "Mystery" 626023 (Pixabay licence), time-stretched to exactly 15 bars so the loop is seamless.
# Writes veins/audio/veins_mix_v3.wav (+ stems) and prints loudness.
import numpy as np, soundfile as sf, subprocess, json, re, os, math
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
from scipy.ndimage import uniform_filter1d, maximum_filter1d, minimum_filter1d
SR = 48000; NF = 1076; NS = int(round(NF / 30 * SR)); RT = "D:/3d shorts/veins/"; rg = np.random.default_rng(5)
EL = RT + "audio/sfx_el/"; FS = "D:/3d shorts/assets/splinter/sfx/"; MK = "D:/3d shorts/assets/sniper/sfx/"
MUSIC = "D:/3d shorts/assets/derinkuyu/audio/leberch-mystery-626023.mp3"
T = lambda f: (f - 1) / 30.; S = lambda f: int(round(T(f) * SR))
def dec(p, sp=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
_c = {}
def L(name):
    if name not in _c:
        if name.startswith("fs"): p = FS + f"fs_{name[2:]}.mp3"
        elif name.startswith("mk"): p = MK + f"mk_{name[2:]}.wav"
        else: p = EL + name + ".wav"
        _c[name] = dec(p)
    return _c[name]
def filt(x, f, kind, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x, axis=0)
def nrm(x): return x / (np.abs(x).max() + 1e-9)
def cut(x, t0, d, fi=.003, fo=.05):
    y = x[int(max(0, t0) * SR):int((t0 + d) * SR)].copy(); n = len(y)
    k, m = max(1, int(fi * SR)), max(1, min(n // 2, int(fo * SR))); y[:k] *= np.linspace(0, 1, k)[:, None]; y[-m:] *= (np.linspace(1, 0, m) ** 1.5)[:, None]; return y
def speed(x, sp):                      # sp < 1: slower + deeper
    n = len(x); idx = np.arange(int(n / sp)) * sp; return np.stack([np.interp(idx, np.arange(n), x[:, c]) for c in range(2)], -1)
def peak_t(x):
    e = uniform_filter1d(np.abs(x).mean(1), int(.01 * SR)); return np.argmax(e) / SR
def onset_t(x, th=-12):
    e = uniform_filter1d(np.abs(x).mean(1), int(.005 * SR)); return np.argmax(20 * np.log10(e / e.max() + 1e-9) > th) / SR

BUS = {k: np.zeros((NS + SR * 4, 2)) for k in ("sfx", "amb", "hit", "wh", "hk")}
LOG = []
def put(bus, f, x, db, pan=0., at=0.):
    """x lands so that its time `at` (s) hits frame f"""
    x = nrm(x) * 10 ** (db / 20); i = S(f) - int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(BUS[bus]) - i)
    gl, gr = math.cos((pan + 1) * math.pi / 4) * 1.414, math.sin((pan + 1) * math.pi / 4) * 1.414
    BUS[bus][i:i + n, 0] += x[:n, 0] * gl; BUS[bus][i:i + n, 1] += x[:n, 1] * gr
    LOG.append((f, bus, db))
def P(f, name, db, pan=0., align="onset", t0=0., d=None, sp=1., hi=None, lo=None, rev=False, bus="sfx"):
    x = L(name); x = x[int(t0 * SR):] if d is None else cut(x, t0, d)
    if sp != 1.: x = speed(x, sp)
    if lo: x = filt(x, lo, "high")
    if hi: x = filt(x, hi, "low")
    if rev: x = x[::-1].copy()
    at = onset_t(x) if align == "onset" else peak_t(x) if align == "peak" else 0. if align == "start" else float(align)
    put(bus, f, x, db, pan, at)

# ---------------------------------------------------------------- hits (sub drop + phone-speaker harmonic layer)
def hit(f, db, sub_sp=1.):
    x = cut(L("fs856174"), 0., 1.6, fo=.6)
    if sub_sp != 1.: x = speed(x, sub_sp)
    x = filt(x, 140, "low")
    h = filt(np.tanh(nrm(x) * 4.), [110, 480], "band")
    put("hit", f, nrm(x) * .8 + nrm(h) * .35, db, 0., onset_t(x))

# ---------------------------------------------------------------- S01 hook
# The hook has its own bus ("hk", only a light speech-band carve) so it reads on a phone speaker.
def thump(f, db, sp=1.):                       # heartbeat you can hear on a phone: real beat + saturated 120-700 Hz body
    x = cut(L("fs323714"), .03, .32)
    if sp != 1.: x = speed(x, sp)
    lo_ = filt(x, 600, "low"); body = filt(np.tanh(nrm(lo_) * 6.), [160, 1000], "band")
    put("hk", f, nrm(lo_) * .3 + nrm(body) * .8, db, 0., onset_t(x))
def impact(f, db):                             # phone-audible impact: sub + driven body + short crack on top
    x = cut(L("fs856174"), 0., 1.6, fo=.6); sub = filt(x, 140, "low")
    body = filt(np.tanh(nrm(sub) * 8.), [150, 1400], "band")
    put("hk", f, nrm(sub) * .3 + nrm(body) * .85, db, 0., onset_t(x))
hit(1, -14); impact(1, -4)                                                       # cold-open slam on frame 1
P(1, "latex_snap", -4, align="onset", hi=9000, bus="hk")                        # tourniquet snaps tight
P(1, "glove_rustle", -18, align="start", sp=1.2, bus="hk", pan=-.3)
P(1, "inside_flow", -24, t0=0., d=3.2, bus="amb")
_r = speed(L("whoosh_deep"), .5)[::-1].copy(); _r = filt(filt(_r, 9000, "low"), 220, "high")      # riser: slowed reversed whoosh, ends on the puncture
put("hk", 48.6, _r * np.linspace(.35, 1, len(_r))[:, None], -6, 0., len(_r) / SR - .01)
P(20, "fs876909", -13, sp=.8, hi=4000, align="start", bus="hk")                # bevel presses: the wall stretches
P(33, "skin_creak", -12, sp=.85, align="start", bus="hk")                       # tenting under the needle
for _b, _d in ((6, -8), (21, -7), (32, -6), (40, -5), (45.5, -4)):           # heartbeat speeds up into the puncture
    thump(_b, _d)
P(46, "needle_pop", -14, rev=True, align="peak", hi=7000, bus="hk")            # suck-in right before the pop
P(49, "needle_pop", -1, align="onset", bus="hk"); P(49, "wet_tear", -7, align="onset", d=.45, bus="hk")
P(49, "fs649982", -10, align="onset", hi=6000, bus="hk"); hit(49, -8); impact(49, -1)
P(49.5, "whoosh_fast", -12, align="start", pan=.3, bus="hk", hi=12000)         # air shoves out with the needle
P(52, "glass_note", -24, sp=.5, align="onset", hi=3000, bus="hk")              # low ring after the hit
P(58, "fs546279", -11, align="onset", hi=5000, bus="hk")                        # first red bead squeezes out
for _b, _d in ((62, -6), (77, -7)): thump(_b, _d, .95)                        # heart keeps pounding after
P(66, "ooze", -16, t0=0., d=1.0, align="start", bus="hk")
# ---------------------------------------------------------------- S02
P(97, "iris_open", -20, rev=True, align="peak")                       # window shuts
TICK0 = max(0., onset_t(L('mk2857')) - .002)
for q in range(93, 682, 15):                                          # the two-minute clock
    if 496 < q < 519: continue
    fast = q >= 399
    P(q, "mk2857", -31 + (4 if fast else 0) + (2 if q > 600 else 0), align="onset", d=.07, t0=TICK0, lo=900)
    if fast: P(q + 7, "mk2857", -34, align="onset", d=.07, t0=TICK0, lo=1200, sp=1.12)
P(109, "whoosh_deep", -24, sp=.7, align="peak", hi=1800)              # flush on "decide"
P(124, "ooze", -19, t0=2.0, d=2.0, align="start"); P(130, "fs856174", -21, hi=200, align="onset"); P(143, "fs734835", -17, align="peak", hi=3500)
P(152, "tape_rewind", -13, align="start", hi=7000); hit(152, -14, 1.2)
# ---------------------------------------------------------------- S03
P(166, "fs876909", -25, sp=.9, align="start", hi=3000); P(177, "latex_snap", -11, align="peak", hi=7000)
P(205, "fs876909", -23, sp=.6, align="start", hi=2500)                # pressure ring running down the vein
P(228, "iris_open", -18, align="peak"); P(234, "whoosh_in", -16, align="peak")
BEATS = [224] + [246 + 22 * k for k in range(9)] + [709 + 22 * k for k in range(2)] + [720 + 20 * k for k in range(4)]
for b in [b for b in BEATS if b < 740]:                            # the rewind undoes the bleed: heart stops pounding
    P(b, "fs323714", -10 if b < 500 else -8, t0=.03, d=.32, hi=600, align="onset")
    if b >= 246: P(b + 1, "blood_squirt", -17 if b < 500 else -14, align="peak", pan=rg.uniform(-.2, .2))
P(246, "blood_squirt", -7, align="peak"); P(246, "fs649982", -14, align="onset", hi=3500)
# ---------------------------------------------------------------- S04
P(266, "needle_out", -11, align="onset", hi=4500, d=.55); P(273, "fs792463", -20, align="onset", hi=3000)
P(306, "ooze", -15, t0=0., d=2.2, align="start"); P(307, "fs842164", -18, align="onset")
# ---------------------------------------------------------------- S05
P(337, "ooze", -16, t0=.5, d=3.5, align="start"); P(352, "fs575333", -22, t0=8.3, d=1.2, align="start", hi=2500)
P(386, "whoosh_fast", -24, rev=True, align="peak", hi=5000)                    # suck back before the crash push
hit(399, -8)
# ---------------------------------------------------------------- S06
for k in range(11):
    q = 426 + k * 4 + rg.integers(0, 3)
    P(q, "fs882366", -27 + rg.uniform(-3, 2), sp=rg.uniform(1.3, 1.8), align="onset", pan=rg.uniform(-.5, .5))
P(436, "fs568984", -17, t0=5.765, d=.3, align="onset", lo=500)
P(494, "fibrin_weave", -11, align="peak")
P(496, "clot_seal", -6, align="onset"); hit(496, -16, .8)
# ---------------------------------------------------------------- S07
P(526, "glove_rustle", -14, align="start"); P(542, "cotton_press", -10, align="peak")
P(540, "iris_open", -19, rev=True, align="peak"); P(550, "glove_rustle", -18, align="start", sp=1.1)
P(576, "fs501015", -18, align="onset", hi=3500)                       # anticipation creak
P(580, "skin_creak", -10, align="start", sp=.8); P(583, "fs536187", -16, align="onset", hi=4000)
P(596, "fs412919", -18, t0=1.82, d=.5, align="onset", hi=2000)         # forearm lands on the cotton
# ---------------------------------------------------------------- crook dive + pinch (camera through the skin at 601-606, squeeze 607-613.5)
P(604, "whoosh_in", -11, align="peak", hi=7000, bus="wh"); P(604, "whoosh_deep", -12, sp=.7, align="peak", hi=450, bus="wh"); hit(606, -18, .8)          # dive through the skin, thump on arrival inside
P(605.5, "fs649982", -21, align="onset", hi=1500)                           # wet entry
P(607, "skin_creak", -17, align="start", sp=.7, hi=1800)                    # the crook closes: strain
P(610, "fs412919", -19, t0=1.82, d=.5, align="onset", hi=1200)              # the clot is squashed
hit(613.5, -14); P(613.5, "fs876909", -22, sp=.7, align="start", hi=1600)    # slam lands on "Cotton"
# ---------------------------------------------------------------- S08
P(636, "skin_creak", -15, rev=True, align="peak")
P(652, "shimmer", -15, align="peak")                                  # "later": the light sweeps (time passes)
P(670, "fs876909", -21, sp=.75, align="start", hi=2500)               # the seal strains
P(681, "wet_tear", -3, align="peak"); hit(681, -7); P(683, "fs515620", -14, align="onset", hi=3000)
P(705, "ooze", -12, t0=0., d=1.15, align="start")          # stops on the rewind (740)
# ---------------------------------------------------------------- S09
P(740, "tape_rewind", -14, align="start", d=.55, sp=.6, hi=6000)
P(774, "skin_creak", -25, align="start", d=.6)
P(790, "glove_rustle", -21, align="start")
P(808.5, "cotton_press", -9, align="peak"); P(809, "fs412919", -19, t0=1.82, d=.4, align="onset", hi=1800)
P(826, "chime", -14, align="onset")
# ---------------------------------------------------------------- S10
P(838, "iris_open", -17, align="peak"); P(850, "whoosh_in", -15, align="peak")
P(853, "gulp", -10, align="peak"); P(866, "gulp", -21, align="peak", sp=.85, pan=.3)
P(884, "iris_open", -20, rev=True, align="peak")
# ---------------------------------------------------------------- S11: four rising notes (C, D, E, G)
for q, semi in ((891, 0), (910, 2), (931, 4), (950, 7)):
    P(q + 2, "glass_note", -14 + semi * .15, sp=.5 * 2 ** (semi / 12), align="onset", lo=150, hi=2500)
for q in (905, 925, 945): P(q, "shimmer", -30, align="peak", sp=1.3)
# ---------------------------------------------------------------- S12
P(974, "tape_rewind", -15, d=.35, align="start", sp=1.2)
P(1012, "shimmer", -11, align="peak")                                  # skin turns to eggshell
P(1026, "robin_song", -17, t0=.3, d=5.2, align="start")                # real-sounding robin from the nest reveal
P(1061, "whoosh_in", -15, align="peak"); P(1061, "egg_crack", -8, align="onset")
P(1075, "whoosh_deep", -14, rev=True, align=None or "peak")            # swells into the loop point (frame 1 hit lands on the loop)

# ---------------------------------------------------------------- camera whooshes from the measured camera speed
CAM = np.array([r[1] for r in json.load(open(RT + "render_v3/plan.json"))["cam"]])
for _f in (1014, 1060): CAM[_f - 1] = CAM[_f]          # camera-space switch frames are not real motion
SKIP = [(48, 53), (150, 161), (598, 616), (680, 687), (738, 760), (972, 985), (1049, 1076)]
segs, on = [], False
for i, v in enumerate(CAM):
    f = i + 1
    if v > 15 and not on: a, on = f, True
    if (v <= 15 or f == NF) and on:
        b = f - 1; pk = a + int(np.argmax(CAM[a - 1:b])); segs.append((a, b, CAM[a - 1:b].max(), pk)); on = False
import soundfile as _sf
_vo = _sf.read(RT + "veins_vo_LOCKED.wav")[0]; _vo = _vo if _vo.ndim == 1 else _vo[:, 0]
_ve = uniform_filter1d(np.abs(_vo), int(.08 * SR))
VOICE_ON = lambda f: _ve[min(len(_ve) - 1, S(f))] > .06 * _ve.max()
WH = {"short": ["whoosh_fast", "mk2604", "mk2607"], "long": ["whoosh_deep", "fs877977", "fs523978"]}
for k, (a, b, m, pk) in enumerate(segs):
    if b - a < 2 or any(x <= pk <= y for x, y in SKIP): continue
    dur = (b - a + 1) / 30.
    src = WH["short" if dur < .55 else "long"][k % 3]
    x = L(src); act = max(.2, (uniform_filter1d(np.abs(x).mean(1), int(.01 * SR)) > np.abs(x).mean(1).max() * .08).sum() / SR)
    sp = float(np.clip(act / max(dur, .25), .7, 1.4))
    db = float(np.clip(-13 + 6 * math.log10(max(m, 15) / 15.), -13, -6)) - (2. if VOICE_ON(pk) else 0.)
    P(pk, src, db, sp=sp, align="peak", pan=(.25 if k % 2 else -.25), bus="wh", hi=14000)
    if dur >= .4:                                       # felt body under the voice: slowed deep whoosh, lows only
        P(pk, "whoosh_deep", db - 4, sp=.75, align="peak", bus="wh", hi=450)

for _k, _f in enumerate((892, 911, 932, 951)):         # S11 step-pushes into the bruise: short air whooshes
    P(_f, WH["short"][_k % 3], -15, sp=1.3, align="peak", pan=(.2 if _k % 2 else -.2), bus="wh", hi=14000)
# ---------------------------------------------------------------- inside-the-arm bed (low flow) where the camera is in the window
INSIDE = [(18, 92), (226, 534), (605, 746), (838, 886)]
ins = np.zeros(NS)
for a, b in INSIDE: ins[S(a):S(b)] = 1.
ins = uniform_filter1d(ins, int(.35 * SR))
flow = L("inside_flow"); reps = int(np.ceil(NS / len(flow))) + 1
fl = np.concatenate([flow] * reps)[:NS]; fl = filt(fl, 900, "low") * 10 ** (-27 / 20) / (np.abs(flow).max() + 1e-9)
quiet = np.ones(NS); quiet[S(500):S(519)] = .25; quiet = uniform_filter1d(quiet, int(.15 * SR))
BUS["amb"][:NS] += fl * (ins * quiet)[:, None]

# ---------------------------------------------------------------- music: 15 bars exactly, starts on a downbeat
TEMPO_R = 0.5805 / (NS / SR / 60.)                       # original beat / target beat (60 beats = 15 bars)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MUSIC, "-af", f"atempo={TEMPO_R:.5f}", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
mu = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
O = int(5.317 / TEMPO_R * SR) - int(.012 * SR)
mus = mu[O:O + NS].copy()
lpm = sosfiltfilt(butter(2, 1100, "low", fs=SR, output="sos"), mus, axis=0)
insm = ins.copy(); insm[:S(96)] = 0.; insm = uniform_filter1d(insm, int(.2 * SR))   # hook keeps full-range music
mus = mus * (1 - .7 * insm)[:, None] + lpm * (.7 * insm)[:, None]           # inside the arm the music is muffled (POV)
def dip(a, b, g, ra=.03):
    x = np.ones(NS); x[S(a):S(b)] = g; return uniform_filter1d(x, max(1, int(ra * SR)))
auto = dip(1, 37, 1.9, .05) * dip(37, 49, .0, .06) * dip(49, 92, 1.6, .02) * dip(152, 164, .08) * dip(395, 399, .35, .02) * dip(399, 496, 1.18, .2) * dip(500, 519, .06, .25) * dip(681, 696, .0, .02) \
       * dip(696, 740, .8, .3) * dip(809, 1076, 1.12, .4)
mus = mus * auto[:, None]
rv = mu[O + S(152):O + S(164)][::-1] * .5                                 # the rewind plays the music backwards for 0.4 s
mus[S(152):S(164)] += rv[:S(164) - S(152)] * np.hanning(len(rv[:S(164) - S(152)]))[:, None]
fo = np.ones(NS); fo[-int(.25 * SR):] = np.linspace(1, .6, int(.25 * SR)); mus *= fo[:, None]

# ---------------------------------------------------------------- voice, ducking, master
vo, s0 = sf.read(RT + "veins_vo_LOCKED.wav"); assert s0 == SR
vo = vo if vo.ndim == 1 else vo[:, 0]; vo = np.pad(vo, (0, max(0, NS - len(vo))))[:NS]
rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
ve = np.sqrt(uniform_filter1d(vo ** 2, int(.03 * SR))); act = uniform_filter1d(maximum_filter1d((ve > .04 * ve.max()).astype(float), int(.12 * SR)), int(.1 * SR))
vr = rms(vo[act > .9])
mus *= vr * 10 ** (-10.5 / 20) / rms(mus)
hiM = sosfiltfilt(butter(2, 600, "high", fs=SR, output="sos"), mus, axis=0)
mus = mus - hiM * (1 - 10 ** (-9 * act / 20))[:, None] - (mus - hiM) * (1 - 10 ** (-3.5 * act / 20))[:, None]   # split-band duck
bed = BUS["amb"][:NS]
midb = sosfiltfilt(butter(2, [700, 5000], "band", fs=SR, output="sos"), bed, axis=0); bed = bed - midb * (1 - 10 ** (-7 / 20)) * act[:, None]
sfx = BUS["sfx"][:NS] + BUS["hit"][:NS] + bed
sfx *= vr / .1 * .75
mid = sosfiltfilt(butter(2, [900, 4500], "band", fs=SR, output="sos"), sfx, axis=0); sfx = sfx - mid * (1 - 10 ** (-5 / 20)) * act[:, None]
wh = BUS["wh"][:NS] * vr / .1 * .75                     # camera whooshes: own bus, only a gentle speech-band carve
wmid = sosfiltfilt(butter(2, [1200, 4000], "band", fs=SR, output="sos"), wh, axis=0); wh = wh - wmid * (1 - 10 ** (-4 / 20)) * act[:, None]
hk = BUS["hk"][:NS] * vr / .1 * .75 * 10 ** (-8 / 20)     # hook bus trim: hook SFX ~1 dB under the voice
hmid = sosfiltfilt(butter(2, [1500, 4000], "band", fs=SR, output="sos"), hk, axis=0); hk = hk - hmid * (1 - 10 ** (-3 / 20)) * act[:, None]
sfx = sfx + wh + hk
def limit(x, c):
    g = np.minimum(1, c / np.maximum(np.abs(resample_poly(x, 4, 1, axis=0)).reshape(-1, 4, 2).max((1, 2)), 1e-9))
    w = int(.004 * SR); g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w); return x * g[:, None]
def meas(p):
    s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[-1]
    return [float(re.search(k + r":\s+(-?[\d.]+)", s).group(1)) for k in ("I", "LRA", "Peak")]
os.makedirs(RT + "audio", exist_ok=True); tmp = "D:/3d shorts/_temp/veins_mix_raw.wav"; out = "D:/3d shorts/_temp/diag_mix.wav"
m = vo[:, None] + mus + sfx
k = int(.004 * SR); fi = np.ones(NS); fi[:k] = np.linspace(0, 1, k); fi[-k:] = np.linspace(1, 0, k); m *= fi[:, None]
g = 1.
for _ in range(5):
    y = limit(m * g, 10 ** (-1.6 / 20)); sf.write(tmp, y, SR, subtype="PCM_24"); I, LRA, TP = meas(tmp); g *= 10 ** ((-14.5 - I) / 20)
    if abs(I + 14.5) < .1: break
sf.write(out, y, SR, subtype="PCM_24")
for nm in ("sfx","hit","amb","wh","hk"):
    sf.write(f"D:/3d shorts/_temp/bus_{nm}.wav", BUS[nm][:S(100)] * vr / .1 * .75 * g, SR, subtype="FLOAT")
sf.write("D:/3d shorts/_temp/bus_mus.wav", mus[:S(100)] * g, SR, subtype="FLOAT")
sf.write("D:/3d shorts/_temp/bus_vo.wav", vo[:S(100)] * g, SR, subtype="FLOAT")

for nm, x in (("vo", vo[:, None] * np.ones(2) * g), ("music", mus * g), ("sfx", sfx * g)): sf.write(f"D:/3d shorts/_temp/diag_stem_{nm}.wav", x, SR, subtype="PCM_24")
print("LUFS", I, "LRA", LRA, "TP", TP, "| levels dB: voice", round(20 * np.log10(vr), 1), "music", round(20 * np.log10(rms(mus)), 1), "sfx", round(20 * np.log10(rms(sfx)), 1), "| cues", len(LOG), "whoosh segs", len(segs))
