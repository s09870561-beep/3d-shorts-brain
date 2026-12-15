"""Derinkuyu sound design v2. Frame-locked cues (t = (frame-1)/30) aligned on each sound's transient.
New in v2: location acoustics (cave convolution reverb underground / short open-air slap on the surface), phone-safe
harmonic layer on low impacts, riser into "85 M" + sting on "Derinkuyu", rotating pickaxe variants, source fixes
(crowd through stone, deep well water, arrow-into-dirt, distant raiders), layered whooshes, extra foley.
Usage: python audio_mix2.py <music_file> <music_offset_s> <out_name>"""
import subprocess, json, os, sys
import numpy as np

SR = 48000; DUR = 2088 / 30 + 0.5; N = int(DUR * SR)
A = r"D:\3d shorts\assets\derinkuyu\audio"; S = A + r"\sfx"; OUT = r"D:\3d shorts\derinkuyu\audio"; os.makedirs(OUT, exist_ok=True)
MUSIC, MOFF, NAME = sys.argv[1], float(sys.argv[2]), sys.argv[3]
rng = np.random.default_rng(7)
T = lambda f: (f - 1) / 30.0

# --------------------------------------------------------------------------- io + dsp helpers
_cache = {}
def load(name, mono=False, af=None):
    key = (name, mono, af)
    if key in _cache: return _cache[key]
    path = name if os.path.isabs(name) else os.path.join(S, name)
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", "1" if mono else "2", "-ar", str(SR), "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    x = x if mono else x.reshape(-1, 2); _cache[key] = x; return x
def onsets(x, thr=0.35, gap=0.12):
    m = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); pk = m.max(); hop = int(0.005 * SR)
    env = np.array([m[i:i + hop].max() for i in range(0, len(m) - hop, hop)]); out, last = [], -1e9
    for i, v in enumerate(env):
        if v > thr * pk and i * hop - last > gap * SR: out.append(i * hop); last = i * hop
    return out
db = lambda x: 10 ** (x / 20)
def norm_peak(x, target=-1.0): return x * db(target) / (np.abs(x).max() + 1e-9)
def norm_rms(x, target=-30.0): return x * db(target) / (np.sqrt(np.mean(x ** 2)) + 1e-9)
def stereo(x): return np.stack([x, x], 1) if x.ndim == 1 else x
def speed(x, r):
    if abs(r - 1) < 1e-3: return x
    idx = np.arange(0, len(x) - 1, r)
    return np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], 1).astype(np.float32)
def fades(x, fi=0.005, fo=0.05):
    x = x.copy(); a, b = min(len(x), int(fi * SR)), min(len(x), int(fo * SR))
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x
def pan(x, p):
    l, r = np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4); return x * np.array([l, r]) * 1.414
def onepole(x, fc, hp=False):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); acc = np.zeros(x.shape[1], np.float32)
    # vectorised in blocks via lfilter-free recursion (block size 1; arrays are short where this is used)
    for i in range(len(x)): acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return x - y if hp else y
def phone_layer(x, amount_db=-4.0):
    """odd harmonics of the low end so booms survive tiny phone speakers"""
    sat = np.tanh(9.0 * x / (np.abs(x).max() + 1e-9)).astype(np.float32)
    sat = sat - np.convolve(sat[:, 0], np.ones(160) / 160, "same")[:, None]          # crude high-pass (~300 Hz)
    return x + norm_peak(sat, -1) * (np.abs(x).max() + 1e-9) * db(amount_db)

# --------------------------------------------------------------------------- buses + location acoustics
BUS = {k: np.zeros((N, 2), np.float32) for k in ("cave", "surf", "dry", "amb_cave", "amb_surf")}
SURFACE = [(1, 48), (862, 935), (1095, 1200), (1846, 1912)]          # frames where the action is above ground
def where(frame): return "surf" if any(a <= frame <= b for a, b in SURFACE) else "cave"
def place(bus, x, t, align=0.0):
    s = int((t - align) * SR); x = stereo(x); a, b = max(0, s), min(N, s + len(x))
    if b > a: BUS[bus][a:b] += x[a - s:b - s]
