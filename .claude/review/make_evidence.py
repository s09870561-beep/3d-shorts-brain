"""Evidence pack for the review panel (.claude/agents/*-reviewer.md). Run from the project root:
    python .claude/review/make_evidence.py REEL_DIR VIDEO.mp4 [--nocaps VIDEO_nocaps.mp4] [--audio MIX.wav]
Writes REEL_DIR/reviews/evidence/:
  probe.json          resolution, fps, frame count, duration, codecs
  frames.csv          per frame: luma, crushed % (<8), clipped % (>250), saturation, warm-cool, motion, repeat flag
  hook_f001-090.jpg   the first 3 s, EVERY frame (hook check)
  sheet_NN.jpg        whole reel, every 6th frame, 6 x 5 tiles, frame number + time on each tile
  safe_NN.jpg         same tiles with the 9:16 safe-zone lines (top 15 %, bottom 25 %) and caption line (52 %)
  first_frame.png / last_frame.png / loop_pair.jpg   loop-seam check
  stats_strip.png     luma / saturation / motion curves over the whole reel
  audio.json          integrated LUFS, LRA, true peak, short-term loudness per 0.5 s, silences (if --audio or the video has audio)
  SUMMARY.md          the numbers every reviewer starts from
Needs ffmpeg, numpy, Pillow. Reads the no-captions video for image stats when given (captions skew luma)."""
import sys, os, json, subprocess, re, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('reel'); ap.add_argument('video')
ap.add_argument('--nocaps'); ap.add_argument('--audio')
ap.add_argument('--step', type=int, default=6)
ap.add_argument('--odd', action='store_true', help='preview rendered on odd frames only (evens are copies): measure motion odd-to-odd')
A = ap.parse_args()
OUT = os.path.join(A.reel, 'reviews', 'evidence'); os.makedirs(OUT, exist_ok=True)


def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p], capture_output=True, text=True)
    return json.loads(r.stdout)


