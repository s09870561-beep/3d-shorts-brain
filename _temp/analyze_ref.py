"""Per-frame analysis of 30fps reference frames: cuts, luminance, contrast, saturation, colour temp, motion.
Writes analysis.csv + cuts.txt, and contact sheets (1 sheet per 2 seconds, 6x10 grid of all 60 frames, small)."""
import sys, os, glob, csv
import numpy as np
from PIL import Image, ImageDraw

root = sys.argv[1]
frames = sorted(glob.glob(os.path.join(root, "frames30", "f_*.jpg")))
rows, prev, prev_hist = [], None, None
for i, f in enumerate(frames):
    im = Image.open(f).convert("RGB").resize((270, 480))
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    hist = np.histogram(lum, 32, (0, 1))[0] / lum.size
    diff = float(np.abs(a - prev).mean()) if prev is not None else 0.0
    hd = float(np.abs(hist - prev_hist).sum()) if prev_hist is not None else 0.0
    rows.append(dict(frame=i + 1, t=round(i / 30, 3), mean_lum=lum.mean(), p02=np.percentile(lum, 2),
                     p98=np.percentile(lum, 98), std=lum.std(), crushed=(lum < 0.03).mean(),
                     clipped=(lum > 0.97).mean(), sat=sat.mean(), r=a[..., 0].mean(), g=a[..., 1].mean(),
                     b=a[..., 2].mean(), center_vs_edge=lum[160:320, 70:200].mean() - np.concatenate(
                         [lum[:, :30].ravel(), lum[:, -30:].ravel()]).mean(), diff=diff, histdiff=hd))
    prev, prev_hist = a, hist

with open(os.path.join(root, "analysis.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, rows[0].keys()); w.writeheader()
    for r in rows: w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})

d = np.array([r["diff"] for r in rows]); hdiff = np.array([r["histdiff"] for r in rows])
cuts = [r for k, r in enumerate(rows) if k > 0 and (d[k] > max(0.06, 4 * np.median(d[max(0, k - 15):k + 15]))) and hdiff[k] > 0.15]
with open(os.path.join(root, "cuts.txt"), "w") as fh:
    for r in cuts: fh.write(f"{r['frame']}\t{r['t']:.2f}s\tdiff={r['diff']:.3f}\thist={r['histdiff']:.3f}\n")
print(f"{len(cuts)} cuts:", ", ".join(f"{r['t']:.2f}" for r in cuts))

# shot summaries
bounds = [1] + [r["frame"] for r in cuts] + [len(rows) + 1]
for s, e in zip(bounds[:-1], bounds[1:]):
    seg = rows[s - 1:e - 1]
    f = lambda k: np.mean([r[k] for r in seg])
    print(f"shot {s/30-1/30:6.2f}-{(e-1)/30:6.2f}s ({(e-s)/30:4.2f}s) lum={f('mean_lum'):.2f} std={f('std'):.2f} "
          f"crush={f('crushed'):.2f} clip={f('clipped'):.3f} sat={f('sat'):.2f} R-B={f('r')-f('b'):+.3f} "
          f"vignette={f('center_vs_edge'):+.2f} motion={f('diff'):.3f}")

# contact sheets: 2 s per sheet, every frame (60), 10 cols x 6 rows of 108x192
os.makedirs(os.path.join(root, "sheets"), exist_ok=True)
tw, th = 108, 192
for start in range(0, len(frames), 60):
    sheet = Image.new("RGB", (tw * 10, th * 6), "black"); dr = ImageDraw.Draw(sheet)
    for j, f in enumerate(frames[start:start + 60]):
        x, y = (j % 10) * tw, (j // 10) * th
        sheet.paste(Image.open(f).resize((tw, th)), (x, y))
        dr.text((x + 2, y + 2), f"{(start + j)/30:.2f}", fill=(255, 255, 0))
    sheet.save(os.path.join(root, "sheets", f"sheet_{start//30:03d}s.jpg"), quality=80)