def hit(name, frame, gain_db=-6.0, which=0, rate=1.0, p=0.0, length=None, bus=None, thr=0.35, af=None, phone=False):
    x = speed(load(name, af=af), rate); ons = onsets(x, thr); st = ons[min(which, len(ons) - 1)] if ons else 0
    pre = int(0.02 * SR); s0 = max(0, st - pre); seg = x[s0:s0 + int((length or 3.0) * SR)]
    seg = norm_peak(seg) * db(gain_db)
    if phone: seg = phone_layer(seg, -2.0)
    seg = fades(seg, 0.004, min(0.25, (length or 3.0) * 0.3))
    place(bus or where(frame), pan(seg, p), T(frame), align=(st - s0) / SR)
def bed(name, f0, f1, gain_db=-34.0, fi=0.6, fo=0.8, offset=0.0, rate=1.0, bus=None, af=None):
    x = speed(load(name, af=af), rate); L = int((T(f1) - T(f0)) * SR)
    s = int(offset * SR) % max(1, len(x) - 1); xf = int(0.08 * SR); seg = x[s:].copy()
    while len(seg) < L:                                   # equal-power crossfade at every loop seam
        r_ = np.linspace(0, 1, xf)[:, None]; seg[-xf:] = seg[-xf:] * np.cos(r_ * np.pi / 2) + x[:xf] * np.sin(r_ * np.pi / 2); seg = np.concatenate([seg, x[xf:]])
    seg = seg[:L]
    place(bus or ("amb_" + where(f0)), fades(norm_rms(seg, gain_db), fi, fo), T(f0))

def ir(rt60, pre_ms, damp_hz, early, seed, length=None):
    """stereo impulse response: early reflections + exponentially decaying, darkening noise tail"""
    r = np.random.default_rng(seed); L = int((length or rt60 * 1.1) * SR); t = np.arange(L) / SR
    out = np.zeros((L, 2), np.float32); pre = int(pre_ms / 1000 * SR)
    common = r.standard_normal(L).astype(np.float32)
    for c in range(2):
        tail = (0.65 * common + 0.76 * r.standard_normal(L).astype(np.float32)) * np.exp(-6.91 * t / rt60)
        out[:, c] = tail
        for d_ms, g in early: out[int(d_ms / 1000 * SR) + c * 37, c] += g
    out = onepole(out, damp_hz); out = np.roll(out, pre, 0); out[:pre] = 0
    return out / np.sqrt(np.sum(out ** 2))
def convolve(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], n) * np.fft.rfft(h[:, c], n), n)[:len(x)] for c in range(2)], 1).astype(np.float32)
IR_CAVE = ir(1.7, 18, 2600, [(11, .55), (19, .42), (31, .35), (47, .25), (66, .18)], 1)
IR_SURF = ir(0.35, 8, 5000, [(23, .25), (58, .12)], 2, length=0.5)

# --------------------------------------------------------------------------- generated sounds
def whoosh(frame, length=0.9, gain=-14.0, up=True, p=0.0):
    n = int(length * SR); w = rng.standard_normal((n, 1)).astype(np.float32)
    t = np.linspace(0, 1, n); env = (np.sin(np.pi * t) ** 1.5)[:, None]
    lo = onepole(w, 450); hi = w - onepole(w, 2200)                     # two bands crossfaded = sweep
    mixw = (t if up else 1 - t)[:, None]; y = (lo * (1 - mixw) + hi * mixw * 0.6) * env
    y = norm_peak(stereo(y[:, 0])) * db(gain); place("dry", pan(y, p), T(frame), align=length * 0.55)
    hit(ARROW, frame, gain - 3, rate=0.45, p=p, length=min(2.0, length * 1.6), bus="dry")     # real air layer
