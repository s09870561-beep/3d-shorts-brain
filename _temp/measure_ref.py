"""Quantitative measurement of a reference short from its 30 fps frames.
Outputs in <root>/measure/: per_frame.csv, cuts.csv, moves.csv, per_second.csv, palette.csv, summary.json
Usage: python measure_ref.py <root>"""
import sys, os, glob, json, csv
import numpy as np, cv2

root = sys.argv[1]
out = os.path.join(root, "measure"); os.makedirs(out, exist_ok=True)
frames = sorted(glob.glob(os.path.join(root, "frames30", "f_*.jpg")))
FPS = 30.0
W, H = 360, 640  # analysis size (1/3 of 1080x1920)

# mask: exclude caption band (y 46-60%) and stat-text band at top (y 0-14%) from motion tracking
mask = np.full((H, W), 255, np.uint8)
mask[int(.46 * H):int(.60 * H), :] = 0
mask[:int(.14 * H), int(.25 * W):int(.75 * W)] = 0

def to_lin(c): c = c / 255.0; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def cct(rgb):  # McCamy from mean sRGB
    r, g, b = to_lin(np.array(rgb, float))
    X = .4124 * r + .3576 * g + .1805 * b; Y = .2126 * r + .7152 * g + .0722 * b; Z = .0193 * r + .1192 * g + .9505 * b
    s = X + Y + Z
    if s <= 0: return float("nan")
    x, y = X / s, Y / s; n = (x - .3320) / (.1858 - y)
    return 449 * n ** 3 + 3525 * n ** 2 + 6823.3 * n + 5520.33

