"""Gate 5b cinema mix: REAL recorded / studio-generated stems only (no synthesis of any kind in this file).
Loads every slot from D:/3d shorts/dam/audio/sfx_real/, frame-locks each event to the baked animation, mixes under the LOCKED
studio VO blend (sample-locked 70 % dam_vo-enhanced-v2 + 30 % dam_vo, broadcast finished) with phone-speaker / low-volume retention targets, masters to -14.2 LUFS / TP <= -1.0 dBTP, 15 ms loop fades,
exactly 52.000 s (1560 frames @ 30 fps). No low-pass anywhere: natural transient air up to 14-16 kHz is preserved.
  python mix_cinema_audio.py --check            list slots, report missing files (exit 2 if any)
  python mix_cinema_audio.py                    full mix -> D:/3d shorts/dam/audio/dam_audio_master.wav (needs music_score.wav)
  python mix_cinema_audio.py --no-music-preview SFX + VO test mix -> _temp/g5b_audio/preview_no_music.wav (master untouched)"""
import os, sys, json, math, subprocess
from fractions import Fraction
import numpy as np, soundfile as sf, scipy.signal as ss
from scipy.ndimage import uniform_filter1d, minimum_filter1d
SR, FPS, NFR = 48000, 30, 1560; N = NFR * SR // FPS
D = r"D:\3d shorts"; SFX = os.path.join(D, "dam", "audio", "sfx_real"); VO_PATH = os.path.join(D, "dam", "dam_vo.wav")
MASTER = os.path.join(D, "dam", "audio", "dam_audio_master.wav"); STEMS = os.path.join(D, "_temp", "g5b_audio"); os.makedirs(STEMS, exist_ok=True)
VO_ENH_PATH = os.path.join(D, "dam", "dam_vo-enhanced-v2.wav"); VO_BLEND = 0.70        # Adobe Podcast take share of the blend
FF = r"D:\ffmpeg\bin\ffmpeg.exe"
TARGET_LUFS, TP_CEIL = -14.2, -1.0
MUSIC_KEEP = 0.25                                  # share of the score's slow macro dynamics kept by the music rider
rng = np.random.default_rng(20261203)
LOG = []
def log(*a): print("[cine]", *a, flush=True); LOG.append(" ".join(str(x) for x in a))

# ------------------------------------------------------------------------------------------------ slots (frames = dm_anim truth)
IMPACTS = [13 + 11 * i for i in range(8)]          # boulder impacts as keyed in dm_anim (director list f13/24/38/52/68/84 snapped to these)
PLUGS = [238 + 9 * k for k in range(6)]            # clay plugs land
ARROWS = [848 + 13 * k for k in range(8)]          # pressure arrows build
WHOOSH = [1, 205, 518, 708, 1043, 1220, 1412]      # camera transitions
BOOMS = [135, 444, 815, 1004, 1150, 1355]          # story twists (no f1515 hit: the switch-click cascade flows straight into the final chord)
# name: list of events (frame, align, gain_dB_rel_slot, semitones, end_frame or None) + slot level (dB under VO speech) + ducking
SLOTS = {
    "amb_river":             dict(level=-14, kind="bed"),
    "sfx_boulder_splash":    dict(level=-8, ev=[(f, "onset", 0 if i == 0 else -2.5, rng.uniform(-1.5, 1.5) if i else 0.0, None) for i, f in enumerate(IMPACTS)]),
    "sfx_jet_rush":          dict(level=-9, ev=[(135, "onset", 0, 0, 214)], ramp=[(135, -6), (170, -2), (205, 0), (214, 0)], duck=True),
    "sfx_clay_pack":         dict(level=-9, ev=[(f, "onset", -1 if k % 2 else 0, rng.uniform(-1.2, 1.2), None) for k, f in enumerate(PLUGS)]),
    "sfx_washout_avalanche": dict(level=-7, ev=[(444, "peak", 0, 0, 500)]),
    "sfx_stone_slide":       dict(level=-9, ev=[(514, "onset", 0, 0, 565)]),
    "sfx_pressure_tick":     dict(level=-11, ev=[(f, "onset", 0.4 * k, float(k), None) for k, f in enumerate(ARROWS)]),
    "sfx_concrete_crack":    dict(level=-6, ev=[(1004, "onset", 0, 0, None)]),
    "sfx_concrete_lock":     dict(level=-7, ev=[(1088, "onset", -7, 1.0, None), (1186, "onset", 0, 0, None)]),
    "sfx_metal_gate":        dict(level=-9, ev=[(1242, "onset", 0, 0, 1345)], ramp=[(1242, 0), (1318, 0), (1325, -8), (1345, -8)], duck=True),   # groan clears "and deep pressure"
    "sfx_roaring_jet":       dict(level=-9, ev=[(1350, "onset", 0, 0, None)], ramp=[(1350, 0), (1380, 0), (1420, -3), (1560, -4)], duck=True, sustained=True),
    "sfx_turbine_power":     dict(level=-10, ev=[(1410, "onset", 0, 0, None)], duck=True),            # plays out its own smooth fade (~f1521)
    "sfx_lights_up":         dict(level=-10, ev=[(1505, "onset", 0, 0, None)]),
    "sfx_whoosh":            dict(level=-13, ev=[(f, "start" if f == 1 else "peak", 0, rng.uniform(-2, 2), None) for f in WHOOSH]),
    "sfx_boom_hit":          dict(level=-6, ev=[(f, "onset", 0, 0, None) for f in BOOMS]),
    "music_score":           dict(level=-11, kind="music"),
}
def path_of(slot): return os.path.join(SFX, slot + ".wav")