def riser(f_end, length=1.6, gain=-12.0):
    n = int(length * SR); t = np.linspace(0, 1, n)
    noise = rng.standard_normal((n, 1)).astype(np.float32); band = noise - onepole(noise, 300 + 4000 * t.mean())
    tone = np.sin(2 * np.pi * np.cumsum(60 + 180 * t ** 2) / SR)[:, None].astype(np.float32)
    y = (band * 0.6 + tone) * (t ** 2.2)[:, None]; y = fades(norm_peak(stereo(y[:, 0])) * db(gain), 0.05, 0.01)
    place("dry", y, T(f_end) - length)
def rumble(f0, f1, gain=-30.0):
    n = int((T(f1) - T(f0)) * SR); w = rng.standard_normal((n, 1)).astype(np.float32)
    y = onepole(w, 90); t = np.arange(n) / SR; y[:, 0] += 0.25 * np.sin(2 * np.pi * 41 * t) * y.std() * 4
    y = phone_layer(stereo(y[:, 0]), -14); place("amb_cave", fades(norm_rms(y, gain), 1.0, 1.2), T(f0))
def hum(f0, f1, gain=-40.0, f=100):
    n = int((T(f1) - T(f0)) * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t) + 0.15 * np.sin(2 * np.pi * 3 * f * t)).astype(np.float32)
    place("amb_cave", fades(norm_rms(stereo(y), gain), 0.05, 0.3), T(f0))

# --------------------------------------------------------------------------- library (all CC0 / CC-BY / Mixkit)
POP = "mixkit-explainer-video-pops-whoosh-light-pop-3005.wav"
PICK = "654499__bigal13__pickaxe-striking-hard-rock.wav"; PICK2 = "71823__benboncan__pickaxe-striking-rock.wav"
THUD = "122590__zimbot__thud_4_highshortreverb.wav"; BLOW = "mixkit-fast-impact-blow-2655.wav"
BOOM = "mixkit-big-cinematic-impact-788.mp3"; WDEEP = "mixkit-cinematic-whoosh-deep-impact-1143.mp3"
ROCKS = "426318__mtjohnson__rocks-falling.wav"; ROCK1 = "232137__yottasounds__rock-falling-010.wav"
BRICKS = "567249__iwanplays__bricksstonesrocksgravel-falling.wav"; EXPL = "132929__deleted_user_1887925__explosion-and-rubbledebris.ogg"
DRAG = "460180__johanwestling__stone_tile_dragging_friction_scrape_m10.wav"
FIRE = "363093__thewoodlandnomad__fire-crackle-and-flames-001.wav"; TORCH = "497193__16gpanskasibinska_n__torch.wav"
CAMP = "mixkit-campfire-burning-crackles-1329.wav"; CANDLE = "242867__reitanna__blowing-out-candle.wav"
ARROW = "mixkit-arrow-whoosh-1491.wav"; ASHOT = "20131__gezortenplotz__31arrow-shot.wav"
WIND = "402710__kasdonatov__desert-wind-stereo.mp3"; STEPS = "207372__martian__rubble-walk-rocky-grit-cave-footsteps.wav"
CHAIN = "384890__ali_6868__knight-right-footstep-on-gravel-5-with-chainmail.wav"; GRAVEL = "521588__fission9__hiking-boot-footsteps-on-gravel.wav"
POUR = "421184__inspectorj__water-pouring-a.wav"; CUP = "231751__k06a__stone_and_cup_hit.aiff"
SHEEP = "57795__reinsamba__1202_sheep_and_goats.wav"; DONKEY = "246406__felixblume__donkeys-braying-at-the-market-of-assem-souk.wav"
CROWD = "637466__kyles__crowd-int-show-movement-walla-murmur-active-whispers-no-steps-nice-smooth-detailed-sweetener.flac"