rows, prev_g, prev_c, prev_h = [], None, None, None
samples = []
for i, f in enumerate(frames):
    bgr = cv2.resize(cv2.imread(f), (W, H), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    rgb = bgr[..., ::-1].astype(np.float32)
    luma = .2126 * rgb[..., 0] + .7152 * rgb[..., 1] + .0722 * rgb[..., 2]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1], None, [30, 16], [0, 180, 0, 256]); cv2.normalize(hist, hist, 1, 0, cv2.NORM_L1)
    r = dict(frame=i + 1, t=i / FPS)
    # ---- colour
    m = rgb.reshape(-1, 3).mean(0)
    r.update(R=m[0], G=m[1], B=m[2], luma=luma.mean(), luma_std=luma.std(),
             luma_p05=np.percentile(luma, 5), luma_p50=np.percentile(luma, 50), luma_p95=np.percentile(luma, 95),
             shadows_pct=(luma < 64).mean() * 100, highlights_pct=(luma > 192).mean() * 100,
             crushed_pct=(luma < 8).mean() * 100, clipped_pct=(luma > 250).mean() * 100,
             sat=hsv[..., 1].mean() / 255 * 100, cct=cct(m),
             vignette=luma[H // 4:3 * H // 4, W // 4:3 * W // 4].mean() - np.concatenate(
                 [luma[:, :W // 8].ravel(), luma[:, -W // 8:].ravel()]).mean())
    # ---- change metrics
    if prev_g is not None:
        r["absdiff"] = float(np.abs(rgb - prev_c).mean())
        r["hist_bhatt"] = float(cv2.compareHist(hist, prev_h, cv2.HISTCMP_BHATTACHARYYA))
        r["luma_jump"] = float(luma.mean() - rows[-1]["luma"])
        # ---- global motion (similarity transform prev->cur)
        pts = cv2.goodFeaturesToTrack(prev_g, 400, 0.01, 8, mask=mask)
        tx = ty = rot = 0.0; sc = 1.0; inl = 0; npts = 0 if pts is None else len(pts)
        if pts is not None and len(pts) >= 12:
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev_g, g, pts, None, winSize=(21, 21), maxLevel=3)
            ok = st.ravel() == 1
            if ok.sum() >= 10:
                M, inliers = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if M is not None:
                    sc = float(np.hypot(M[0, 0], M[1, 0])); rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                    # translation of frame centre
                    c = np.array([W / 2, H / 2]); c2 = M[:, :2] @ c + M[:, 2]
                    tx, ty = float(c2[0] - c[0]), float(c2[1] - c[1]); inl = int(inliers.sum())
        # image moves left (tx<0) => camera pans/trucks RIGHT. Report camera-direction convention.
        r.update(feat=npts, inliers=inl,
                 cam_x=-tx / W * 100 * FPS,      # % frame width per second, + = camera moves right
                 cam_y=ty / H * 100 * FPS,       # % frame height per second, + = camera moves up (tilt up)
                 zoom=(sc - 1) * 100 * FPS,      # % scale per second, + = push in
                 roll=-rot * FPS)                # deg per second, + = camera rolls clockwise
    rows.append(r)
    prev_g, prev_c, prev_h = g, rgb, hist
    if i % 10 == 0:
        samples.append(rgb[::8, ::8].reshape(-1, 3))

N = len(rows); T = N / FPS
for k in ("absdiff", "hist_bhatt", "luma_jump", "feat", "inliers", "cam_x", "cam_y", "zoom", "roll"):
    rows[0][k] = 0.0
keys = list(rows[1].keys())
with open(os.path.join(out, "per_frame.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, keys); w.writeheader()
    for r in rows: w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})

# ================= CUTS =================
d = np.array([r["absdiff"] for r in rows]); hb = np.array([r["hist_bhatt"] for r in rows])
lj = np.array([r["luma_jump"] for r in rows]); inl = np.array([r["inliers"] for r in rows])
events = []
for k in range(1, N):
    loc = np.median(d[max(1, k - 15):min(N, k + 16)])
    ratio = d[k] / max(loc, 1e-3)
    if d[k] > 12 and ratio > 3:
        if abs(lj[k]) > 15 and hb[k] < 0.5: kind = "flash/exposure jump"
        elif inl[k] < 15 and hb[k] > 0.35: kind = "hard cut"
        else: kind = "fast motion / whip"
        events.append(dict(frame=k + 1, t=round(k / FPS, 3), absdiff=round(d[k], 2), ratio_to_local=round(ratio, 1),
                           hist_bhatt=round(hb[k], 3), luma_jump=round(lj[k], 1), tracked_inliers=int(inl[k]), kind=kind))
with open(os.path.join(out, "cuts.csv"), "w", newline="") as fh:
    if events:
        w = csv.DictWriter(fh, events[0].keys()); w.writeheader(); w.writerows(events)

# ================= CAMERA MOVES =================
def smooth(a, n=9):
    k = np.ones(n) / n; return np.convolve(np.pad(a, n // 2, mode="edge"), k, mode="valid")
featn = np.array([r["feat"] for r in rows], float)
valid = (inl >= 15) & (inl >= 0.5 * np.maximum(featn, 1))
def medfilt(a, n=9):
    p = np.pad(a, n // 2, mode="edge"); return np.array([np.median(p[i:i + n]) for i in range(len(a))])
S = {}
for k in ("cam_x", "cam_y", "zoom", "roll"):
    a = np.array([r[k] for r in rows], float); a[~valid] = np.nan
    good = ~np.isnan(a); idx = np.arange(N)
    a = np.interp(idx, idx[good], a[good]) if good.any() else np.zeros(N)
    a = medfilt(a, 9)
    # fill invalid by interpolation
    idx = np.arange(N); good = ~np.isnan(a)
    a = np.interp(idx, idx[good], a[good]) if good.any() else np.zeros(N)
    a = np.clip(a, -np.percentile(np.abs(a), 99.5), np.percentile(np.abs(a), 99.5))
    S[k] = smooth(a)
TH = dict(cam_x=4.0, cam_y=4.0, zoom=2.0, roll=1.5)  # thresholds per second
norm = {k: np.abs(S[k]) / TH[k] for k in S}
label = []
for k in range(N):
    act = [c for c in S if norm[c][k] >= 1]
    label.append(max(act, key=lambda c: norm[c][k]) if act else "hold")
# merge runs, absorb runs < 0.2 s into neighbours
runs = []
for k, l in enumerate(label):
    if runs and runs[-1][0] == l: runs[-1][2] = k
    else: runs.append([l, k, k])
changed = True
while changed and len(runs) > 1:
    changed = False
    for j, (l, a, b) in enumerate(runs):
        if (b - a + 1) < 6:
            tgt = j - 1 if j > 0 else j + 1
            runs[tgt][1] = min(runs[tgt][1], a); runs[tgt][2] = max(runs[tgt][2], b)
            runs.pop(j); changed = True; break
    m = [runs[0]]
    for r_ in runs[1:]:
        if r_[0] == m[-1][0]: m[-1][2] = r_[2]
        else: m.append(r_)
    runs = m
NAMES = {"cam_x": ("truck/pan RIGHT", "truck/pan LEFT"), "cam_y": ("tilt/pedestal UP", "tilt/pedestal DOWN"),
         "zoom": ("push IN", "pull OUT"), "roll": ("roll CW", "roll CCW"), "hold": ("hold", "hold")}
UNIT = dict(cam_x="%W/s", cam_y="%H/s", zoom="%/s", roll="deg/s")
moves = []
for l, a, b in runs:
    seg = slice(a, b + 1); dur = (b - a + 1) / FPS
    mv = dict(start=round(a / FPS, 2), end=round((b + 1) / FPS, 2), dur=round(dur, 2))
    if l == "hold":
        mv["move"] = "hold"
    else:
        mean = float(S[l][seg].mean()); mv["move"] = NAMES[l][0 if mean > 0 else 1]
        pk = int(np.argmax(np.abs(S[l][seg])))
        mv.update(mean_speed=round(abs(mean), 1), peak_speed=round(float(np.abs(S[l][seg]).max()), 1), unit=UNIT[l],
                  total=round(abs(float(S[l][seg].sum())) / FPS, 1), peak_at_pct=round(pk / max(1, b - a) * 100))
    # secondary components
    sec = [f"{NAMES[c][0 if S[c][seg].mean() > 0 else 1]} {abs(S[c][seg].mean()):.1f}{UNIT[c]}" for c in S
           if c != l and np.abs(S[c][seg]).mean() >= TH[c] * 0.6]
    mv["also"] = "; ".join(sec)
    moves.append(mv)
with open(os.path.join(out, "moves.csv"), "w", newline="") as fh:
    keys_m = ["start", "end", "dur", "move", "mean_speed", "peak_speed", "unit", "total", "peak_at_pct", "also"]
    w = csv.DictWriter(fh, keys_m); w.writeheader(); w.writerows(moves)

# ================= PER-SECOND =================
per_sec = []
for s in range(int(np.ceil(T))):
    seg = rows[s * 30:(s + 1) * 30]
    if not seg: break
    f = lambda k: float(np.mean([r[k] for r in seg]))
    R, G, B = f("R"), f("G"), f("B")
    per_sec.append(dict(sec=s, hex="#%02X%02X%02X" % (int(R), int(G), int(B)), luma=round(f("luma"), 1),
                        luma_std=round(f("luma_std"), 1), p05=round(f("luma_p05")), p95=round(f("luma_p95")),
                        sat=round(f("sat"), 1), cct=int(f("cct")), R_minus_B=round(R - B, 1),
                        cam_x=round(float(S["cam_x"][s*30:(s+1)*30].mean()), 1), cam_y=round(float(S["cam_y"][s*30:(s+1)*30].mean()), 1),
                        zoom=round(float(S["zoom"][s*30:(s+1)*30].mean()), 1), roll=round(float(S["roll"][s*30:(s+1)*30].mean()), 2),
                        motion=round(f("absdiff"), 2)))
with open(os.path.join(out, "per_second.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, per_sec[0].keys()); w.writeheader(); w.writerows(per_sec)

# ================= PALETTE =================
X = np.concatenate(samples).astype(np.float32)
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.5)
_, lab, cen = cv2.kmeans(X, 10, None, crit, 4, cv2.KMEANS_PP_CENTERS)
cnt = np.bincount(lab.ravel(), minlength=10) / len(lab) * 100
order = np.argsort(-cnt)
pal = []
for j in order:
    c = cen[j]; hsv = cv2.cvtColor(np.uint8([[c[::-1]]]), cv2.COLOR_BGR2HSV)[0, 0]
    pal.append(dict(hex="#%02X%02X%02X" % tuple(int(v) for v in c), pct=round(float(cnt[j]), 1),
                    hue_deg=int(hsv[0]) * 2, sat_pct=round(hsv[1] / 2.55), val_pct=round(hsv[2] / 2.55)))
with open(os.path.join(out, "palette.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, pal[0].keys()); w.writeheader(); w.writerows(pal)

# ================= SUMMARY =================
A = lambda k: np.array([r[k] for r in rows], float)
mv_only = [m for m in moves if m["move"] != "hold"]
types = {}
for m in mv_only:
    base = m["move"].split()[0] + " " + m["move"].split()[-1]
    types.setdefault(m["move"], []).append(m["dur"])
summary = dict(
    duration_s=round(T, 2), frames_30fps=N,
    hard_cuts=[e["t"] for e in events if e["kind"] == "hard cut"],
    flashes=[e["t"] for e in events if e["kind"] == "flash/exposure jump"],
    whips=[e["t"] for e in events if e["kind"] == "fast motion / whip"],
    n_camera_segments=len(moves), n_moves=len(mv_only),
    pct_time_moving=round(sum(m["dur"] for m in mv_only) / T * 100, 1),
    mean_move_dur_s=round(float(np.mean([m["dur"] for m in mv_only])), 2) if mv_only else 0,
    median_move_dur_s=round(float(np.median([m["dur"] for m in mv_only])), 2) if mv_only else 0,
    moves_per_10s=round(len(mv_only) / T * 10, 2),
    move_type_counts={k: dict(n=len(v), total_s=round(sum(v), 1)) for k, v in sorted(types.items(), key=lambda x: -sum(x[1]))},
    mean_abs_speed=dict(cam_x=round(float(np.abs(S["cam_x"]).mean()), 2), cam_y=round(float(np.abs(S["cam_y"]).mean()), 2),
                        zoom=round(float(np.abs(S["zoom"]).mean()), 2), roll=round(float(np.abs(S["roll"]).mean()), 2)),
    pct_frames_any_motion_over_threshold=round(float(np.mean([l != "hold" for l in label])) * 100, 1),
    tracking_reliable_pct=round(float(valid.mean()) * 100, 1),
    color=dict(luma_mean=round(A("luma").mean(), 1), luma_std_mean=round(A("luma_std").mean(), 1),
               luma_p05=round(A("luma_p05").mean(), 1), luma_p50=round(A("luma_p50").mean(), 1), luma_p95=round(A("luma_p95").mean(), 1),
               shadows_lt64_pct=round(A("shadows_pct").mean(), 1), highlights_gt192_pct=round(A("highlights_pct").mean(), 1),
               crushed_lt8_pct=round(A("crushed_pct").mean(), 2), clipped_gt250_pct=round(A("clipped_pct").mean(), 2),
               saturation_pct=round(A("sat").mean(), 1), cct_K_median=int(np.nanmedian(A("cct"))),
               mean_rgb=[round(A(c).mean(), 1) for c in "RGB"], R_minus_B=round(A("R").mean() - A("B").mean(), 1),
               center_minus_edge_luma=round(A("vignette").mean(), 1),
               luma_range_over_time=[round(A("luma").min(), 1), round(A("luma").max(), 1)]))
json.dump(summary, open(os.path.join(out, "summary.json"), "w"), indent=1)
print(json.dumps(summary, indent=1))
