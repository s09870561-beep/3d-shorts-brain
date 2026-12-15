# post_v3.py <render_root> <out_dir> : builds the final 1..1076 frame sequence
#  1007-1018 : match dissolve, green bruise skin (pushing in) -> robin egg (pulling out)
#  1060-1075 : iris from the hero egg opening onto frame 1 (the arm), with a chalky broken-shell lip
#  everything else: copied (hard link when possible)
import sys, os, json, math, shutil
import numpy as np
from PIL import Image
ROOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def path(kind, f):
    return os.path.join(ROOT, "frames", f"f_{f:04d}.png") if kind == "M" else os.path.join(ROOT, "var", f"{kind}_{f:04d}.png")
def near(kind, f):
    for d in (0, -1, 1, -2, 2, -3, 3):
        p = path(kind, f + d)
        if os.path.exists(p): return p, f + d
    return None, None
def s2l(x): return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def l2s(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.clip(x, 0, None), 1 / 2.4) - .055)
def rd(p): return s2l(np.asarray(Image.open(p).convert("RGB"), dtype=np.float32) / 255.)
def wr(a, f):
    Image.fromarray((np.clip(l2s(a), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, f"f_{f:04d}.png"), compress_level=4)
def ss(x, a, b):
    t = min(1., max(0., (x - a) / (b - a))); return t * t * (3 - 2 * t)

done = 0
for f in range(1, 1077):
    dst = os.path.join(OUT, f"f_{f:04d}.png")
    if 1007 <= f <= 1018:
        sk, _ = near("M", f) if f <= 1013 else near("S", f)
        eg, _ = near("N", f) if f <= 1013 else near("M", f)
        if sk is None or eg is None: sk = sk or eg; eg = eg or sk
        A, B = rd(sk), rd(eg)
        w = ss(f, 1006.5, 1018.5)
        # luminance-keyed: the brighter (greener) parts of the skin give way first, so it reads as the skin turning to shell
        lum = (A * np.array([.2126, .7152, .0722], np.float32)).sum(-1, keepdims=True)
        k = np.clip(w * 1.35 - .35 + (lum - lum.mean()) * .8 * (1 - abs(2 * w - 1)), 0, 1)
        wr(A * (1 - k) + B * k, f); done += 1
    elif 1060 <= f <= 1075:
        a, _ = near("M", f); b, fb = near("N", f)
        A = rd(a)
        if b is None: wr(A, f); continue
        B = rd(b)
        H, W = A.shape[:2]
        jp = os.path.join(ROOT, "var", f"N_{fb:04d}.json")
        c = json.load(open(jp)) if os.path.exists(jp) else {"x": .5, "y": .5}
        cx, cy = c["x"] * W, (1 - c["y"]) * H
        t = (f - 1059) / 16.
        r = (t ** 1.7) * math.hypot(max(cx, W - cx), max(cy, H - cy)) * 1.25
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx, dy = xx - cx, yy - cy; d = np.hypot(dx, dy); th = np.arctan2(dy, dx)
        jag = 1 + .07 * np.sin(5 * th + 1.3) + .045 * np.sin(11 * th + .4) + .03 * np.sin(23 * th + 2.2) + .02 * np.sin(41 * th)
        re = r * jag
        soft = 2.5 + 0.004 * r
        m = np.clip((re - d) / soft + .5, 0, 1)[..., None]                       # 1 inside the hole (the arm)
        lip = np.exp(-((d - re - 7 - .01 * r) / (5 + .008 * r)) ** 2)[..., None] * (r > 2)      # chalky shell lip just outside the hole
        shade = np.clip(1 - .35 * np.exp(-((re - d) / (18 + .03 * r)).clip(0, None)), 0, 1)[..., None]   # depth shadow inside the rim
        chalk = np.array([.72, .86, .82], np.float32)
        Bl = B * (1 - .8 * lip) + chalk * .8 * lip
        wr(A * shade * m + Bl * (1 - m), f); done += 1
    else:
        src, _ = near("M", f)
        if src is None: continue
        if os.path.exists(dst): os.remove(dst)
        try: os.link(src, dst)
        except Exception: shutil.copyfile(src, dst)
print("POST done", done, "composites ->", OUT)