_pick_i = [0]
PICK_VARIANTS = [(PICK, 0, 1.00), (PICK2, 3, 1.00), (PICK2, 9, 0.96), (PICK, 0, 0.91), (PICK2, 15, 1.04), (PICK2, 22, 0.94),
                 (PICK2, 30, 1.02)]
def pick(frame, gain=-7.0, p=0.0, debris=True):
    nm, w, r = PICK_VARIANTS[_pick_i[0] % len(PICK_VARIANTS)]; _pick_i[0] += 1
    hit(nm, frame, gain, which=w, rate=r, p=p, length=0.8)
    if debris: hit(ROCK1, frame + 2, gain - 9, rate=0.9 + 0.05 * (_pick_i[0] % 4), p=p)

# =========================================================================== AMBIENCE (location beds)
bed(WIND, 1, 160, -32, 0.4, 1.2, bus="amb_surf")
bed(WIND, 862, 935, -34, 0.5, 0.8, offset=8, bus="amb_surf")
bed(WIND, 1095, 1205, -33, 0.4, 0.9, offset=16, bus="amb_surf")
bed(WIND, 1846, 1990, -33, 1.0, 1.0, offset=24, bus="amb_surf")
rumble(140, 870, -34); rumble(930, 1100, -34); rumble(1200, 1850, -33); rumble(1980, 2088, -36)
bed(TORCH, 52, 104, -40, 0.4, 0.3, bus="amb_surf", af="lowpass=f=2600")          # far ridge: distant, filtered
bed(TORCH, 104, 470, -38, 0.3, 0.6, bus="amb_cave", af="lowpass=f=2400")                              # close on the ramp
bed(FIRE, 520, 645, -39, 0.6, 0.05, offset=9, af="lowpass=f=2400"); bed(FIRE, 735, 865, -41, 0.8, 0.6, offset=12, af="lowpass=f=2400")
bed(CAMP, 1300, 1500, -39, 0.5, 0.8, af="lowpass=f=2400"); bed(FIRE, 1566, 1705, -42, 0.3, 0.5, offset=4, af="lowpass=f=2400"); bed(CAMP, 1985, 2088, -39, 0.6, 0.4, offset=3, af="lowpass=f=2400")
CROWD_AF = "highpass=f=180,lowpass=f=1300"                                       # walla through stone: no intelligible words
bed(CROWD, 1426, 1845, -35, 0.9, 1.5, offset=5, bus="amb_cave", af=CROWD_AF)
bed(CROWD, 1990, 2088, -37, 1.2, 0.4, offset=20, bus="amb_cave", af=CROWD_AF)
bed(STEPS, 1834, 1880, -39, 0.9, 1.0, offset=31, bus="amb_cave")               # everyone shuffles out
hum(1902, 1990, -44, 100)

# =========================================================================== HITS
# hook
pick(10, -5, p=-0.3); hit(BOOM, 11, -6, length=4.0, phone=True); hit(EXPL, 12, -9, length=5.5, phone=True)
hit(ROCKS, 16, -10, p=0.2); hit(BRICKS, 22, -16, length=1.6); pick(42, -6, p=-0.2)
for i in range(5):
    f0 = 60 + i * 3
    hit(ASHOT, f0, -16, rate=1 + 0.04 * i, p=0.5 - 0.2 * i, af="lowpass=f=3500")      # released far away on the ridge
    hit(ARROW, f0 + 6, -12, rate=0.95 + 0.05 * i, p=0.4 - 0.2 * i, bus="dry")
    hit(ROCK1, f0 + 18, -15, rate=0.75 + 0.04 * i, p=-0.2 + 0.1 * i); hit(GRAVEL, f0 + 18, -24, which=i % 3, length=0.25)   # thunk into dirt
