"""Derinkuyu sound design + mix. Every cue is frame-locked to the picture (t = (frame-1)/30) and aligned on the sound's
transient. Layers: VO > music (ducked + emotional rides) > ambience beds (crossfaded per location) > hits > whooshes/pops.
Usage: python audio_mix.py <music_file> <music_offset_s> <out_name>"""
import subprocess, json, os, sys
import numpy as np

SR = 48000; DUR = 2088 / 30 + 0.5; N = int(DUR * SR)
A = r"D:\3d shorts\assets\derinkuyu\audio"; S = A + r"\sfx"; OUT = r"D:\3d shorts\derinkuyu\audio"; os.makedirs(OUT, exist_ok=True)
MUSIC, MOFF, NAME = sys.argv[1], float(sys.argv[2]), sys.argv[3]
rng = np.random.default_rng(7)
T = lambda f: (f - 1) / 30.0

_cache = {}
def load(name, mono=False, af=None):
    key = (name, mono, af)
    if key in _cache: return _cache[key]
    path = name if os.path.isabs(name) else os.path.join(S, name)
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", "1" if mono else "2", "-ar", str(SR), "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
    x = x if mono else x.reshape(-1, 2)
    _cache[key] = x; return x

def onsets(x, thr=0.35, gap=0.12):
    m = np.abs(x).max(1) if x.ndim == 2 else np.abs(x); pk = m.max(); hop = int(0.005 * SR)
    env = np.array([m[i:i + hop].max() for i in range(0, len(m) - hop, hop)])
    out, last = [], -1e9
    for i, v in enumerate(env):
        if v > thr * pk and i * hop - last > gap * SR: out.append(i * hop); last = i * hop
    return out

def db(x): return 10 ** (x / 20)
def norm_peak(x, target=-1.0): return x * db(target) / (np.abs(x).max() + 1e-9)
def norm_rms(x, target=-30.0): return x * db(target) / (np.sqrt(np.mean(x ** 2)) + 1e-9)
def stereo(x): return np.stack([x, x], 1) if x.ndim == 1 else x
def speed(x, r):      # resample-based pitch/speed change (r>1 = higher, shorter)
    if abs(r - 1) < 1e-3: return x
    idx = np.arange(0, len(x) - 1, r)
    return np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], 1).astype(np.float32)
def fades(x, fi=0.005, fo=0.05):
    x = x.copy(); a, b = min(len(x), int(fi * SR)), min(len(x), int(fo * SR))
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x
def pan(x, p):        # p -1..1
    l, r = np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4); return x * np.array([l, r]) * 1.414

BUS = {k: np.zeros((N, 2), np.float32) for k in ("hits", "amb", "fx")}
def place(bus, x, t, align=0.0):
    """put clip so that its sample `align` (seconds) lands at time t"""
    s = int((t - align) * SR); x = stereo(x)
    a, b = max(0, s), min(N, s + len(x))
    if b > a: BUS[bus][a:b] += x[a - s:b - s]

def hit(name, frame, gain_db=-6.0, which=0, rate=1.0, p=0.0, length=None, bus="hits", thr=0.35):
    x = load(name); x = speed(x, rate); ons = onsets(x, thr)
    st = ons[min(which, len(ons) - 1)] if ons else 0
    pre = int(0.02 * SR); s0 = max(0, st - pre)
    seg = x[s0:s0 + int((length or 3.0) * SR)]
    seg = fades(norm_peak(seg) * db(gain_db), 0.004, min(0.25, (length or 3.0) * 0.3))
    place(bus, pan(seg, p), T(frame), align=(st - s0) / SR)

