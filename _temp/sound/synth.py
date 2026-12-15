"""Procedural SFX + music synthesis (numpy only). All sounds original / royalty-free."""
import numpy as np, wave

SR = 48000
rng = np.random.default_rng(57)


# ---------------------------------------------------------------- utilities
def t(d):
    return np.arange(int(d * SR)) / SR


def noise(d):
    return rng.standard_normal(int(d * SR))


def pink(d):
    n = int(d * SR)
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = 1
    return _norm(np.fft.irfft(X / np.sqrt(f), n))


def brown(d):
    n = int(d * SR)
    X = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = 1
    return _norm(np.fft.irfft(X / f, n))


def _norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def filt(x, lo=None, hi=None, order=2):
    """Zero-phase Butterworth-magnitude band filter via FFT."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    H = np.ones_like(f)
    if hi:
        H *= 1 / np.sqrt(1 + (f / hi) ** (2 * order))
    if lo:
        fs = np.maximum(f, 1e-3)
        H *= 1 / np.sqrt(1 + (lo / fs) ** (2 * order))
    return np.fft.irfft(X * H, n)


def sweep_filt(x, lo_curve=None, hi_curve=None, block=1024):
    """Time-varying band filter (overlap-add, Hann). curves: callables u(0..1)->Hz."""
    n = len(x)
    out = np.zeros(n + block)
    win = np.hanning(block)
    hop = block // 2
    f = np.fft.rfftfreq(block, 1 / SR)
    fs = np.maximum(f, 1e-3)
    for i in range(0, n, hop):
        seg = x[i:i + block]
        if len(seg) < block:
            seg = np.pad(seg, (0, block - len(seg)))
        u = min(1, i / max(1, n - 1))
        H = np.ones_like(f)
        if hi_curve:
            H *= 1 / np.sqrt(1 + (f / hi_curve(u)) ** 4)
        if lo_curve:
            H *= 1 / np.sqrt(1 + (lo_curve(u) / fs) ** 4)
        out[i:i + block] += np.fft.irfft(np.fft.rfft(seg * win) * H, block)
    return out[:n]


def adsr(n, a=0.005, d=0.1, s=0.0, r=0.1, sustain_time=0.0):
    a_, d_, st_, r_ = (int(v * SR) for v in (a, d, sustain_time, r))
    e = np.concatenate([np.linspace(0, 1, max(1, a_)), np.linspace(1, s, max(1, d_)),
                        np.full(st_, s), np.linspace(s, 0, max(1, r_))])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def expdec(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def stereo(x, pan=0.0, width=0.0):
    """pan -1..1 ; width adds decorrelated delay on R."""
    l = x * np.sqrt((1 - pan) / 2) * np.sqrt(2)
    r = x * np.sqrt((1 + pan) / 2) * np.sqrt(2)
    if width:
        dly = int(width * 0.012 * SR)
        r = np.concatenate([np.zeros(dly), r])[:len(x)]
    return np.stack([l, r], 1)


def saw(freq, d, detune_cents=0.0):
    tt = t(d)
    fr = freq * 2 ** (detune_cents / 1200)
    ph = (tt * fr + rng.random()) % 1.0
    return 2 * ph - 1


def sine_sweep(f0, f1, d, curve="exp"):
    n = int(d * SR)
    if curve == "exp":
        fr = f0 * (f1 / f0) ** (np.arange(n) / n)
    else:
        fr = np.linspace(f0, f1, n)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR)


def soft_clip(x, drive=1.5):
    return np.tanh(x * drive) / np.tanh(drive)


def write_wav(path, x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    pcm = (np.clip(x, -1, 1) * 8388607).astype(np.int32)
    b = bytearray()
    flat = pcm.reshape(-1)
    b = (flat.astype("<i4").view(np.uint8).reshape(-1, 4)[:, :3]).tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(3)
        w.setframerate(SR)
        w.writeframes(b)


class Track:
    def __init__(self, dur):
        self.buf = np.zeros((int(dur * SR), 2))

    def add(self, at, sig, gain=1.0):
        if sig.ndim == 1:
            sig = stereo(sig)
        i = int(at * SR)
        if i >= len(self.buf):
            return
        j = min(len(self.buf), i + len(sig))
        self.buf[i:j] += sig[: j - i] * gain


def db(v):
    return 10 ** (v / 20)


# ---------------------------------------------------------------- SFX
def sub_boom(d=2.8):
    n = int(d * SR)
    body = sine_sweep(70, 30, d) * expdec(n, 0.7)
    thump = filt(noise(d), hi=180) * expdec(n, 0.08) * 0.8
    click = filt(noise(d), lo=1500) * expdec(n, 0.004) * 0.35
    return _norm(soft_clip(body + thump + click, 1.8), 0.95)


def braam(d=4.5, root=36.71):
    n = int(d * SR)
    x = np.zeros(n)
    for f, g in ((root, 1.0), (root * 2, 0.7), (root * 3, 0.45), (root * 2 * 2 ** (3 / 12), 0.3)):
        for dc in (-9, 0, 8):
            x += saw(f, d, dc) * g
    x = sweep_filt(x, hi_curve=lambda u: 1800 * (1 - u) ** 2 + 180)
    env = np.minimum(1, np.arange(n) / (0.06 * SR)) * expdec(n, 1.6)
    x = soft_clip(_norm(x) * env * 1.4, 2.2)
    return _norm(np.stack([x, np.roll(x, 300)], 1), 0.95)


def whoosh(d=1.1, up=True, pan_from=-0.6, pan_to=0.6):
    n = int(d * SR)
    x = noise(d)
    c = (lambda u: 300 + 5000 * u ** 1.5) if up else (lambda u: 5300 - 5000 * u ** 0.7)
    x = sweep_filt(x, lo_curve=lambda u: c(u) * 0.5, hi_curve=lambda u: c(u) * 1.6)
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    x = _norm(x * env, 0.9)
    pan = np.linspace(pan_from, pan_to, n)
    return np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.4


def riser(d=3.0):
    n = int(d * SR)
    x = noise(d)
    x = sweep_filt(x, lo_curve=lambda u: 200 + 4000 * u ** 2, hi_curve=lambda u: 900 + 9000 * u ** 2)
    tone = sine_sweep(110, 880, d) * 0.25 + sine_sweep(55, 440, d) * 0.2
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * np.cumsum(np.linspace(3, 18, n)) / SR)
    env = (np.arange(n) / n) ** 2.2
    return _norm((x * 0.8 + tone) * trem * env, 0.9)


def shovel():
    d = 0.75
    n = int(d * SR)
    stab = filt(noise(d), lo=1200, hi=6500) * adsr(n, 0.004, 0.18, 0.0, 0.05)
    grit = np.zeros(n)
    for _ in range(140):
        i = rng.integers(0, int(0.32 * SR))
        g = rng.uniform(0.2, 1)
        grit[i:i + 60] += rng.standard_normal(60) * g * np.exp(-np.arange(60) / 12)
    grit = filt(grit, lo=1800, hi=9000)
    toss = filt(noise(d), lo=120, hi=900) * np.concatenate([np.zeros(int(0.42 * SR)), adsr(n - int(0.42 * SR), 0.01, 0.25, 0.0, 0.05)])
    thud = sine_sweep(120, 60, d) * np.concatenate([np.zeros(int(0.45 * SR)), expdec(n - int(0.45 * SR), 0.05)])
    return _norm(stab * 0.9 + grit * 0.6 + toss * 0.7 + thud * 0.6, 0.9)


def cave_in(d=2.6):
    n = int(d * SR)
    rumble = filt(brown(d), hi=140) * (adsr(n, 0.08, 0.6, 0.55, 1.2, 0.6))
    crack = filt(noise(d), lo=600, hi=4000) * expdec(n, 0.05) * 0.7
    debris = np.zeros(n)
    for k in range(900):
        tt_ = rng.exponential(0.55)
        i = int(min(d - 0.05, 0.05 + tt_) * SR)
        g = rng.uniform(0.1, 1) * np.exp(-tt_ * 1.2)
        L = rng.integers(40, 260)
        debris[i:i + L] += rng.standard_normal(L)[: n - i] * g * np.exp(-np.arange(L) / (L / 4))[: n - i]
    debris = filt(debris, lo=500, hi=7000)
    thumps = filt(noise(d), hi=300) * 0
    for k in range(9):
        i = int(rng.uniform(0.05, 1.4) * SR)
        L = int(0.12 * SR)
        thumps[i:i + L] += (sine_sweep(110, 55, 0.12) * expdec(L, 0.03))[: n - i] * rng.uniform(0.4, 1)
    x = rumble * 1.1 + crack + debris * 0.55 + thumps * 0.7
    return np.stack([_norm(x, 0.95), _norm(np.roll(x, 400), 0.95)], 1)


def wood_knock(gain=1.0, pitch=1.0):
    d = 0.4
    n = int(d * SR)
    tt_ = t(d)
    x = np.zeros(n)
    for f, a, tau in ((190, 1.0, 0.09), (430, 0.6, 0.06), (720, 0.4, 0.04), (1180, 0.25, 0.025), (2300, 0.15, 0.012)):
        x += a * np.sin(2 * np.pi * f * pitch * tt_) * expdec(n, tau)
    x += filt(noise(d), lo=1500, hi=8000) * expdec(n, 0.003) * 0.6
    return _norm(x, 0.9) * gain


def hammering(count=4, gap=0.32):
    out = np.zeros(int((count * gap + 0.5) * SR))
    for k in range(count):
        s = wood_knock(rng.uniform(0.8, 1.0), rng.uniform(0.92, 1.08))
        i = int(k * gap * SR)
        out[i:i + len(s)] += s
    return out


def muffled_steps(count=6, gap=0.55):
    d = count * gap + 0.4
    out = np.zeros(int(d * SR))
    for k in range(count):
        L = int(0.22 * SR)
        s = filt(noise(0.22), hi=160) * expdec(L, 0.035) * 1.4 + sine_sweep(85, 45, 0.22) * expdec(L, 0.05)
        i = int((k * gap + rng.uniform(-0.03, 0.03)) * SR)
        out[i:i + L] += s * (0.75 if k % 2 else 1.0)
    return _norm(out, 0.9)


def crawl_drag(d=2.2, pushes=3):
    n = int(d * SR)
    x = filt(brown(d) * 0.5 + noise(d) * 0.5, lo=250, hi=2200)
    env = np.zeros(n)
    for k in range(pushes):
        c = (k + 0.5) / pushes
        env += np.exp(-((np.linspace(0, 1, n) - c) ** 2) / (2 * (0.33 / pushes) ** 2))
    grit = filt(noise(d), lo=2500, hi=8000) * (rng.random(n) > 0.995)
    return _norm(x * env + grit * 0.3 * env, 0.8)


def bucket_drag(d=1.6):
    n = int(d * SR)
    scrape = filt(noise(d), lo=700, hi=3500) * (0.55 + 0.45 * np.sin(2 * np.pi * 9 * t(d)) ** 2)
    ring = (np.sin(2 * np.pi * 1240 * t(d)) + 0.6 * np.sin(2 * np.pi * 2930 * t(d))) * 0.05
    env = adsr(n, 0.08, 0.3, 0.8, 0.4, d - 0.8)
    clank = (np.sin(2 * np.pi * 860 * t(d)) + 0.5 * np.sin(2 * np.pi * 2210 * t(d))) * expdec(n, 0.12) * 0.5
    return _norm(scrape * env + ring * env + clank, 0.85)


def breath(d=1.4, inhale=True):
    n = int(d * SR)
    x = filt(noise(d), lo=450, hi=2600)
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** (1.5 if inhale else 0.8)
    return _norm(x * e, 0.5)


def heartbeat(bpm=70, d=4.0, gain=1.0):
    n = int(d * SR)
    out = np.zeros(n)
    beat = 60 / bpm
    for k in range(int(d / beat) + 1):
        for off, g in ((0, 1.0), (0.16, 0.65)):
            i = int((k * beat + off) * SR)
            L = int(0.25 * SR)
            if i >= n:
                continue
            s = sine_sweep(62, 38, 0.25) * expdec(L, 0.045) * g
            out[i:i + L] += s[: n - i]
    return _norm(soft_clip(out, 1.3), 0.95) * gain


def tick(d=0.06):
    n = int(d * SR)
    return _norm(filt(noise(d), lo=3000, hi=9000) * expdec(n, 0.006), 0.6)


def alarm(d=2.4, f1=740, f2=590, rate=0.4):
    n = int(d * SR)
    tt_ = t(d)
    sel = (np.floor(tt_ / rate) % 2).astype(bool)
    fr = np.where(sel, f2, f1)
    ph = np.cumsum(fr) / SR
    x = np.sign(np.sin(2 * np.pi * ph)) * 0.6 + np.sin(2 * np.pi * ph * 2) * 0.3
    x = filt(x, lo=300, hi=2600)
    return _norm(x * adsr(n, 0.05, 0.1, 1.0, 0.4, d - 0.6), 0.7)


def creak(d=1.3):
    """Friction stick-slip door creak."""
    n = int(d * SR)
    rate = 55 + 60 * np.sin(np.pi * np.linspace(0, 1, n)) + 15 * np.sin(2 * np.pi * 3 * t(d))
    ph = np.cumsum(rate) / SR
    pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(float) * rng.uniform(0.5, 1, n)
    x = np.zeros(n)
    for f, q in ((620, 0.010), (1420, 0.006), (2650, 0.004)):
        L = int(0.03 * SR)
        k = np.sin(2 * np.pi * f * np.arange(L) / SR) * np.exp(-np.arange(L) / (q * SR))
        x += np.convolve(pulses, k)[:n]
    return _norm(x * adsr(n, 0.05, 0.2, 0.9, 0.3, d - 0.55), 0.7)


def breakthrough(d=2.0):
    x = cave_in(d) * 0.6
    w = whoosh(d, up=True, pan_from=0, pan_to=0)
    return x + w[: len(x)] * 0.7


def wind(d):
    l = filt(pink(d), lo=80, hi=900)
    r = filt(pink(d), lo=80, hi=900)
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * t(d) / 7.0 + 1) ** 2
    return np.stack([_norm(l) * sw, _norm(r) * sw[::-1]], 1) * 0.6


# ---------------------------------------------------------------- music
NOTE = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name, octv):
    return NOTE[name] * 2 ** (octv - 4)


def pad(chord, d, cutoff=900, att=1.2, rel=1.5):
    n = int(d * SR)
    L = np.zeros(n)
    R = np.zeros(n)
    for f in chord:
        for dc, side in ((-8, 0), (7, 1), (-3, 0), (4, 1)):
            s = saw(f, d, dc)
            if side == 0:
                L += s
            else:
                R += s
    L = filt(L, lo=60, hi=cutoff)
    R = filt(R, lo=60, hi=cutoff)
    e = adsr(n, att, 0.5, 0.85, rel, max(0, d - att - 0.5 - rel))
    return np.stack([_norm(L) * e, _norm(R) * e], 1)


def pluck(f, d=1.2, bright=1.0):
    n = int(d * SR)
    tt_ = t(d)
    x = np.zeros(n)
    for h in range(1, 9):
        x += np.sin(2 * np.pi * f * h * tt_) * (1 / h ** 1.3) * expdec(n, 0.45 / (h ** 0.5 * bright))
    return _norm(x * adsr(n, 0.003, 0.05, 1.0, 0.1, d), 0.6)


def piano(f, d=4.0):
    n = int(d * SR)
    tt_ = t(d)
    x = np.zeros(n)
    for h, a in ((1, 1), (2, 0.5), (3, 0.28), (4, 0.15), (5, 0.08), (6, 0.05)):
        inh = 1 + 0.0004 * h * h
        x += a * np.sin(2 * np.pi * f * h * inh * tt_) * expdec(n, 1.6 / h ** 0.6)
    x += filt(noise(d), lo=2000) * expdec(n, 0.004) * 0.08
    return _norm(x, 0.7)


def kick(d=0.5):
    n = int(d * SR)
    return _norm(sine_sweep(120, 42, d) * expdec(n, 0.12) + filt(noise(d), lo=2000) * expdec(n, 0.003) * 0.2, 0.9)