hit(CAMP, 91, -16, length=1.2)
for k, f in enumerate(range(50, 100, 7)): hit(GRAVEL, f, -22, which=k % 4, length=0.4, p=-0.2 + 0.05 * k)   # family down the ramp
for k, f in enumerate(range(108, 160, 9)): hit(GRAVEL if k % 2 else CHAIN, f, -18, which=k % 3, length=0.5, p=-0.4)
# chunk 1 stone door
pick(175, -8); pick(190, -9); hit(DRAG, 221, -10, length=1.0); hit(THUD, 250, -7, phone=True)
hit(DRAG, 300, -14, which=2, length=2.0); hit(THUD, 358, -6, phone=True)
for f in (392, 406, 420): hit(BLOW, f, -9, rate=0.8, p=0.3, af="lowpass=f=2200")        # muffled: heard through the stone
hit(WDEEP, 289, -18, length=1.2, bus="dry"); hit(POP, 425, -16, rate=0.9, bus="dry")
for k, f in enumerate(range(490, 561, 10)): hit(THUD, f, -14 - k * 0.4, rate=0.9 + 0.02 * k)
hit(THUD, 547, -8, phone=True); hit(THUD, 555, -8, rate=0.92, phone=True)
# chunk 2 air runs out
whoosh(566, 1.4, -13, up=False); hit(WDEEP, 600, -16, length=1.5, bus="dry")
for k, f in enumerate((641, 643, 645, 646)): hit(CANDLE, f, -10 - k, rate=1 + 0.06 * k, p=-0.3 + 0.2 * k)
pick(682, -10); hit(BRICKS, 690, -16, length=1.4); hit(ROCKS, 709, -8, phone=True); hit(WDEEP, 711, -12, length=1.6, bus="dry")
hit(POP, 725, -16, bus="dry")
for k in range(10): hit(POP, 789 + 2 * k, -24, rate=1.1 + 0.03 * k, p=-0.5 + 0.1 * k, bus="dry")
hit(POP, 791, -12, rate=0.85, bus="dry")
for k, f in enumerate(range(736, 790, 4)): hit(CAMP, f, -26, length=0.4, p=-0.4 + 0.06 * k)
# chunk 3 poisoned well
hit(GRAVEL, 866, -18, length=0.7); hit(POUR, 887, -8, length=2.4); hit(POUR, 893, -16, rate=0.8, length=1.4, p=0.2)
whoosh(925, 1.2, -12, up=False); pick(996, -9)
hit(POUR, 1000, -12, rate=0.55, length=3.0, af="lowpass=f=1800"); hit(POUR, 1022, -16, rate=0.5, length=2.6, af="lowpass=f=1500")   # deep well filling
hit(CUP, 1092, -18, rate=0.6, af="lowpass=f=2500")
hit(POP, 1058, -14, rate=0.8, bus="dry"); hit(POP, 1068, -12, rate=1.2, bus="dry")
# chunk 4 animals, stables, levels, 85 m, 20,000
whoosh(1100, 0.8, -12, up=True)
hit(DONKEY, 1122, -12, which=4, length=2.2, p=0.2, thr=0.6); hit(SHEEP, 1150, -18, length=1.6, p=-0.2)
pick(1170, -11); hit(BRICKS, 1174, -12, length=1.8); hit(ROCKS, 1178, -14)
for f in (1192, 1196, 1200): hit(THUD, f, -20, rate=1.2)
for k, f in enumerate(range(1200, 1266, 6)):                     # hooves: two light gravel taps per step, pitched up
    hit(GRAVEL, f, -22, which=k % 4, rate=1.45, length=0.18, p=0.2); hit(GRAVEL, f + 2, -28, which=(k + 2) % 4, rate=1.7, length=0.12, p=0.25)
