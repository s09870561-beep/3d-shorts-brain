# captions.py : one word at a time (very short words share), Title Case, white Montserrat ExtraBold, soft shadow, pop-in;
# story words colour-coded. Height solved per caption from the rendered frames: the box goes where it covers the least
# subject (non-sky) pixels, near the 52 % house position, inside the 9:16 safe zone, without jumping between neighbours.
#   python captions.py <frames_dir> <pattern>      e.g.  D:/3d shorts/cactus/render_full/frames f_%04d.png
import json, os, sys
import numpy as np
from PIL import Image
R = "D:/3d shorts/cactus/"; W = json.load(open(R + "cactus_timestamps.json"))["words"]; os.makedirs(R + "captions", exist_ok=True)
FD, PAT = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("D:/3d shorts/_temp/cactus_half", "%04d.png")
ts = lambda f: (lambda cs: f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}")(int(round(((f - 1) / 30 + .002) * 100)))
RED, YEL, GRN, GLD = "FF5A4A", "FFD23C", "7FE07A", "FFB347"
KEY = {"half": YEL, "pound": YEL, "barbs": GLD, "backward": GLD, "hook": GLD, "yank": RED, "rip": RED, "flesh": RED, "snaps": RED,
       "hundreds": YEL, "hair-thin": YEL, "tape": YEL, "worse": RED, "tweezers": GRN, "glue": GRN, "gauze": GRN, "dry": GRN,
       "peel": GRN, "ninety-five": YEL, "percent": YEL, "gone": GRN}
BIG = {"pound", "rip", "snaps", "hair-thin", "worse", "tweezers", "glue", "gauze", "peel", "ninety-five", "gone"}
cl = lambda w: w["word"].strip(".,!?")
T = lambda w: (lambda t: "-".join(p[:1].upper() + p[1:] for p in t.split("-")))(cl(w))
GR = []
for w in W:
    if GR and w["frame_start"] - GR[-1][0]["frame_start"] <= 4: GR[-1].append(w)
    else: GR.append([w])
_cache = {}
def _dil(c, n):
    for _ in range(n):
        c = c | np.roll(c, 1, 0) | np.roll(c, -1, 0) | np.roll(c, 1, 1) | np.roll(c, -1, 1)
    return c
def content(f):
    """cost map (480x270): .35 for plain non-sky (palm, meat), 1.0 near detail (edges: spines, gauze, tools, stat pops)"""
    if f not in _cache:
        im = np.asarray(Image.open(os.path.join(FD, PAT % f)).convert("RGB").resize((270, 480)), np.float32)
        r, g, b = im[..., 0], im[..., 1], im[..., 2]
        sky = (b > r + 40) & (b > 110) & (g < b + 10)
        L = .3 * r + .59 * g + .11 * b
        gm = np.abs(np.diff(L, axis=0, prepend=L[:1])) + np.abs(np.diff(L, axis=1, prepend=L[:, :1]))
        edge = (gm > 14) & ~sky
        det = _dil(edge, 3).astype(np.float32)
        det = np.where(det > 0, 1., 0.)
        dens = np.asarray(Image.fromarray((det * 255).astype(np.uint8)).filter(__import__("PIL.ImageFilter").ImageFilter.BoxBlur(4)), np.float32) / 255
        pale = _dil(np.minimum(np.minimum(r, g), b) > 178, 2)            # near-white (gauze, tape glare): white text dies
        _cache[f] = np.maximum(np.maximum(_dil(~sky, 7) * .35, np.clip(dens * 2.2, 0, 1)), pale * 1.)
    return _cache[f]
Y0, YMIN, YMAX = 998, 380, 1370
YS = list(range(YMIN, YMAX + 1, 16))
def covers(a, b, txt, z):
    w = min(1040, len(txt) * .60 * z + 40); h = z * 1.05
    fs = list(range(a, b + 1)) or [a]
    x0, x1 = int((540 - w / 2) / 4), int((540 + w / 2) / 4)
    out = []
    for y in YS:
        y0_, y1_ = int((y - h / 2) / 4), int((y + h / 2) / 4)
        v = sorted(float(content(f)[y0_:y1_, x0:x1].mean()) for f in fs)
        out.append(v[int(.8 * (len(v) - 1))])            # 80th pct over the caption's frames
    return np.array(out)
bgr = lambda c: c[4:6] + c[2:4] + c[:2]
ev, rep, spans, C = [], [], [], []
for i, g in enumerate(GR):
    a = g[0]["frame_start"]; n = GR[i + 1][0]["frame_start"] if i + 1 < len(GR) else 894
    b = n if n - g[-1]["frame_end"] <= 6 else g[-1]["frame_end"] + 4
    z = 146 if any(cl(w).lower() in BIG for w in g) else 124
    spans.append((a, b, z)); C.append(covers(a, min(b, 894), " ".join(T(w) for w in g), z))
Ya = np.array(YS, float)
PROTECT = [(786, 833, 400, 1330)]        # director: the spine-covered sheet is the payoff image, never cover it
unary = [2.0 * c + .30 * np.abs(Ya - Y0) / 600 for c in C]
for i, (a, b, z) in enumerate(spans):
    for pa, pb, ya, yb in PROTECT:
        if a <= pb and b >= pa: unary[i] = unary[i] + 1.5 * ((Ya > ya) & (Ya < yb))
dy = np.abs(Ya[:, None] - Ya[None, :]) / 600
cost, back = unary[0].copy(), []
for i in range(1, len(GR)):
    tw = .9 if spans[i][0] - spans[i - 1][1] <= 6 else .3       # adjacent captions: jumps are visible
    m = cost[:, None] + tw * dy + .06 * (dy > 0)
    back.append(m.argmin(0)); cost = m.min(0) + unary[i]
idx = [int(cost.argmin())]
for bk in reversed(back): idx.append(int(bk[idx[-1]]))
idx.reverse()
for i, g in enumerate(GR):
    a, b, z = spans[i]; y = YS[idx[i]]; cov = float(C[i][idx[i]])
    txt0 = " ".join(T(w) for w in g)
    txt1 = " ".join((r"{\1c&H" + bgr(KEY[cl(w).lower()]) + "&}" + T(w) + r"{\1c&HFFFFFF&}") if cl(w).lower() in KEY else T(w) for w in g)
    rep.append((txt0, a, y, round(cov, 2)))
    pop = r"\t(0,80,\fscx108\fscy108)\t(80,160,\fscx100\fscy100)"
    ev.append(rf"Dialogue: 4,{ts(a)},{ts(b)},Sh,,0,0,0,,{{\an5\pos(544,{y + 8})\fs{z}\blur10}}{txt0}")
    ev.append(rf"Dialogue: 5,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\an5\pos(540,{y})\fs{z}{pop}}}{txt1}")
H = open("D:/3d shorts/dragon/captions/dragon_preview.ass", encoding="utf8").read().split("[Events]")[0]
H += "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
open(R + "captions/cactus.ass", "w", encoding="utf8").write(H + "\n".join(ev) + "\n")
json.dump(rep, open(R + "captions/placement.json", "w"))
print(len(W), "words", len(GR), "captions; worst cover", sorted(rep, key=lambda r: -r[3])[:5])
