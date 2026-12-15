"""Tunnel 57 - full sound design: SFX cue sheet + score + mix. Run with Blender's python (numpy)."""
import sys, json, subprocess, os
sys.path.insert(0, os.path.dirname(__file__))
from synth import *
from synth import _norm

AUD = r"D:\3d shorts\audio"
OUT = os.path.join(AUD, "mix")
os.makedirs(OUT, exist_ok=True)
words = json.load(open(os.path.join(AUD, "vo_words.json"), encoding="utf-8"))


_A = json.load(open(r"D:/3d shorts/tunnel57/scripts/timewarp_anchors.json"))["anchors"]
def warp_t(t):
    if t <= _A[0][0]: return t
    for (o0, n0), (o1, n1) in zip(_A, _A[1:]):
        if t <= o1: return n0 + (t - o0) * (n1 - n0) / (o1 - o0)
    o0, n0 = _A[-1]; return n0 + (t - o0)
_OLDW = json.load(open(os.path.join(AUD, "vo_words_v1.json"), encoding="utf-8"))


def W(word, after=0.0, which="s"):
    """cue time: looked up on the ORIGINAL script timing, then warped to the new voice (keeps picture sync)"""
    key = word.lower().strip(".,!?'")
    for x in _OLDW:
        if x["s"] >= after - 1e-6 and x["w"].lower().strip(".,!?'") == key:
            return warp_t(x[which])
    raise KeyError(word)


raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(AUD, "VO_final.wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
vo = np.frombuffer(raw, np.float32).astype(np.float64)
END = len(vo) / SR + 3.2
DUR = END

sfx = Track(DUR)
amb = Track(DUR)
mus = Track(DUR)

# ---------------------------------------------------------------- key times
T = dict(
    y1964=W("1964."), wall=W("Berlin", 3.0), west=W("west"), digging=W("digging"), breakin=W("break"),
    straight=W("straight"), sand=W("sand."), caves=W("caves"), boards=W("boards"), deeper=W("deeper."),
    nine=W("Nine"), guards=W("guards", 19), crawl=W("crawl.", 21), dark=W("dark.", 23), bucket=W("bucket"),
    dragged=W("dragged"), months=W("months"), m145=W("meters.", 27), death=W("death"), boots=W("boots."),
    until=W("Until"), east=W("East"), outhouse1=W("outhouse."), night=W("night", 35), step=W("step"),
    climb=W("Climb"), freedom=W("freedom."), f57=W("57", 43), second=W("second"), find=W("find"),
    late=W("late."), thats=W("That's", 47), tunnel=W("tunnel", 48),
)
T["too"] = W("But", T["second"])
print({k: round(v, 2) for k, v in T.items()})

# ---------------------------------------------------------------- AMBIENCE
amb.add(0, wind(T["night"] + 1.0) * adsr(int((T["night"] + 1.0) * SR), 0.4, 0.1, 1, 1.5, T["night"] - 1.0)[:, None], db(-12))
# underground room tone (low brown hum) while in tunnel
ug0, ug1 = T["straight"], T["east"]
amb.add(ug0, stereo(filt(brown(ug1 - ug0), hi=220) * adsr(int((ug1 - ug0) * SR), 1.0, 0.1, 1, 1.0, ug1 - ug0 - 2.2), 0, 1), db(-17))
# night crickets after breakthrough
def crickets(d):
    n = int(d * SR); x = np.zeros(n)
    for k in range(int(d * 5)):
        st = rng.uniform(0, d - 0.3); f = rng.uniform(4200, 5200); L = int(0.18 * SR)
        tt_ = np.arange(L) / SR
        chirp = np.sin(2 * np.pi * f * tt_) * (np.sin(2 * np.pi * 45 * tt_) > 0.2) * np.hanning(L)
        i = int(st * SR); x[i:i + L] += chirp * rng.uniform(0.3, 1)
    return x
amb.add(T["night"] - 0.3, stereo(_norm(crickets(T["second"] - T["night"] + 0.5)) * 0.5, 0.2, 1), db(-24))

# ---------------------------------------------------------------- SFX cue sheet
cues = [
    (0.00, sub_boom(), -6),                                   # cold open hit
    (T["wall"], sub_boom(2.2), -9),
    (T["wall"] + 0.05, alarm(2.6), -26),                      # distant border alarm
    (T["west"] - 0.05, whoosh(0.9, True, -0.8, 0.8), -14),
    (T["digging"] - 0.05, shovel(), -11), (T["digging"] + 0.45, shovel(), -13),
    (T["breakin"] - 0.02, wood_knock(1, 0.8), -9), (T["breakin"] + 0.12, creak(1.1), -17),
    (T["straight"] - 0.1, shovel(), -10), (T["straight"] + 0.42, shovel(), -12), (T["straight"] + 0.95, shovel(), -12),
    (T["straight"] + 0.2, whoosh(1.0, False, 0, 0), -18),
    (T["sand"] - 0.1, stereo(filt(noise(1.4), lo=2500, hi=9000) * np.hanning(int(1.4 * SR)) * 0.25, 0.3, 1), -16),  # sand trickle
    (T["caves"] - 0.12, cave_in(2.6), -6), (T["caves"] - 0.05, sub_boom(2.0), -10),
    (T["boards"] - 0.95, hammering(3, 0.3), -10), (T["boards"] + 0.15, hammering(2, 0.26), -12),
    (T["deeper"] - 0.15, whoosh(1.1, False, 0, 0), -12),
    (T["nine"] - 0.05, stereo(sine_sweep(90, 30, 1.6) * expdec(int(1.6 * SR), 0.6)), -9),  # sub drop
    (T["guards"] - 0.3, stereo(filt(muffled_steps(5, 0.5), hi=220), 0, 1), -8),
    (T["crawl"] - 0.15, crawl_drag(2.0, 3), -13), (T["dark"] - 0.3, breath(1.3), -20),
    (T["bucket"] + 0.05, bucket_drag(1.8), -14),
    (T["death"] - 0.05, alarm(2.0, 700, 560, 0.35) * 0.6, -27),
    (T["boots"] - 0.55, stereo(filt(muffled_steps(4, 0.42), hi=260), 0, 1), -6),
    (T["until"] - 1.9, riser(2.0 + T["east"] - T["until"]), -13),
    (T["east"] - 0.05, breakthrough(2.0), -8),
    (T["outhouse1"] - 0.2, creak(1.2), -15),
    (T["step"] - 0.05, wood_knock(0.9, 1.1), -14), (T["step"] + 0.25, creak(0.9), -18),
    (T["climb"] - 0.1, whoosh(1.0, False, 0.3, -0.3), -14),
    (T["freedom"] - 2.1, riser(2.0 + (T["f57"] - T["freedom"])), -12),
    (T["climb"] + 0.9, crawl_drag(1.6, 2), -16),
    (T["f57"] - 0.03, sub_boom(3.0), -5),
    (T["second"] - 0.25, alarm(T["too"] - T["second"] + 0.15, 760, 600, 0.3), -16),
    (T["second"] - 0.1, stereo(muffled_steps(6, 0.33), 0, 1), -11),
    (T["too"] - 0.04, stereo(filt(noise(0.25), lo=200, hi=3000) * expdec(int(0.25 * SR), 0.02)), -18),  # cut-to-silence click
    (T["thats"] - 0.35, riser(T["tunnel"] - T["thats"] + 0.35), -15),
    (T["tunnel"] - 0.02, braam(4.5), -5), (T["tunnel"] - 0.02, sub_boom(3.2), -6),
]
for at, sig, g in cues:
    sfx.add(max(0, at), sig, db(g))

# ---------------------------------------------------------------- picture-synced extras (added after animation)
def engine_pass(d=3.2, f0=38.0):
    """1960s air-cooled flat-four pass-by: low pulse + doppler pitch drop + pan L->R"""
    n = int(d * SR); tt_ = t(d); u = np.linspace(0, 1, n)
    f = f0 * (1.12 - 0.22 * (1 / (1 + np.exp(-(u - 0.55) * 10))))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.4 + np.sin(4 * ph) * 0.2
    x = filt(x + filt(noise(d), lo=200, hi=1500) * 0.15, hi=1800)
    env = np.exp(-((u - 0.55) ** 2) / 0.06)
    x = _norm(x * env, 0.9)
    pan = np.linspace(-0.8, 0.8, n)
    return np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.4
sfx.add(max(0, T["west"] - 1.6), engine_pass(), db(-16))                 # Beetle crossing the plaza
amb.add(0, stereo(filt(pink(T["breakin"] + 1), lo=300, hi=2500) * 0.25, 0, 1), db(-30))   # distant city murmur (day)


# ---------------------------------------------------------------- HOOK + picture-synced polish (v3)
def metal_clang(pitch=1.0, d=1.4):
    n = int(d * SR); tt_ = t(d); x = np.zeros(n)
    for f, a, tau in ((310, 1.0, 0.5), (742, 0.7, 0.35), (1290, 0.5, 0.25), (2110, 0.35, 0.18), (3330, 0.2, 0.1)):
        x += a * np.sin(2 * np.pi * f * pitch * tt_ + rng.random() * 6) * expdec(n, tau)
    x += filt(noise(d), lo=2000, hi=9000) * expdec(n, 0.004) * 0.8          # strike transient
    x += sine_sweep(140 * pitch, 60, d) * expdec(n, 0.06) * 0.7              # body thump
    return _norm(x, 0.9)

def stamp_hit():
    d = 1.8; n = int(d * SR)
    x = sub_boom(d) * 0.8
    x += filt(noise(d), lo=800, hi=7000) * expdec(n, 0.02) * 0.6
    x += metal_clang(0.5, d) * 0.35
    return _norm(soft_clip(x, 1.6), 0.95)

def ui_pop(f0=900):
    d = 0.25; n = int(d * SR)
    return _norm(sine_sweep(f0, f0 * 1.8, d) * expdec(n, 0.03) + filt(noise(d), lo=3000) * expdec(n, 0.004) * 0.5, 0.8)

def whoosh_into(d=0.6):
    return whoosh(d, True, -0.4, 0.4)

trap = W("trapped"); wrong = W("wrong")
cut = lambda fr: warp_t((fr - 1) / 30.0)
# hook
sfx.add(0.0, whoosh(0.35, True, 0, 0), db(-16))
sfx.add(0.30, stamp_hit(), db(-5))                                    # "1964" slam
mus.add(0.0, stereo(heartbeat(78, wrong + 0.5)), db(-15))             # tension under the opening
for i in range(6):                                                    # bars slam down one by one
    sfx.add(trap + (2 + i) / 30.0, stereo(metal_clang(0.9 + 0.04 * i), -0.5 + 0.2 * i), db(-11 - i * 0.5))
sfx.add(trap + 9 / 30.0, stereo(wood_knock(1.0, 2.2), 0.1), db(-10))  # lock clack
sfx.add(wrong - 0.05, riser(cut(110) - wrong + 0.05), db(-10))        # riser into the Wall slam
sfx.add(wrong + 0.05, whoosh(0.45, True, 0.6, -0.6), db(-9))          # whip-back
# hard cuts
for fr in (643, 1299, 1351):
    sfx.add(cut(fr) - 0.45, whoosh_into(0.5), db(-13))
# 3D title pops
for at, p in ((T["sand"] - 0.6, 700), (T["nine"] - 0.2 + 8 / 30, 800), (T["night"] - 0.05, 650), (T["f57"] + 0.2, 950)):
    sfx.add(at, stereo(ui_pop(p)), db(-14))
# 145 m counter ticks (accelerating)
ta, tb = T["months"] - 0.1, T["east"] - 0.9
tt_c, gap = ta, 0.22
while tt_c < tb:
    sfx.add(tt_c, stereo(tick()), db(-20)); tt_c += gap; gap = max(0.06, gap * 0.93)
# v4: new edit points (reunion / cut-ins / finale rush / loop)
for fr in (889, 920):                                                 # time-lapse cut-ins
    sfx.add(cut(fr + 1) - 0.35, whoosh_into(0.4), db(-14))
sfx.add(W("boots") - 0.05, stereo(filt(muffled_steps(3, 0.28), lo=60, hi=900), 0, 1), db(-6))   # boots close-up: unmuffled stomps
sfx.add(cut(1299) - 0.2, stereo(piano(hz("A", 5), 3.0), 0.1, 1), db(-15))                      # reunion sparkle
mus.add(cut(1299) - 0.1, pad([hz(n, o) for n, o in (("D", 3), ("F#", 3), ("A", 3), ("D", 4))], 2.0, 2600, 0.3, 1.2), db(-12))
sfx.add(cut(1471) - 0.1, whoosh(2.2, True, 0.9, -0.9), db(-8))                                 # finale rush along the tunnel
sfx.add(cut(1535) - 0.25, whoosh(0.35, False, 0, 0), db(-15))                                  # into the loop shot
# v5 review upgrades: tactile digging, heavier cave-in, creaking boards, heavier boots
def sand_scrape(d=0.45):
    n = int(d * SR); x = filt(noise(d), lo=1500, hi=8000) * adsr(n, 0.005, 0.12, 0.35, 0.2, d - 0.35)
    grit = filt(noise(d) * (rng.random(n) > 0.985), lo=3000, hi=10000) * 2.5
    return _norm(x + grit, 0.85)
ds0, ds1 = W("straight") - 0.1, W("sand") - 0.8          # shaft digging: rhythmic scoop + scrape
x_ = ds0
while x_ < ds1:
    sfx.add(x_, stereo(shovel(), 0.15), db(-9)); sfx.add(x_ + 0.05, stereo(sand_scrape(), -0.1), db(-13)); x_ += 0.62
for x_ in (W("nine") - 0.9, W("nine") - 0.3):
    sfx.add(x_, stereo(shovel(), 0.1), db(-10))
cv = W("caves")                                            # bigger cave-in: deep sub + second collapse wave
sfx.add(cv - 0.05, stereo(sine_sweep(55, 22, 3.0) * expdec(int(3.0 * SR), 1.0)), db(-5))
sfx.add(cv + 0.35, cave_in(1.8), db(-11))
b0 = W("brace") - 0.1                                      # boards going up: creak + knock per board
for k in range(6):
    sfx.add(b0 + k * 0.28, stereo(creak(0.7) * 0.8, -0.3 + 0.12 * k), db(-14))
    sfx.add(b0 + k * 0.28 + 0.12, stereo(wood_knock(0.9, 0.8 + 0.06 * k), 0.1), db(-12))
bt = W("boots")                                            # heavy boot thuds on the close-up
for k in range(4):
    L_ = int(0.3 * SR)
    th = sine_sweep(95, 40, 0.3) * expdec(L_, 0.06) + filt(noise(0.3), lo=100, hi=1200) * expdec(L_, 0.02) * 0.6
    sfx.add(bt - 0.4 + k * 0.38, stereo(_norm(th, 0.95), 0.2 if k % 2 else -0.2), db(-6))
# ladder creaks
for a_, b_ in ((T["deeper"] - 0.2, T["nine"] + 0.45), (T["climb"] - 0.2, T["climb"] + 1.2)):
    x_ = a_
    while x_ < b_:
        sfx.add(x_, stereo(creak(0.7) * 0.6, 0.2), db(-21)); x_ += 0.42

# ---------------------------------------------------------------- SCORE (D minor, tempo follows tension)
def add_pad(at, notes, d, cutoff, gain, att=1.0, rel=1.2):
    mus.add(at, pad([hz(n, o) for n, o in notes], d, cutoff, att, rel), db(gain))

def add_pulse(t0, t1, bpm, gain, accel_to=None):
    tt_ = t0
    while tt_ < t1:
        u = (tt_ - t0) / max(1e-3, t1 - t0)
        b = bpm + ((accel_to or bpm) - bpm) * u
        mus.add(tt_, kick(), db(gain) * (0.7 + 0.3 * u))
        tt_ += 60 / b

def add_arp(t0, t1, bpm, notes, gain, step=0.5):
    k = 0; tt_ = t0
    while tt_ < t1:
        n, o = notes[k % len(notes)]
        mus.add(tt_, stereo(pluck(hz(n, o), 0.9), (k % 2) * 0.5 - 0.25), db(gain))
        tt_ += 60 / bpm * step; k += 1

# 1  open / dig  : D minor drone
add_pad(0.0, [("D", 2), ("A", 2), ("F", 3)], T["sand"] + 0.6, 450, -14, 0.3, 1.0)
mus.add(0, stereo(saw(hz("D", 1), T["sand"]) * 0.5), db(-30))
add_pulse(T["west"], T["sand"] - 0.2, 84, -17)
# 2  "built on sand" tension -> cave in
add_pad(T["sand"] - 0.4, [("D", 2), ("G#", 2)], T["caves"] - T["sand"] + 1.2, 350, -16, 0.4, 0.8)
# 3  brace / deeper : Bb
add_pad(T["caves"] + 0.4, [("A#", 1), ("F", 2), ("D", 3)], T["crawl"] - T["caves"], 650, -13, 0.8, 1.0)
add_pulse(T["boards"] - 1.0, T["crawl"] - 0.3, 92, -16)
# 4  crawl in the dark : thin, arp + heartbeat
add_pad(T["crawl"] - 0.2, [("D", 2), ("A", 2)], T["months"] - T["crawl"] + 0.6, 380, -16, 0.6, 0.8)
add_arp(T["crawl"], T["months"], 96, [("D", 4), ("F", 4), ("A", 4), ("F", 4)], -24)
mus.add(T["dark"] - 0.2, stereo(heartbeat(70, T["months"] - T["dark"] + 0.4)), db(-14))
# 5  145 m under the death strip : build (Gm -> A), faster pulse + arp 16ths
add_pad(T["months"] - 0.2, [("G", 2), ("A#", 2), ("D", 3)], T["boots"] - T["months"] + 0.4, 900, -13, 0.4, 0.6)
add_pad(T["boots"] - 0.2, [("A", 1), ("E", 2), ("C#", 3)], T["east"] - T["boots"] + 0.4, 1300, -12, 0.3, 0.4)
add_pulse(T["months"], T["east"] - 0.1, 104, -14, accel_to=128)
add_arp(T["months"], T["east"], 104, [("D", 5), ("A", 4), ("F", 4), ("A", 4)], -22, 0.25)
# 6  breakthrough + night (emotional): Dm - Bb - F - C , opening filter + piano
add_pad(T["east"], [("F", 2), ("C", 3), ("A", 3)], T["night"] - T["east"] + 0.3, 900, -15, 0.1, 0.8)
seg = (T["f57"] - T["night"]) / 4
for i, ch in enumerate([[("D", 2), ("A", 2), ("F", 3), ("A", 3)], [("A#", 1), ("F", 2), ("D", 3), ("F", 3)],
                        [("F", 2), ("C", 3), ("A", 3), ("C", 4)], [("C", 2), ("G", 2), ("E", 3), ("G", 3)]]):
    add_pad(T["night"] + i * seg, ch, seg + 0.8, 700 + i * 550, -12 + i * 0.8, 0.5, 0.8)
for at, (n, o) in zip([T["night"], T["night"] + seg, T["night"] + 2 * seg, T["night"] + 2.5 * seg, T["night"] + 3 * seg],
                      [("A", 4), ("F", 4), ("C", 5), ("A", 4), ("G", 4)]):
    mus.add(at, stereo(piano(hz(n, o), 3.5), 0.15, 1), db(-17))
add_pulse(T["climb"], T["f57"] - 0.1, 100, -18, accel_to=120)
# 7  "57 of them" : D MAJOR lift (hope)
add_pad(T["f57"] - 0.05, [("D", 2), ("A", 2), ("F#", 3), ("A", 3), ("D", 4)], T["second"] - T["f57"] + 0.6, 3200, -9, 0.05, 0.5)
mus.add(T["f57"], stereo(piano(hz("D", 5), 3.0), 0, 1), db(-14))
mus.add(T["f57"], stereo(piano(hz("F#", 4), 3.0), 0.2, 1), db(-18))
# 8  soldiers find it : dark drone + fast heartbeat
add_pad(T["second"] - 0.15, [("D", 1), ("D#", 2)], T["too"] - T["second"] + 0.3, 300, -11, 0.15, 0.15)
mus.add(T["second"] - 0.15, stereo(heartbeat(118, T["too"] - T["second"] + 0.1)), db(-10))
# 9  "But it's too late." -> silence (nothing scored)   10  "Tunnel 57" ending
add_pad(T["tunnel"] - 0.05, [("D", 2), ("A", 2), ("F", 3), ("D", 4)], DUR - T["tunnel"], 800, -11, 0.05, 2.5)
mus.add(T["tunnel"] + 0.05, stereo(piano(hz("D", 4), 4.0), 0, 1), db(-13))
mus.add(T["tunnel"] + 0.05, stereo(piano(hz("A", 4), 4.0), 0.25, 1), db(-17))

# hard cut of everything (except tails) at "too late" for the silence beat
def gate(track, t0, t1, fade=0.04, floor=0.0):
    i0, i1, f = int(t0 * SR), int(t1 * SR), int(fade * SR)
    g = np.ones(len(track.buf))
    g[i0:i0 + f] = np.linspace(1, floor, f)
    g[i0 + f:i1] = floor
    g[i1:i1 + f] = np.linspace(floor, 1, f)
    track.buf *= g[:, None]
gate(mus, T["too"] - 0.05, T["thats"] - 0.3)
gate(amb, T["too"] - 0.05, T["thats"] - 0.3, floor=0.15)

# ---------------------------------------------------------------- reverb (convolution)
def reverb(x, rt=2.0, mix=0.25, hi=6000, predelay=0.02):
    n = int(rt * SR)
    ir = np.stack([filt(noise(rt), hi=hi) * expdec(n, rt / 6.9), filt(noise(rt), hi=hi) * expdec(n, rt / 6.9)], 1)
    ir = np.concatenate([np.zeros((int(predelay * SR), 2)), ir])
    ir /= np.sqrt(np.sum(ir ** 2, 0))
    N = len(x) + len(ir)
    wet = np.stack([np.fft.irfft(np.fft.rfft(x[:, c], N) * np.fft.rfft(ir[:, c], N), N)[: len(x)] for c in range(2)], 1)
    return x * (1 - mix) + wet * mix * 1.6

mus.buf = reverb(mus.buf, 2.8, 0.35)
sfx.buf = reverb(sfx.buf, 1.4, 0.18, 5000)

# ---------------------------------------------------------------- ducking under VO (sidechain)
vo_full = np.zeros(len(sfx.buf)); vo_full[: len(vo)] = vo
win = int(0.03 * SR)
envl = np.sqrt(np.convolve(vo_full ** 2, np.ones(win) / win, "same"))
active = (envl > 0.02).astype(float)
# attack 40ms / release 350ms smoothing
def smooth(a, att, rel, blk=48):
    """one-pole attack/release follower evaluated per 1 ms block"""
    ka, kr = np.exp(-blk / (att * SR)), np.exp(-blk / (rel * SR))
    vals = a[::blk]; ys = np.empty_like(vals); y = 0.0
    for i, v in enumerate(vals):
        k = ka if v > y else kr
        y = v + (y - v) * k
        ys[i] = y
    return np.repeat(ys, blk)[: len(a)]
act = smooth(active, 0.04, 0.35)
duck_m = 1 - act * (1 - db(-7))
duck_a = 1 - act * (1 - db(-4))
mus.buf *= duck_m[:, None]
amb.buf *= duck_a[:, None]

# ---------------------------------------------------------------- write stems + mix
vo_st = np.stack([vo_full, vo_full], 1)
for name, buf in (("stem_VO", vo_st), ("stem_MUSIC", mus.buf), ("stem_SFX", sfx.buf), ("stem_AMB", amb.buf)):
    write_wav(os.path.join(OUT, name + ".wav"), buf * 0.9)
mix = vo_st * 1.0 + mus.buf * 0.9 + sfx.buf * 0.95 + amb.buf * 0.9
LOOP_END = int(warp_t(1572 / 30) * SR); mix = mix[:LOOP_END]
fade = int(0.12 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
write_wav(os.path.join(OUT, "mix_premaster.wav"), mix / max(1.0, np.max(np.abs(mix)) / 0.98))
json.dump({k: round(v, 3) for k, v in T.items()}, open(os.path.join(AUD, "cue_times.json"), "w"), indent=1)
print("done", round(DUR, 2), "s")