hit(DONKEY, 1243, -20, which=9, length=0.9, p=0.3, thr=0.6)
for k, f in enumerate((1276, 1298, 1320, 1342, 1364)): pick(f, -11)
for f in (1309, 1330, 1357): hit(POP, f, -14, rate=0.9, bus="dry")
for f in (1307, 1311, 1314, 1317, 1328, 1332, 1334, 1336, 1338, 1340, 1355): hit(ROCK1, f + 9, -24, rate=1.15 + 0.03 * (f % 5), af="lowpass=f=3000")
riser(1396, 1.7, -12); whoosh(1380, 1.6, -13, up=False); hit(BOOM, 1396, -8, length=4.5, phone=True, bus="dry")
hit(POP, 1433, -12, rate=0.8, bus="dry"); whoosh(1428, 1.0, -14, up=True)
# chunk 5 narrow tunnel, crawl, 8 km, goat
hit(POP, 1500, -15, bus="dry"); whoosh(1490, 1.0, -14)
for k, f in enumerate(range(1576, 1704, 14)):
    hit(STEPS, f, -21, which=k + 2, length=0.6, p=-0.2 + 0.03 * k); hit(CHAIN, f + 5, -28, length=0.4)
whoosh(1684, 1.3, -12, up=False); hit(BRICKS, 1692, -14, length=2.4); hit(POP, 1702, -16, bus="dry"); hit(POP, 1721, -12, rate=0.85, bus="dry")
hit(SHEEP, 1776, -8, length=2.0, thr=0.5); hit(SHEEP, 1798, -16, which=2, length=1.2, p=0.2, thr=0.5)
# chunk 6 forgotten, 1963, finale
for k in range(8): hit(CANDLE, 1840 + 5 * k, -16 - k * 0.6, rate=0.95 + 0.04 * k, p=-0.6 + 0.17 * k)
whoosh(1866, 2.0, -12, up=False); whoosh(1880, 1.2, -18); whoosh(1892, 1.2, -18); whoosh(1904, 1.2, -18)
hit(GRAVEL, 1906, -18, length=0.8)
pick(1928, -6); pick(1944, -4); hit(BRICKS, 1944, -6, length=1.9, phone=True); hit(EXPL, 1945, -12, length=1.7, phone=True)   # debris settles before "Congratulations"
hit(BOOM, 1944, -12, length=1.8, phone=True); hit(WDEEP, 1948, -15, length=2.0, bus="dry")
riser(1980, 1.4, -16)
for k in range(8): hit(CAMP, 1984 + 4 * k, -28, length=0.6, p=-0.5 + 0.14 * k, af="lowpass=f=2200")
whoosh(1958, 1.6, -20, up=True)
hit(BOOM, 2041, -9, length=1.6, phone=True, bus="dry"); hit(WDEEP, 2037, -14, length=1.5, bus="dry")   # sting right after "Derinkuyu"   # sting on "Derinkuyu"

# =========================================================================== acoustics: cave reverb / open-air slap
def eq_wet(x):          # reverb return: high-pass 150 Hz, -4 dB 200-500 Hz (no mud)
    nfft = 1 << int(np.ceil(np.log2(len(x)))); f = np.fft.rfftfreq(nfft, 1 / SR)
    gcurve = np.where(f < 150, (f / 150) ** 2, 1.0) * np.where((f > 200) & (f < 500), db(-4), 1.0)
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], nfft) * gcurve, nfft)[:len(x)] for c in range(2)], 1).astype(np.float32)
CAVE = BUS["cave"] + eq_wet(convolve(BUS["cave"], IR_CAVE)) * db(-11)
SURF = BUS["surf"] + eq_wet(convolve(BUS["surf"], IR_SURF)) * db(-18)
AMB = BUS["amb_surf"] + BUS["amb_cave"] + eq_wet(convolve(BUS["amb_cave"], IR_CAVE)) * db(-12)

# =========================================================================== VO + MUSIC
vo = stereo(load(r"D:\3d shorts\derinkuyu\vo\VO_derinkuyu.wav"))[:N]
VO = np.zeros((N, 2), np.float32); VO[:len(vo)] = vo
m = load(MUSIC); m_lp = load(MUSIC, af="lowpass=f=420,lowpass=f=420"); s = int(MOFF * SR)
def take(x):
    y = np.zeros((N, 2), np.float32); seg = x[s:s + N]; y[:len(seg)] = seg; return y