def check():
    miss = [s for s in SLOTS if not os.path.exists(path_of(s))]
    for s in SLOTS:
        p = path_of(s)
        print("  %-24s %s" % (s + ".wav", ("%.2f s" % sf.info(p).duration) if os.path.exists(p) else "MISSING"))
    return miss

# ------------------------------------------------------------------------------------------------ DSP helpers (processing only)
def sec(f): return (f - 1) / FPS
def db(x): return 10 ** (np.asarray(x, float) / 20.0)
def load(p):
    x, sr = sf.read(p, dtype="float64", always_2d=True)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    x = x[:, :2]
    if sr != SR:
        fr = Fraction(SR, sr).limit_denominator(1000); x = ss.resample_poly(x, fr.numerator, fr.denominator, axis=0)
    x = ss.sosfiltfilt(ss.butter(2, 25, "high", fs=SR, output="sos"), x, axis=0)      # subsonic / DC cleanup only
    return x
def repitch(x, st):
    if abs(st) < 0.05: return x
    fr = Fraction(2 ** (-st / 12)).limit_denominator(400)                              # resample = varispeed pitch shift
    return ss.resample_poly(x, fr.numerator, fr.denominator, axis=0)
def env(x, win=0.01): return np.sqrt(uniform_filter1d((x ** 2).mean(1), max(1, int(win * SR))))
def onset(x): e = env(x); return int(np.argmax(e > 0.3 * e.max()))
def peak(x): return int(np.argmax(env(x, 0.03)))
KB1, KA1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
KB2, KA2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
def kw(x): return ss.lfilter(KB2, KA2, ss.lfilter(KB1, KA1, x, axis=0), axis=0)
def ms_blocks(x, win, hop=0.1):
    y = kw(x); ms = np.maximum(uniform_filter1d((y ** 2).sum(1), int(win * SR), mode="constant"), 0.0)
    c = np.arange(int(win * SR) // 2, len(ms) - int(win * SR) // 2, int(hop * SR)); return ms[c], c
def lufs(x):
    z, _ = ms_blocks(x, 0.4); l = -0.691 + 10 * np.log10(z + 1e-15); z1 = z[l > -70]
    if not len(z1): return -99.0
    rel = -0.691 + 10 * np.log10(z1.mean()) - 10; z2 = z1[(-0.691 + 10 * np.log10(z1 + 1e-15)) > rel]
    return -0.691 + 10 * np.log10(z2.mean())
def momentary(x): z, c = ms_blocks(x, 0.4); return -0.691 + 10 * np.log10(z + 1e-15), c
def shortterm(x): z, c = ms_blocks(x, 3.0); return -0.691 + 10 * np.log10(z + 1e-15), c
def tp(x): return 20 * np.log10(np.abs(ss.resample_poly(x, 4, 1, axis=0)).max() + 1e-15)
def smooth_ar(x, a, r):
    y = np.empty_like(x); s = 0.0; ka, kr = math.exp(-48 / (a * SR)), math.exp(-48 / (r * SR))
    for i in range(0, len(x), 48):
        v = x[i]; k = ka if v > s else kr; s = v + (s - v) * k; y[i:i + 48] = s
    return y
def fauto(points):
    p = np.array(points, float); return np.interp(np.arange(N) / SR, (p[:, 0] - 1) / FPS, p[:, 1])
def duck2(x, depth_lo, depth_hi, act, xo=600):
    lo = ss.sosfiltfilt(ss.butter(4, xo, "low", fs=SR, output="sos"), x, axis=0); hi = x - lo
    return lo * db(depth_lo * act)[:, None] + hi * db(depth_hi * act)[:, None]
def limiter(x, ceil_db, look=0.003):
    up = ss.resample_poly(x, 4, 1, axis=0); pk = np.abs(up).max(1); g = np.minimum(1.0, db(ceil_db) / np.maximum(pk, 1e-12))
    w = int(look * SR * 4); g = minimum_filter1d(g, 2 * w + 1); g = uniform_filter1d(g, w); g = g.reshape(-1, 4).min(1)[:len(x)]
    return x * g[:, None], 20 * np.log10(g.min())

# ------------------------------------------------------------------------------------------------ studio VO (sample-locked blend + broadcast finish)
def xlag(a, b, maxlag=4800):
    """b ~= a delayed by the returned (fractional) lag; speech band 150-4k, parabolic peak interpolation"""
    bp = ss.butter(4, [150, 4000], "band", fs=SR, output="sos"); A = ss.sosfiltfilt(bp, a); B = ss.sosfiltfilt(bp, b)
    c = ss.correlate(A, B, mode="full", method="fft"); lags = np.arange(-len(B) + 1, len(A)); k = np.abs(lags) <= maxlag
    c, lags = c[k], lags[k]; i = int(np.argmax(np.abs(c))); y0, y1, y2 = np.abs(c[i - 1:i + 2])
    d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
    return -(lags[i] + d), int(np.sign(c[i])), float(c[i] / np.sqrt((A ** 2).sum() * (B ** 2).sum()))
def frac_advance(x, s):
    """x[n + s] for fractional s: linear-phase FFT shift on a zero-padded copy (no wrap-around, no filtering)"""
    n = len(x); nf = 1 << int(np.ceil(np.log2(n + 4 * SR))); X = np.fft.rfft(np.pad(x, (0, nf - n)))
    return np.fft.irfft(X * np.exp(2j * np.pi * np.fft.rfftfreq(nf) * s), nf)[:n]
def speech_rms(x, ref):
    e = uniform_filter1d(ref ** 2, int(0.03 * SR)); m = e > np.percentile(e, 60); return float(np.sqrt((x[m] ** 2).mean()))
def studio_vo(vo):
    enh, esr = sf.read(VO_ENH_PATH, dtype="float64", always_2d=True); enh = enh.mean(1)
    if esr != SR:
        fr = Fraction(SR, esr).limit_denominator(1000); enh = ss.resample_poly(enh, fr.numerator, fr.denominator)
    enh = np.pad(enh, (0, max(0, N - len(enh))))[:N]
    lag0, pol, r0 = xlag(vo, enh); enh = pol * frac_advance(enh, lag0)                 # undo the enhancer's delay / polarity
    lag1, _, r1 = xlag(vo, enh); lag1 = lag1                                           # residual after alignment
    drift = [xlag(vo[i:i + 8 * SR], enh[i:i + 8 * SR], 480)[0] for i in range(0, N - 8 * SR + 1, 9 * SR)]
    log("VO align: enhanced take delayed %+.3f samples (%.4f ms), polarity %+d, speech-band corr %.3f -> residual %+.3f samples, "
        "per-8 s windows %s samples, corr %.3f" % (lag0, 1000 * lag0 / SR, pol, r0, lag1, " ".join("%+.2f" % v for v in drift), r1))
    g_e = speech_rms(vo, vo) / speech_rms(enh, vo)                                     # loudness-match before the 70/30 blend
    x = VO_BLEND * enh * g_e + (1 - VO_BLEND) * vo
    f, Pb = ss.welch(x, SR, nperseg=4096); _, Pe = ss.welch(enh * g_e, SR, nperseg=4096); _, Po = ss.welch(vo, SR, nperseg=4096)
    coh = (VO_BLEND * np.sqrt(Pe) + (1 - VO_BLEND) * np.sqrt(Po)) ** 2; band = (f > 80) & (f < 12000)
    dev = 10 * np.log10(Pb[band] / coh[band])
    log("VO blend 70/30 (enhanced +%.2f dB level-matched): blend vs fully-coherent sum 80 Hz-12 kHz: median %.2f dB, worst bin %.2f dB at %.0f Hz (comb notch would be < -6 dB)"
        % (20 * np.log10(g_e), np.median(dev), dev.min(), f[band][np.argmin(dev)]))
    # 1) 75 Hz high-pass (zero-phase: nothing moves in time)
    x = ss.sosfiltfilt(ss.butter(2, 75, "high", fs=SR, output="sos"), x)
    # 2) gentle split-band de-esser 6.5-8 kHz: 3:1 above the 92nd percentile of the sibilant envelope, <= 5 dB, 1 ms attack / 60 ms release
    sib = ss.sosfiltfilt(ss.butter(2, [6500, 8000], "band", fs=SR, output="sos"), x); rest = x - sib
    es = 10 * np.log10(uniform_filter1d(sib ** 2, int(0.005 * SR)) + 1e-14); spk = uniform_filter1d(x ** 2, int(0.03 * SR)) > np.percentile(uniform_filter1d(x ** 2, int(0.03 * SR)), 60)
    thr = np.percentile(es[spk], 92); gr_s = np.clip((es - thr) * (1 - 1 / 3), 0, 5)
    gr_s = smooth_ar(gr_s, 0.001, 0.06); x = rest + sib * db(-gr_s)
    log("VO de-esser 6.5-8 kHz: active (>1 dB) %.1f %% of speech, median when active %.1f dB, max %.1f dB" % (100 * (gr_s[spk] > 1).mean(), np.median(gr_s[spk][gr_s[spk] > 1]) if (gr_s[spk] > 1).any() else 0, gr_s.max()))
    # 3) 2.5:1 soft-knee (6 dB) broadcast compressor, 10 ms RMS detector, 8 ms attack / 120 ms release; threshold solved for ~2.5 dB median GR in speech
    lvl = 10 * np.log10(uniform_filter1d(x ** 2, int(0.010 * SR)) + 1e-14)
    def gr_for(T):
        o = lvl - T; k = 6.0
        g = np.where(o <= -k / 2, 0, np.where(o >= k / 2, o * (1 - 1 / 2.5), (1 - 1 / 2.5) * (o + k / 2) ** 2 / (2 * k)))
        return smooth_ar(g, 0.008, 0.12)
    lo, hi = np.percentile(lvl[spk], 5), np.percentile(lvl[spk], 99)
    for _ in range(40):
        T = 0.5 * (lo + hi); m = np.median(gr_for(T)[spk])
        lo, hi = (T, hi) if m > 2.5 else (lo, T)
    grc = gr_for(T); x = x * db(-grc)
    log("VO compressor 2.5:1: threshold %.1f dBFS, GR in speech median %.2f dB, p90 %.2f dB, max %.2f dB" % (T, np.median(grc[spk]), np.percentile(grc[spk], 90), grc.max()))
    # level back to the original take's speech level, so every slot level / ducking threshold in this mixer stays where it was
    mv0, _ = momentary(np.stack([vo, vo], 1)); mv1, _ = momentary(np.stack([x, x], 1))
    x *= db(np.median(mv0[mv0 > -40]) - np.median(mv1[mv1 > -40]))
    return x

# ------------------------------------------------------------------------------------------------ build
def main():
    preview = "--no-music-preview" in sys.argv
    miss = check()
    if "--check" in sys.argv: sys.exit(2 if miss else 0)
    if miss and not (preview and miss == ["music_score"]):
        log("STOP: missing real stems:", ", ".join(m + ".wav" for m in miss), "-> drop them into", SFX); sys.exit(2)
    vo, vsr = sf.read(VO_PATH, dtype="float64"); assert vsr == SR and len(vo) == N, (vsr, len(vo))
    vo = studio_vo(vo); assert len(vo) == N
    VO = np.stack([vo, vo], 1)
    lv = 20 * np.log10(np.sqrt(np.maximum(uniform_filter1d(vo ** 2, int(0.03 * SR)), 0)) + 1e-9)
    act = smooth_ar(np.clip((lv + 46) / 14, 0, 1), 0.03, 0.25)                          # speech activity, fast musical release
    mv, mc = momentary(VO); spk = act[mc] > 0.6
    L_SPEECH = float(np.median(mv[spk & (mv > -40)])); log("VO speech level (momentary median) %.2f LUFS | VO integrated %.2f" % (L_SPEECH, lufs(VO)))
    BUS = {k: np.zeros((N, 2)) for k in ("bed", "fx", "duckfx", "music")}
    for slot, cfg in SLOTS.items():
        if slot == "music_score" or cfg.get("kind") == "bed": continue
        src = load(path_of(slot)); lay = np.zeros((N, 2))
        for f, align, g, st, f_end in cfg["ev"]:
            x = repitch(src, st); a = {"onset": onset, "peak": peak}.get(align, lambda _: 0)(x)
            i0 = int(round(sec(f) * SR)) - a; j0 = 0
            if i0 < 0: j0, i0 = -i0, 0
            seg = x[j0:j0 + N - i0].copy() * db(g)
            if f_end is not None:
                n_keep = max(0, int(round(sec(f_end) * SR)) - i0); fl = min(int(0.12 * SR), n_keep)
                seg = seg[:n_keep]; seg[len(seg) - fl:] *= np.linspace(1, 0, fl)[:, None] if fl else 1
            lay[i0:i0 + len(seg)] += seg
        if "ramp" in cfg: lay *= db(fauto(cfg["ramp"]))[:, None]
        # level: loudest momentary (sustained: median momentary while active) of the slot = speech level + slot level
        m, _ = momentary(lay); ref = np.median(m[m > m.max() - 10]) if cfg.get("sustained") else m.max()
        lay *= db(L_SPEECH + cfg["level"] - ref)
        BUS["duckfx" if cfg.get("duck") else "fx"] += lay
        log("%-22s %d event(s), level %+d dB vs speech (ref %.1f LUFS)" % (slot, len(cfg["ev"]), cfg["level"], ref))
    # river bed: looped real recording with equal-power crossfades, softer under B5-B8, back up for the loop seam
    rv = load(path_of("amb_river")); xf = int(2.0 * SR); bed = rv.copy()
    while len(bed) < N + xf:
        t = np.linspace(0, np.pi / 2, xf)[:, None]; bed = np.concatenate([bed[:-xf], bed[-xf:] * np.cos(t) + rv[:xf] * np.sin(t), rv[xf:]])
    bed = bed[:N]; m, _ = momentary(bed); bed *= db(L_SPEECH + SLOTS["amb_river"]["level"] - np.median(m))
    bed *= db(fauto([(1, 0), (700, 0), (760, -5), (1500, -5), (1545, -1), (1560, 0)]))[:, None]
    BUS["bed"] += bed; log("amb_river looped %.1f s source, B1-B4 %d dB / B5-B8 %d dB vs speech" % (len(rv) / SR, SLOTS["amb_river"]["level"], SLOTS["amb_river"]["level"] - 5))
    # music: sits ~-16 dB under the voice while he talks, breathes up to -11 dB in the gaps, 0.35 s drops, lights-up swell
    if not preview:
        mu = load(path_of("music_score"))
        if len(mu) < N:
            log("WARNING music_score is %.2f s (< 52 s): padded with a 1 s fade-out" % (len(mu) / SR))
            fl = min(len(mu), SR); mu[-fl:] *= np.linspace(1, 0, fl)[:, None]; mu = np.concatenate([mu, np.zeros((N - len(mu), 2))])
        mu = mu[:N]
        # slow level rider: the score's own macro dynamics (pizzicato intro vs driving cello vs climax, ~13 dB) are held to
        # MUSIC_KEEP of their size, so the "-16 under the voice" sits right in every section and the climax still grows
        ml, mc_ = momentary(mu); ok = ml > -60
        mlp = np.interp(np.arange(len(ml)), np.where(ok)[0], 10 ** (ml[ok] / 10))          # bridge the planned silences
        mls = 10 * np.log10(uniform_filter1d(mlp, int(1.5 / 0.1)) + 1e-12)
        ride = np.clip(-(1 - MUSIC_KEEP) * (mls - np.median(mls)), -12, 6)
        mu *= db(np.interp(np.arange(N), mc_, ride))[:, None]
        st_, _ = shortterm(mu); mu *= db(L_SPEECH + SLOTS["music_score"]["level"] - np.median(st_[st_ > -60]))
        g = -5.0 * act                                                                   # fast sidechain: -16 under speech, -11 in gaps
        for f_ in (444, 1004):                                                           # clean 0.35 s silence before the shock beats
            t1 = sec(f_); t0 = t1 - 0.35; tt = np.arange(N) / SR
            g = np.minimum(g, np.interp(tt, [0, t0 - 0.01, t0, t1 - 0.005, t1, N / SR], [0, 0, -80, -80, 0, 0]))
        g = g + fauto([(1, 0), (1460, 0), (1505, 2.5), (1549, 4.5), (1560, 4.5)]) * (1 - 0.5 * act)   # lights-up swell: full in the gaps, half under his words
        BUS["music"] = mu * db(g)[:, None]
    # light split-band ducking of the sustained beds only (hits stay punchy)
    BUS["bed"] = duck2(BUS["bed"], -2.0, -4.0, act); BUS["duckfx"] = duck2(BUS["duckfx"], -1.5, -4.0, act)
    BED = BUS["bed"] + BUS["fx"] + BUS["duckfx"] + BUS["music"]
    # vocal pocket: dynamic -2 dB dip 1.8-3.2 kHz on the whole music+SFX bus only while he speaks (complementary split: flat in gaps)
    pk_ = ss.sosfiltfilt(ss.butter(2, [1800, 3200], "band", fs=SR, output="sos"), BED, axis=0)
    BED = BED + pk_ * (db(-2.0 * act) - 1)[:, None]
    log("vocal pocket: 1.8-3.2 kHz -2 dB x speech activity on music+SFX bus (mean dip in speech %.2f dB)" % (-2.0 * act[act > 0.6].mean()))
    MIX = VO + BED; gain = 0.0
    for it in range(10):
        y, gr = limiter(MIX * db(gain), TP_CEIL - 0.3); L_ = lufs(y); T_ = tp(y)
        log("master iter %d: gain %+.2f dB -> %.2f LUFS, TP %.2f dBTP, max GR %.2f dB" % (it, gain, L_, T_, gr))
        if abs(L_ - TARGET_LUFS) < 0.05 and T_ <= TP_CEIL: break
        gain += TARGET_LUFS - L_
    y = np.clip(y, -1, 1); e = int(0.015 * SR); r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, e))
    y[:e] *= r[:, None]; y[-e:] *= r[::-1][:, None]; assert len(y) == N
    out = os.path.join(STEMS, "preview_no_music.wav") if preview else MASTER
    sf.write(out, y.astype(np.float32), SR, subtype="PCM_24")
    sf.write(os.path.join(STEMS, "stem_vo.wav"), (vo * db(gain)).astype(np.float32), SR, subtype="FLOAT")
    for k, x in BUS.items(): sf.write(os.path.join(STEMS, f"stem_{k}.wav"), (x * db(gain)).astype(np.float32), SR, subtype="FLOAT")
    # report
    vm, c = momentary(VO * db(gain)); bm, _ = momentary(BED * db(gain)); mm, _ = momentary(BUS["music"] * db(gain) + 1e-12)
    sp = (act[c] > 0.6) & (vm > -40); gap = vm < L_SPEECH + gain - 25                  # pauses: the voice is >25 dB down
    log("VO-minus-bed in speech: median %.1f dB, p10 %.1f dB" % (np.median((vm - bm)[sp]), np.percentile((vm - bm)[sp], 10)))
    if not preview:
        log("music vs speech level: under speech median %.1f dB, in gaps median %.1f dB" % (np.median(mm[sp]) - L_SPEECH - gain, np.median(mm[gap & (mm > -70)]) - L_SPEECH - gain))
    f_, P_ = ss.welch(BED.sum(1), SR, nperseg=8192)
    log("bed energy above 8 kHz %.2f %%, 99%% of bed energy below %.0f Hz" % (100 * P_[f_ > 8000].sum() / P_.sum(), f_[np.argmax(np.cumsum(P_) / P_.sum() > 0.99)]))
    log("final %.2f LUFS, TP %.2f dBTP, %d samples = %.4f s = %.1f frames -> %s" % (lufs(y), tp(y), len(y), len(y) / SR, len(y) / SR * FPS, out))
    r = subprocess.run([FF, "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    log("ffmpeg ebur128:", " | ".join(l.strip() for l in r.splitlines() if l.strip().startswith(("I:", "LRA:", "Peak:"))))
    json.dump(LOG, open(os.path.join(STEMS, "mix_log.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