def bed(name, f0, f1, gain_db=-34.0, fi=0.6, fo=0.8, offset=0.0, rate=1.0, bus="amb", af=None):
    x = speed(load(name, af=af), rate); L = int((T(f1) - T(f0)) * SR)
    s = int(offset * SR) % max(1, len(x) - 1); seg = np.concatenate([x[s:]] + [x] * (L // max(1, len(x)) + 2))[:L]
    seg = fades(norm_rms(seg, gain_db), fi, fo); place(bus, seg, T(f0))

# ======================================================================== generated sounds
def whoosh(frame, length=0.9, gain=-14.0, up=True, p=0.0):
    n = int(length * SR); w = rng.standard_normal(n).astype(np.float32)
    t = np.linspace(0, 1, n); env = np.sin(np.pi * t) ** 1.5
    # moving one-pole low-pass: cutoff sweeps 300 -> 3500 Hz (up) or reverse
    fc = 300 + 3200 * (t if up else 1 - t); a = np.exp(-2 * np.pi * fc / SR); y = np.zeros(n, np.float32); acc = 0.0
    for i in range(n): acc = (1 - a[i]) * w[i] + a[i] * acc; y[i] = acc
    y = norm_peak(y * env) * db(gain); place("fx", pan(stereo(y), p), T(frame), align=length * 0.55)
def rumble(f0, f1, gain=-30.0):
    n = int((T(f1) - T(f0)) * SR); w = rng.standard_normal(n).astype(np.float32); y = np.zeros(n, np.float32); acc = 0.0
    a = np.exp(-2 * np.pi * 70 / SR)
    for i in range(n): acc = (1 - a) * w[i] + a * acc; y[i] = acc
    t = np.arange(n) / SR; y += 0.25 * np.sin(2 * np.pi * 41 * t) * y.std() * 4
    place("amb", fades(norm_rms(stereo(y), gain), 1.0, 1.2), T(f0))
def hum(f0, f1, gain=-40.0, f=100):
    n = int((T(f1) - T(f0)) * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t) + 0.15 * np.sin(2 * np.pi * 3 * f * t)).astype(np.float32)
    place("amb", fades(norm_rms(stereo(y), gain), 0.05, 0.3), T(f0))

POP = "mixkit-explainer-video-pops-whoosh-light-pop-3005.wav"
PICK = "654499__bigal13__pickaxe-striking-hard-rock.wav"; PICK2 = "71823__benboncan__pickaxe-striking-rock.wav"
THUD = "122590__zimbot__thud_4_highshortreverb.wav"; BLOW = "mixkit-fast-impact-blow-2655.wav"
BOOM = "mixkit-big-cinematic-impact-788.mp3"; WDEEP = "mixkit-cinematic-whoosh-deep-impact-1143.mp3"
ROCKS = "426318__mtjohnson__rocks-falling.wav"; ROCK1 = "232137__yottasounds__rock-falling-010.wav"
BRICKS = "567249__iwanplays__bricksstonesrocksgravel-falling.wav"; EXPL = "132929__deleted_user_1887925__explosion-and-rubbledebris.ogg"
DIG = "567249__iwanplays__bricksstonesrocksgravel-falling.wav"; RUB = "232137__yottasounds__rock-falling-010.wav"   # CC0 (NC sounds removed)
DRAG = "460180__johanwestling__stone_tile_dragging_friction_scrape_m10.wav"
FIRE = "363093__thewoodlandnomad__fire-crackle-and-flames-001.wav"; TORCH = "497193__16gpanskasibinska_n__torch.wav"
CAMP = "mixkit-campfire-burning-crackles-1329.wav"; CANDLE = "242867__reitanna__blowing-out-candle.wav"
EXT = "242867__reitanna__blowing-out-candle.wav"; ARROW = "mixkit-arrow-whoosh-1491.wav"; ASHOT = "20131__gezortenplotz__31arrow-shot.wav"
WIND = "402710__kasdonatov__desert-wind-stereo.mp3"; STEPS = "207372__martian__rubble-walk-rocky-grit-cave-footsteps.wav"
CHAIN = "384890__ali_6868__knight-right-footstep-on-gravel-5-with-chainmail.wav"; GRAVEL = "521588__fission9__hiking-boot-footsteps-on-gravel.wav"
POUR = "421184__inspectorj__water-pouring-a.wav"; BOIL = "740116__fossarts__pouring-boiling-water-into-large-cup-1.wav"
CUP = "231751__k06a__stone_and_cup_hit.aiff"; GOAT = "57795__reinsamba__1202_sheep_and_goats.wav"; SHEEP = "57795__reinsamba__1202_sheep_and_goats.wav"
DONKEY = "246406__felixblume__donkeys-braying-at-the-market-of-assem-souk.wav"
CROWD = "637466__kyles__crowd-int-show-movement-walla-murmur-active-whispers-no-steps-nice-smooth-detailed-sweetener.flac"

# ======================================================================== AMBIENCE BEDS (location-based)
bed(WIND, 1, 160, -32, 0.05, 1.2)                         # hook: hillside
bed(WIND, 862, 935, -34, 0.5, 0.8, offset=8)              # surface well
bed(WIND, 1095, 1205, -33, 0.4, 0.9, offset=16)           # animals outside
bed(WIND, 1846, 1990, -33, 1.0, 1.0, offset=24)           # forgotten centuries (time-lapse on the surface)
rumble(140, 870, -34); rumble(930, 1100, -34); rumble(1200, 1850, -33); rumble(1980, 2088, -36)   # underground room tone
bed(TORCH, 52, 470, -36, 0.4, 0.6)                        # raiders' torches (ridge -> ramp)
bed(FIRE, 520, 645, -38, 0.6, 0.05, offset=9)             # level-3 lamps until they die
bed(FIRE, 735, 865, -40, 0.8, 0.6, offset=12)             # lamps relit
bed(CAMP, 1300, 1500, -38, 0.5, 0.8)                      # glowing city / hearth
bed(FIRE, 1566, 1705, -40, 0.3, 0.5, offset=4)            # defender's lamp
bed(CAMP, 1985, 2088, -37, 0.6, 0.4, offset=3)            # city relit (finale)
bed(CROWD, 1426, 1845, -36, 0.9, 1.5, offset=5)           # twenty thousand people -> everyone leaves
bed(CROWD, 1990, 2088, -38, 1.2, 0.4, offset=20)          # the city alive again
hum(1902, 1990, -44, 100)                                 # 1963 bare bulb

# ======================================================================== HITS (frame-locked)
# --- hook
hit(PICK, 10, -5, p=-0.3); hit(PICK2, 10, -12, which=3, p=-0.3, length=0.6)
hit(BOOM, 11, -6, length=4.0); hit(EXPL, 12, -9, length=5.5); hit(ROCKS, 16, -10, p=0.2)
hit(DIG, 22, -16, which=1, length=1.6); hit(PICK, 42, -6, p=-0.2, rate=0.94); hit(ROCK1, 44, -12, p=-0.2)
for i in range(5):                                         # flaming arrow volley: release + flight + hit
    f0 = 60 + i * 3
    hit(ASHOT, f0, -14, rate=1 + 0.04 * i, p=0.5 - 0.2 * i); hit(ARROW, f0 + 6, -12, rate=0.95 + 0.05 * i, p=0.4 - 0.2 * i)
    hit(CUP, f0 + 18, -16, rate=0.8 + 0.05 * i, p=-0.2 + 0.1 * i)
hit(CAMP, 91, -16, length=1.2)                              # hideout lamp flares
for k, f in enumerate(range(108, 160, 9)): hit(GRAVEL if k % 2 else CHAIN, f, -18, which=k % 3, length=0.5, p=-0.4)
# --- chunk 1: stone door
hit(PICK, 175, -8); hit(ROCK1, 178, -14); hit(PICK, 190, -9, rate=1.05); hit(RUB, 200, -18, length=1.0)
hit(DRAG, 221, -10, length=1.0); hit(THUD, 250, -7); hit(DRAG, 300, -10, which=2, length=2.0); hit(THUD, 358, -6)
for f in (392, 406, 420): hit(BLOW, f, -8, rate=0.85, p=0.3)
hit(WDEEP, 289, -18, length=1.2)                            # ghost horse appears
hit(POP, 425, -16, rate=0.9)
for k, f in enumerate(range(490, 561, 10)): hit(THUD, f, -14 - k * 0.4, rate=0.9 + 0.02 * k)
hit(THUD, 547, -8); hit(THUD, 555, -8, rate=0.92)
# --- chunk 2: air runs out
whoosh(566, 1.4, -13, up=False); hit(WDEEP, 600, -16, length=1.5)
for k, f in enumerate((641, 643, 645, 646)): hit(CANDLE, f, -10 - k, rate=1 + 0.06 * k, p=-0.3 + 0.2 * k)
hit(EXT, 644, -18, length=1.2)
hit(DIG, 682, -14, length=1.6); hit(ROCKS, 709, -8); hit(WDEEP, 711, -12, length=1.6)
hit(POP, 725, -16)
for k in range(10): hit(POP, 789 + 2 * k, -24, rate=1.1 + 0.03 * k, p=-0.5 + 0.1 * k)
hit(POP, 791, -12, rate=0.85)                               # "50+"
for k, f in enumerate(range(736, 790, 4)): hit(CAMP, f, -26, length=0.4, p=-0.4 + 0.06 * k)   # lamps relight one by one
# --- chunk 3: poisoned well
hit(GRAVEL, 866, -18, length=0.7); hit(POUR, 887, -8, length=2.4); hit(POUR, 893, -16, rate=0.8, length=1.4, p=0.2)
whoosh(925, 1.2, -12, up=False); hit(PICK, 996, -9); hit(ROCK1, 997, -15)
hit(BOIL, 1000, -12, rate=0.7, length=3.0); hit(CUP, 1092, -14, rate=0.7)
hit(POP, 1058, -14, rate=0.8); hit(POP, 1068, -12, rate=1.2)
# --- chunk 4: animals, stables, levels, 85 m, 20,000
whoosh(1100, 0.8, -12, up=True)
hit(DONKEY, 1122, -12, which=4, length=2.2, p=0.2); hit(SHEEP, 1150, -18, length=1.6, p=-0.2)
hit(DIG, 1172, -12, length=1.8); hit(ROCKS, 1178, -14)
for f in (1192, 1196, 1200): hit(THUD, f, -20, rate=1.2)
for k, f in enumerate(range(1200, 1262, 8)): hit(GRAVEL, f, -22, which=k % 4, length=0.45, p=0.2)
hit(DONKEY, 1238, -16, which=9, length=1.8, p=0.3)
for k, f in enumerate((1276, 1298, 1320, 1342, 1364)):
    hit(PICK, f, -11, rate=0.95 + 0.03 * k); hit(ROCK1, f + 3, -16, rate=1 + 0.05 * k)
for f in (1309, 1330, 1357): hit(POP, f, -14, rate=0.9)
for f in (1307, 1311, 1314, 1317, 1328, 1332, 1334, 1336, 1338, 1340, 1355): hit(CUP, f + 9, -22, rate=0.7 + 0.03 * (f % 7))
whoosh(1380, 1.6, -11, up=False); hit(BOOM, 1396, -8, length=4.5)              # "85 M": the full city
hit(POP, 1433, -12, rate=0.8); whoosh(1428, 1.0, -14, up=True)                  # "20,000"
# --- chunk 5: narrow tunnel, crawl, 8 km, goat
hit(POP, 1500, -15); whoosh(1490, 1.0, -14)
for k, f in enumerate(range(1576, 1704, 14)): hit(STEPS, f, -16, which=k + 2, length=0.6, p=-0.2 + 0.03 * k); hit(CHAIN, f + 5, -24, length=0.4)
whoosh(1684, 1.3, -12, up=False); hit(DIG, 1692, -13, which=2, length=2.4); hit(POP, 1702, -16); hit(POP, 1721, -12, rate=0.85)
hit(GOAT, 1776, -8, length=2.2); hit(SHEEP, 1798, -18, length=1.2, p=0.2)
# --- chunk 6: forgotten, 1963, finale
for k in range(8): hit(CANDLE, 1840 + 5 * k, -16 - k * 0.6, rate=0.95 + 0.04 * k, p=-0.6 + 0.17 * k)
whoosh(1866, 2.0, -12, up=False); whoosh(1880, 1.2, -18); whoosh(1892, 1.2, -18); whoosh(1904, 1.2, -18)      # time-lapse
hit(GRAVEL, 1906, -18, length=0.8)
hit(PICK, 1928, -6, rate=0.9); hit(RUB, 1930, -18, length=0.8)
hit(PICK, 1944, -4, rate=0.86); hit(BRICKS, 1944, -6, length=3.6); hit(EXPL, 1945, -12, length=3.0); hit(BOOM, 1944, -12, length=3.5)
hit(WDEEP, 1948, -15, length=2.0)                         # daylight pours in
for k in range(8): hit(CAMP, 1984 + 4 * k, -22, length=0.6, p=-0.5 + 0.14 * k)     # lamps relight level by level
whoosh(1962, 2.2, -12, up=True)

# ======================================================================== VO + MUSIC (ducking + emotional rides)
vo = stereo(load(r"D:\3d shorts\derinkuyu\vo\VO_derinkuyu.wav"))[:N]
VO = np.zeros((N, 2), np.float32); VO[:len(vo)] = vo
m = load(MUSIC); m_lp = load(MUSIC, af="lowpass=f=420,lowpass=f=420")
s = int(MOFF * SR)
def take(x):
    y = np.zeros((N, 2), np.float32); seg = x[s:s + N]; y[:len(seg)] = seg; return y
M, MLP = take(m), take(m_lp)
M = M * (db(-27) / (np.sqrt(np.mean(M[:int(68 * SR)] ** 2)) + 1e-9))
MLP = MLP * (np.sqrt(np.mean(M ** 2)) / (np.sqrt(np.mean(MLP ** 2)) + 1e-9))
# emotional rides (dB) + muffle amount (0..1)
keys = [(0, 2, 0), (5.2, 0, 0), (19.0, -1, 0), (21.2, -10, 1), (23.6, -10, 1), (24.4, -1, 0), (44.5, 0, 0), (46.4, 3, 0),
        (48.5, 2, 0), (50.6, -3, 0.3), (56.0, -3, 0.3), (60.6, -6, 0.5), (61.5, -12, 0.7), (65.6, -12, 0.7), (66.0, 2, 0),
        (68.4, 3, 0), (69.6, -30, 0)]
tk = np.array([k[0] for k in keys]); tt = np.arange(N) / SR
ride = db(np.interp(tt, tk, [k[1] for k in keys])).astype(np.float32); muff = np.interp(tt, tk, [k[2] for k in keys]).astype(np.float32)
MUS = (M * (1 - muff)[:, None] + MLP * muff[:, None]) * ride[:, None]
# sidechain duck under the voice: -5 dB while VO is active (20 ms attack, 350 ms release)
hop = 480; env = np.sqrt(np.convolve(np.mean(VO ** 2, 1), np.ones(hop) / hop, "same")); act = (env > db(-38)).astype(np.float32)
g = np.ones(N, np.float32); cur = 1.0; tgt_lo = db(-5)
a_att, a_rel = np.exp(-1 / (0.02 * SR)), np.exp(-1 / (0.35 * SR))
for i in range(0, N, 64):
    t_ = tgt_lo if act[i] else 1.0; a = a_att if t_ < cur else a_rel; cur = t_ + (cur - t_) * a ** 64; g[i:i + 64] = cur
MUS *= g[:, None]
# light duck of beds under hits (keeps impacts punchy)
mix = VO + MUS + BUS["amb"] * g[:, None] ** 0.5 + BUS["hits"] + BUS["fx"]
raw = os.path.join(OUT, f"{NAME}_raw.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", raw], input=mix.astype(np.float32).tobytes())
for k_, v_ in (("music", MUS), ("sfx", BUS["hits"] + BUS["fx"]), ("ambience", BUS["amb"])):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", os.path.join(OUT, f"{NAME}_stem_{k_}.wav")],
                   input=v_.astype(np.float32).tobytes())
# master: gentle glue compression, 2-pass loudnorm to -15.5 LUFS / -1 dBTP (reference)
pre = "acompressor=threshold=-20dB:ratio=2:attack=10:release=200:makeup=1"
o = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", pre + ",loudnorm=I=-15.5:TP=-1.0:LRA=6:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
js = json.loads(o[o.rfind("{"):o.rfind("}") + 1])
ln = (f"loudnorm=I=-15.5:TP=-1.0:LRA=6:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
      f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
final = os.path.join(OUT, f"{NAME}.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", pre + "," + ln, "-ar", "48000", "-c:a", "pcm_s24le", final])
print("MIX", final)