M, MLP = take(m), take(m_lp)
M = M * (db(-27) / (np.sqrt(np.mean(M[:int(68 * SR)] ** 2)) + 1e-9)); MLP = MLP * (np.sqrt(np.mean(M ** 2)) / (np.sqrt(np.mean(MLP ** 2)) + 1e-9))
keys = [(0, 2, 0), (5.2, 0, 0), (19.0, -1, 0), (21.2, -10, 1), (23.6, -10, 1), (24.4, -1, 0), (44.5, 0, 0), (45.8, 1, 0), (46.4, 4, 0),
        (48.5, 2, 0), (50.6, -3, 0.3), (56.0, -3, 0.3), (60.6, -6, 0.5), (61.5, -12, 0.7), (65.6, -12, 0.7), (66.0, 2, 0),
        (68.4, 3, 0), (69.6, -30, 0)]
tk = np.array([k[0] for k in keys]); tt = np.arange(N) / SR
ride = db(np.interp(tt, tk, [k[1] for k in keys])).astype(np.float32); muff = np.interp(tt, tk, [k[2] for k in keys]).astype(np.float32)
MUS = (M * (1 - muff)[:, None] + MLP * muff[:, None]) * ride[:, None]
hop = 480; env = np.sqrt(np.convolve(np.mean(VO ** 2, 1), np.ones(hop) / hop, "same")); act = (env > db(-38)).astype(np.float32)
g = np.ones(N, np.float32); cur = 1.0; lo = db(-5); a_att, a_rel = np.exp(-1 / (0.02 * SR)), np.exp(-1 / (0.35 * SR))
for i in range(0, N, 64):
    t_ = lo if act[i] else 1.0; a = a_att if t_ < cur else a_rel; cur = t_ + (cur - t_) * a ** 64; g[i:i + 64] = cur
MUS *= g[:, None]
FX = CAVE + SURF + BUS["dry"]
def split(x, fc=1000):   # zero-phase split into low / high band
    nfft = 1 << int(np.ceil(np.log2(len(x)))); f = np.fft.rfftfreq(nfft, 1 / SR); w = 1 / (1 + (f / fc) ** 4)
    lo_ = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], nfft) * w, nfft)[:len(x)] for c in range(2)], 1).astype(np.float32); return lo_, x - lo_
FX_lo, FX_hi = split(FX)
duck_hi = np.clip(1 - (1 - g) * 1.25, 0.4, 1.0)                  # speech band clears ~7 dB under words; the low punch stays
FX = FX_lo * (1 - (1 - g) * 0.3)[:, None] + FX_hi * duck_hi[:, None]
AMB_lo, AMB_hi = split(AMB)                      # ambience: speech band also clears under the words
AMB = AMB_lo * g[:, None] ** 0.5 + AMB_hi * duck_hi[:, None]
mix = VO + MUS + AMB + FX

def wav(path, x): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", path], input=x.astype(np.float32).tobytes())
raw = os.path.join(OUT, f"{NAME}_raw.wav"); wav(raw, mix)
for k_, v_ in (("music", MUS), ("sfx", FX), ("ambience", AMB)): wav(os.path.join(OUT, f"{NAME}_stem_{k_}.wav"), v_)
pre = "acompressor=threshold=-20dB:ratio=2:attack=10:release=200:makeup=1"
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", pre + ",loudnorm=I=-15.5:TP=-1.0:LRA=6:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
js = json.loads(o[o.rfind("{"):o.rfind("}") + 1])
ln = (f"loudnorm=I=-15.5:TP=-1.0:LRA=6:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
final = os.path.join(OUT, f"{NAME}.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", pre + "," + ln, "-ar", "48000", "-c:a", "pcm_s24le", final])
print("MIX", final)