def frames(p, w, h):
    cmd = ['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={w}:{h}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        b = pr.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)


pj = probe(A.video)
vs = next(s for s in pj['streams'] if s['codec_type'] == 'video')
W0, H0 = int(vs['width']), int(vs['height'])
num, den = map(int, vs['avg_frame_rate'].split('/'))
FPS = num / den
aus = [s for s in pj['streams'] if s['codec_type'] == 'audio']
json.dump(pj, open(os.path.join(OUT, 'probe.json'), 'w'), indent=1)

# ---------- per-frame stats (small frames) + tiles
TW, TH = 216, 384
src = A.nocaps or A.video
rows, tiles, prev, prev2 = [], {}, None, None
big = {}
for i, fr in enumerate(frames(src, TW, TH)):
    f = i + 1
    x = fr.astype(np.float32)
    lum = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
    mx, mn = x.max(2), x.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    ref = (prev2 if f % 2 == 1 else None) if A.odd else prev
    mot = float(np.abs(lum - ref).mean()) if ref is not None else (rows[-1]['motion'] if rows else 0.0)
    rows.append(dict(f=f, t=round((f - 1) / FPS, 3), luma=round(float(lum.mean()), 1),
                     crushed=round(float((lum < 8).mean() * 100), 2), clipped=round(float((lum > 250).mean() * 100), 2),
                     sat=round(float(sat.mean()), 3), warm=round(float((x[..., 0] - x[..., 2]).mean()), 1),
                     motion=round(mot, 2), repeat=int(ref is not None and mot < 0.05)))
    if A.odd and f % 2 == 1:
        prev2 = lum
    prev = lum
    if f % A.step == 1 or f <= 90:
        tiles[f] = fr
N = len(rows)
with open(os.path.join(OUT, 'frames.csv'), 'w') as fh:
    fh.write(','.join(rows[0]) + '\n')
    for r in rows:
        fh.write(','.join(str(v) for v in r.values()) + '\n')

# caption-burned video tiles for the sheets (what the viewer sees)
if A.nocaps:
    tiles = {}
    for i, fr in enumerate(frames(A.video, TW, TH)):
        f = i + 1
        if f % A.step == 1 or f <= 90:
            tiles[f] = fr

try:
    FONT = ImageFont.truetype('arial.ttf', 15)
except Exception:
    FONT = ImageFont.load_default()


def sheet(fs, path, cols=6, safe=False):
    rws = (len(fs) + cols - 1) // cols
    S = Image.new('RGB', (cols * (TW + 4) + 4, rws * (TH + 4) + 4), (20, 20, 20))
    for k, f in enumerate(fs):
        im = Image.fromarray(tiles[f]); d = ImageDraw.Draw(im)
        if safe:
            for yy, c in ((0.15, (255, 60, 60)), (0.75, (255, 60, 60)), (0.52, (80, 200, 255))):
                d.line([(0, int(TH * yy)), (TW, int(TH * yy))], fill=c, width=1)
            d.line([(int(TW * .2), 0), (int(TW * .2), TH)], fill=(255, 200, 0)); d.line([(int(TW * .8), 0), (int(TW * .8), TH)], fill=(255, 200, 0))
        lab = f'f{f} {((f - 1) / FPS):.2f}s'
        d.rectangle([0, 0, 92, 17], fill=(0, 0, 0)); d.text((3, 1), lab, fill=(255, 255, 0), font=FONT)
        S.paste(im, (4 + (k % cols) * (TW + 4), 4 + (k // cols) * (TH + 4)))
    S.save(path, quality=88)


sheet([f for f in range(1, min(N, 90) + 1)], os.path.join(OUT, 'hook_f001-090.jpg'), cols=10)
allf = [f for f in sorted(tiles) if f % A.step == 1]
for k in range(0, len(allf), 30):
    sheet(allf[k:k + 30], os.path.join(OUT, 'sheet_%02d.jpg' % (k // 30 + 1)))
    sheet(allf[k:k + 30], os.path.join(OUT, 'safe_%02d.jpg' % (k // 30 + 1)), safe=True)

# loop seam: full-res first and last frame
fl = list(frames(A.nocaps or A.video, W0, H0))
Image.fromarray(fl[0]).save(os.path.join(OUT, 'first_frame.png'))
Image.fromarray(fl[-1]).save(os.path.join(OUT, 'last_frame.png'))
pair = Image.new('RGB', (2 * W0 // 2 + 8, H0 // 2), (0, 0, 0))
pair.paste(Image.fromarray(fl[-1]).resize((W0 // 2, H0 // 2)), (0, 0)); pair.paste(Image.fromarray(fl[0]).resize((W0 // 2, H0 // 2)), (W0 // 2 + 8, 0))
pair.save(os.path.join(OUT, 'loop_pair.jpg'), quality=90)
seam = float(np.abs(fl[-1].astype(float) - fl[0].astype(float)).mean())
del fl

# curves
L = np.array([r['luma'] for r in rows]); Sa = np.array([r['sat'] for r in rows]); M = np.array([r['motion'] for r in rows])
G = Image.new('RGB', (max(N, 400) + 60, 330), (18, 18, 18)); d = ImageDraw.Draw(G)
for k, (arr, lo, hi, c, name) in enumerate(((L, 0, 255, (255, 255, 255), 'luma 0-255'), (Sa, 0, 1, (255, 170, 60), 'saturation 0-1'),
                                           (np.minimum(M, 30), 0, 30, (90, 200, 255), 'motion (capped 30)'))):
    y0 = 10 + k * 105
    pts = [(50 + i, y0 + 95 - (v - lo) / (hi - lo) * 90) for i, v in enumerate(arr)]
    d.line(pts, fill=c); d.text((2, y0), name[:8], fill=c, font=FONT)
for f in range(1, N + 1, 30):
    d.line([(50 + f - 1, 0), (50 + f - 1, 6)], fill=(120, 120, 120))
G.save(os.path.join(OUT, 'stats_strip.png'))

# ---------- audio
au = {}
asrc = A.audio or (A.video if aus else None)
if asrc:
    r = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', asrc, '-map', '0:a:0', '-af', 'ebur128=peak=true:framelog=verbose', '-f', 'null', '-'],
                       capture_output=True, text=True, errors='ignore').stderr
    st = [float(m) for m in re.findall(r'S:\s*(-?[\d.]+)', r)]
    I = re.findall(r'I:\s*(-?[\d.]+) LUFS', r); LRA = re.findall(r'LRA:\s*(-?[\d.]+) LU', r); TP = re.findall(r'Peak:\s*(-?[\d.]+) dBFS', r)
    au = dict(source=asrc, integrated_lufs=float(I[-1]) if I else None, lra=float(LRA[-1]) if LRA else None,
              true_peak_dbfs=float(TP[-1]) if TP else None, short_term_per_100ms=st[::1])
    r2 = subprocess.run(['ffmpeg', '-v', 'info', '-nostats', '-i', asrc, '-map', '0:a:0', '-af', 'silencedetect=n=-45dB:d=0.25', '-f', 'null', '-'],
                        capture_output=True, text=True, errors='ignore').stderr
    au['silences_below_-45dB_0.25s'] = re.findall(r'silence_start: ([\d.]+)', r2)
    json.dump(au, open(os.path.join(OUT, 'audio.json'), 'w'), indent=0)

# ---------- summary
mv = (M > 1.0).mean() * 100
rep = [r['f'] for r in rows if r['repeat']]
dark = [r['f'] for r in rows if r['crushed'] > 1.0]
hot = [r['f'] for r in rows if r['clipped'] > 3.0]
txt = f"""# Evidence summary: {os.path.basename(os.path.abspath(A.reel))}
Video: `{A.video}` | {W0}x{H0} | {FPS:.3f} fps | {N} frames | {N / FPS:.2f} s | video {vs['codec_name']} | audio {aus[0]['codec_name'] if aus else 'NONE'}

| Measure | Value | House target |
|---|---|---|
| Mean luma (0-255) | {L.mean():.1f} (min {L.min():.1f} f{int(L.argmin()) + 1}, max {L.max():.1f} f{int(L.argmax()) + 1}) | 65-73 (Rec.709 0-255, youmadeit3d ref 72.6); bright-world reels may sit higher; never a dark void |
| Frames with >1 % crushed blacks (<8) | {len(dark)} | < 1 % crushed per frame |
| Frames with >3 % clipped whites | {len(hot)} | flashes only |
| Mean saturation | {Sa.mean():.3f} | phone-readable, 60-30-10 |
| Frames with visible change (motion > 1) | {mv:.1f} % | 80-94 % moving |
| Exact/near repeats of the previous frame | {len(rep)} | 0 inside a moving shot (frozen render) |
| Loop seam mean abs diff (last vs first, 0-255) | {seam:.2f} | < 3 = seamless |
| Integrated loudness | {au.get('integrated_lufs')} LUFS | -14 to -15.5 |
| LRA | {au.get('lra')} LU | < 2-5 |
| True peak | {au.get('true_peak_dbfs')} dBFS | <= -1.0 |
| Silences < -45 dB (0.25 s+) | {len(au.get('silences_below_-45dB_0.25s', []))} | 0 (no dead air) |

Repeat frames: {rep[:80]}
Crushed frames: {dark[:80]}
Clipped frames: {hot[:80]}

Files: hook_f001-090.jpg (every frame of the first 3 s), sheet_NN.jpg (every {A.step}th frame), safe_NN.jpg (red = 15 % / 75 % safe lines, yellow = middle 60 % width, blue = caption line 52 %), loop_pair.jpg (last | first), stats_strip.png, frames.csv, audio.json.
"""
open(os.path.join(OUT, 'SUMMARY.md'), 'w', encoding='utf8').write(txt)
print(txt)
