"""Final cinema audio pass, step 1: bar-edit the supplied orchestral score (sfx_real/music_raw.mp3, 62.4 s, ~110 BPM 4/4)
into sfx_real/music_score.wav = exactly 52.000 s (2,496,000 samples), 48 kHz / 24-bit stereo. No time-stretching: every
splice joins two source downbeats with a phase-aligned 60 ms equal-power crossfade that ends on the downbeat transient.

Source map (measured): S1 pizzicato 0-13.46 s (6 bars after a pickup), S2 driving cello 13.46-33.07 (9 bars),
S3 bright atmospheric build 33.07-43.72 (5 bars, ~112.5 BPM), S4 climax 43.72-56.82 (6 bars) + resolved final chord 56.82-59.0.
Edit (out = reel time):
  S1 minus one bar           -> the S2 pickup lands after "...behind your wall." and the drive carries "Until it hits the rim"
  S2 stops into the f444 0.35 s drop, re-enters on its bar-2 downbeat exactly on the washout (the silence resets the grid)
  S2 -> S3 continuous source; S3 plus one repeated bar (6 bars) carries B6/B7
  S4 climax hits on the jet ignition (f1350), 3 climax bars swell through the lights-up, final chord lands at ~f1548
  python music_bar_edit.py            (writes music_score.wav + _temp/g5d/music_edit_report.json; never touches music_raw.mp3)"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
import librosa

SRC = r"D:\3d shorts\dam\audio\sfx_real\music_raw.mp3"
DST = r"D:\3d shorts\dam\audio\sfx_real\music_score.wav"
WORK = r"D:\3d shorts\_temp\g5d"; os.makedirs(WORK, exist_ok=True)
FF = r"D:\ffmpeg\bin\ffmpeg.exe"; SR = 48000; N = 52 * SR; FPS = 30
XF = 0.060                                    # equal-power crossfade length (s)
PRE = 0.008                                   # ...ending 8 ms before the downbeat transient
sec = lambda f: (f - 1) / FPS
T_DROP1 = sec(444)                            # mixer: music silent [T-0.35, T]

def decode():
    raw = subprocess.run([FF, "-v", "error", "-i", SRC, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(np.float64)

def grid(x):
    """beat track, refine beats to onset peaks, fit one straight grid per section (S1+S2, S3, S4) -> downbeat times"""
    y = librosa.resample(x.mean(1), orig_sr=SR, target_sr=22050); H = 128
    oenv = librosa.onset.onset_strength(y=y, sr=22050, hop_length=H)
    _, bt = librosa.beat.beat_track(onset_envelope=oenv, sr=22050, hop_length=256 // 2, units="time", tightness=400)
    t_env = librosa.frames_to_time(np.arange(len(oenv)), sr=22050, hop_length=H)
    ref = []
    for b in bt:                                                  # nearest strong onset within +-35 ms, else keep the tracker beat
        w = (t_env > b - 0.035) & (t_env < b + 0.035); k = np.argmax(np.where(w, oenv, -1))
        ref.append(t_env[k] if oenv[k] > 1.5 * np.median(oenv) else b)
    ref = np.array(ref)
    a0 = int(np.argmin(np.abs(ref - 13.456)))                    # anchor: S2 downbeat (strong off-beat pickup at 13.15 leads into it)
    idx = np.arange(len(ref)) - a0                               # downbeats = idx % 4 == 0 (matches the climax accent at 43.72)
    secs = {"S12": ((1.0, 33.2), -24, 36), "S3": ((33.0, 43.9), 36, 56), "S4": ((43.6, 57.0), 56, 80)}
    DB, fit = {}, {}
    for name, ((t0, t1), i0, i1) in secs.items():
        sel = (ref >= t0) & (ref <= t1)
        p = np.polyfit(idx[sel], ref[sel], 1); keep = np.abs(ref[sel] - np.polyval(p, idx[sel])) < 0.03   # robust refit
        p = np.polyfit(idx[sel][keep], ref[sel][keep], 1)
        fit[name] = dict(period=p[0], bpm=60 / p[0], resid_ms=1000 * float(np.sqrt(np.mean((ref[sel][keep] - np.polyval(p, idx[sel][keep])) ** 2))))
        DB[name] = []
        for i in range(i0, i1 + 1, 4):                            # the real (onset-refined) downbeat if it agrees with the grid, else the grid
            v = float(np.polyval(p, i)); h = np.where(idx == i)[0]
            DB[name].append(float(ref[h[0]]) if len(h) and abs(ref[h[0]] - v) < 0.03 else v)
    return DB, fit

FEAT = {}
def feats(x):
    y = librosa.resample(x.mean(1), orig_sr=SR, target_sr=22050)
    C = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=512)
    M = librosa.power_to_db(librosa.feature.melspectrogram(y=y, sr=22050, hop_length=512, n_mels=48))
    FEAT.update(C=C, M=M, hz=22050 / 512)
def ctx(t, a, b):
    i0, i1 = int((t + a) * FEAT["hz"]), int((t + b) * FEAT["hz"])
    c = FEAT["C"][:, i0:i1].mean(1); m = FEAT["M"][:, i0:i1].mean(1); return c / (np.linalg.norm(c) + 1e-9), m
def splice_cost(a, b, beat):
    """play source up to downbeat a, continue from downbeat b: what follows b should sound like what followed a, and the
    bar we leave (before a) should sound like the bar before b (harmony = chroma cosine, timbre/level = mel dB)"""
    ca, ma = ctx(a, 0, 2 * beat); cb, mb = ctx(b, 0, 2 * beat); pa, qa = ctx(a, -2 * beat, 0); pb, qb = ctx(b, -2 * beat, 0)
    return float((1 - ca @ cb) + (1 - pa @ pb) + 0.01 * (np.abs(ma - mb).mean() + np.abs(qa - qb).mean()))

def align(x, a, b, lim=0.006):
    """micro phase alignment (+-6 ms) of B's pre-downbeat crossfade window to A's, on < 400 Hz content (no comb / flam)"""
    lo = ss.sosfiltfilt(ss.butter(4, 400, "low", fs=SR, output="sos"), x.mean(1))
    n = int(XF * SR); L = int(lim * SR); A = lo[int(a * SR) - n:int(a * SR)]
    best, bk = -2, 0
    for k in range(-L, L + 1, 4):
        B = lo[int(b * SR) - n + k:int(b * SR) + k]; c = A @ B / (np.linalg.norm(A) * np.linalg.norm(B) + 1e-12)
        if c > best: best, bk = c, k
    return bk / SR, best

def main():
    x = decode(); print("source %.3f s, float peak %.2f dBFS" % (len(x) / SR, 20 * np.log10(np.abs(x).max())))
    DB, fit = grid(x); feats(x)
    for k, v in fit.items(): print("grid %-3s %.3f BPM  beat %.4f s  resid %.1f ms" % (k, v["bpm"], v["period"], v["resid_ms"]))
    D12, D3, D4 = DB["S12"], DB["S3"], DB["S4"]                 # D12[0..15]: S1 = bars 0-5, S2 = bars 6-14, D12[15] == S3 start
    b12, b3, b4 = fit["S12"]["period"], fit["S3"]["period"], fit["S4"]["period"]
    # -- choose the edits by continuity cost
    s1 = {r: splice_cost(D12[r], D12[r + 1], b12) for r in (1, 2, 3, 4)}            # drop S1 bar r (keep the opening bar and the S2 pickup bar)
    r = min(s1, key=s1.get)
    s3 = {j: splice_cost(D3[j + 1], D3[j], b3) for j in (0, 1, 2, 3)}               # repeat S3 bar j (keep the run-up bar into the climax)
    j = min(s3, key=s3.get)
    c4 = {}
    for p in range(1, 5):                                                            # climax: bar 0, bar p, bar q, then the final chord (D4[6])
        for q in range(p + 1, 6):
            c = (splice_cost(D4[1], D4[p], b4) if p != 1 else 0) + (splice_cost(D4[p + 1], D4[q], b4) if q != p + 1 else 0) \
                + (splice_cost(D4[q + 1], D4[6], b4) if q != 5 else 0)
            c4[(p, q)] = c
    pq = min(c4, key=c4.get)
    print("S1 drop-bar costs", {k: round(v, 3) for k, v in s1.items()}, "-> drop bar", r)
    print("S3 repeat-bar costs", {k: round(v, 3) for k, v in s3.items()}, "-> repeat bar", j)
    print("S4 bar choices", {str(k): round(v, 3) for k, v in sorted(c4.items(), key=lambda kv: kv[1])[:5]}, "-> bars 0,%d,%d + final" % pq)

    # -- segment list: source bars played back-to-back (contiguous bars merged); every joint is a downbeat splice
    p, q = pq
    S2_RE = D12[7]                                                                   # S2 bar-2 downbeat = re-entry on the washout
    endA = T_DROP1 - 0.35                                                            # part A stops into the f444 drop
    A_bars = [(0.0, D12[r]), (D12[r + 1], D12[r + 1] + endA - D12[r])]
    B_bars = [(S2_RE, D3[j + 1]), (D3[j], D4[0]), (D4[0], D4[1]), (D4[p], D4[p + 1]), (D4[q], D4[q + 1]), (D4[6], None)]
    def merge(bars):
        m = []
        for s, e in bars:
            if m and m[-1][1] is not None and abs(m[-1][1] - s) < 1e-6: m[-1] = (m[-1][0], e)
            else: m.append((s, e))
        return m
    T_B = T_DROP1 + 0.006                                                            # S2_RE lands 6 ms after the drop gate reopens
    out = np.zeros((N + SR, 2)); MAP = []
    n = int(XF * SR); pre = int(PRE * SR); t = np.linspace(0, np.pi / 2, n)[:, None]; fin, fout = np.sin(t), np.cos(t)
    def place(segs, t0, fade_in):
        pos = t0; prev_end = None; joints = []
        for i, (s, e) in enumerate(segs):
            dk = 0.0
            if i:
                dk, corr = align(x, prev_end, s)
            s2 = s + dk; dur = (e - s) if e is not None else (N / SR - pos)
            o0 = int(round(pos * SR)); i0 = int(round(s2 * SR)); m_ = min(int(round(dur * SR)), N - o0)
            if i == 0 and fade_in:                                                   # restart after the drop: 40 ms equal-power fade-in onto the downbeat
                k = int(0.040 * SR); tt = np.linspace(0, np.pi / 2, k)[:, None]; out[o0 - k:o0] += x[i0 - k:i0] * np.sin(tt)
            if i:                                                                    # crossfade window [joint-60 ms, joint): A's bar end out, B's pre-downbeat in
                # correlation-compensated equal-power fade (a^2 + b^2 + 2*rho*a*b = 1: constant power, no +3 dB bump on
                # correlated material), window ends PRE ms before the downbeat so B's transient is never split
                a = int(round(prev_end * SR)) - pre; b0 = i0 - pre; XA = x[a - n:a]; XB = x[b0 - n:b0]
                rho = float(np.clip((XA * XB).sum() / (np.sqrt((XA ** 2).sum() * (XB ** 2).sum()) + 1e-12), 0, 1))
                ga, gb = fout, fin; nrm = np.sqrt(ga ** 2 + gb ** 2 + 2 * rho * ga * gb)
                out[o0 - pre - n:o0 - pre] = XA * (ga / nrm) + XB * (gb / nrm); out[o0 - pre:o0] = x[i0 - pre:i0]
                joints.append(dict(out_s=round(pos, 4), out_frame=round(pos * FPS + 1, 1), from_src=round(prev_end, 4), to_src=round(s2, 4),
                                   micro_ms=round(dk * 1000, 2), lf_corr=round(corr, 3), rho=round(rho, 3)))
            out[o0:o0 + m_] += x[i0:i0 + m_]; MAP.append((pos, s2, dur))
            prev_end = s2 + dur; pos += dur
        return joints
    jA = place(merge(A_bars), 0.0, False)
    a1 = int(round(endA * SR)); out[a1 - n:a1] *= fout; out[a1:int(round(T_B * SR)) - int(0.040 * SR)] = 0
    jB = place(merge(B_bars), T_B, True)
    y = out[:N].copy()
    def out_of(src, after=0.0):                                                      # first out time at which a source instant plays
        for o, s, d in MAP:
            if s - 0.02 <= src < s + d and o >= after: return o + src - s
    # -- level: constant gain so the sample peak sits at -1 dBFS (mixer re-levels by short-term median anyway)
    g = 10 ** (-1 / 20) / np.abs(y).max(); y *= g
    sf.write(DST, y, SR, subtype="PCM_24")
    # -- report
    joints = jA + jB
    events = dict(S2_downbeat=out_of(D12[6]), washout_reentry=out_of(S2_RE, 10), S3_start=out_of(D3[0]),
                  climax_hit=out_of(D4[0]), final_chord=out_of(D4[6]))
    for k, v in list(events.items()): events[k] = dict(s=round(v, 3), frame=round(v * FPS + 1, 1))
    rep = dict(fit=fit, drop_S1_bar=r, repeat_S3_bar=j, climax_bars=[0, p, q, "final"], joints=joints, events=events,
               gain_db=round(20 * np.log10(g), 2), samples=len(y))
    json.dump(rep, open(os.path.join(WORK, "music_edit_report.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))

if __name__ == "__main__":
    main()
