"""python post.py IN_DIR OUT_DIR STATE.json [A B]
Per-frame 2D layer over the rendered frames (captions/stats come later in libass):
- merges blur samples fNNNN_k.png in linear light (or takes fNNNN.png),
- enemy scope view (STATE mode 'scope'): round field with a 4 f iris in/out, PE three-post reticle, feathered edge,
  eye-relief crescent, edge fringe, dark eyepiece housing outside; cold grade that keeps the colour of bright FX
  (the gold breath cloud stays gold),
- peach (#F5B88A) outline pulse on the giveaway (STATE outline) with a dark under-stroke so it reads on snow,
- S10 dashed ghost of the vanished plume, S13/S17 eye->post arrow, S16 clearing reflection in the enemy objective,
- S18 peach pin on your mound,
- white-out (S19), white-in + warm backlit eyelids with a flutter + wake blur (S20), white flash (S21),
- lens FX on the 3D shots (bloom over the near-clipped highlights, 12 % vignette, 0.4 % radial CA),
- 0.5 % grain + TPDF dither before the 8-bit write (no banding in the sky gradients).
Works at any size (scales from 1080x1920)."""
import sys, os, json, glob, math
import numpy as np
import cv2

IN, OUT, ST = sys.argv[1:4]
A, B = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1, 1053)
S = json.load(open(ST))
os.makedirs(OUT, exist_ok=True)
PEACH = np.array([138, 184, 245], np.float32) / 255.0      # BGR of #F5B88A
DARK = np.array([20, 20, 20], np.float32) / 255.0          # #141414 under-stroke
PALE = np.array([255, 225, 190], np.float32) / 255.0       # pale blue (BGR)
LID = np.array([0.13, 0.18, 0.36], np.float32)             # warm backlit eyelid (BGR)

# scope insert ranges (for the iris in/out)
SEG = []
for _f in range(1, 1054):
    _sc = S.get(str(_f), {}).get('mode') == 'scope'
    if _sc and (not SEG or SEG[-1][1] != _f - 1):
        SEG.append([_f, _f])
    elif _sc:
        SEG[-1][1] = _f


def seg_of(f):
    for a, b in SEG:
        if a <= f <= b:
            return a, b
    return None


def to_lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def load(f):
    ks = sorted(glob.glob(os.path.join(IN, 'f%04d_*.png' % f)))
    if ks:
        acc = None
        for k in ks:
            im = to_lin(cv2.imread(k, cv2.IMREAD_UNCHANGED)[:, :, :3].astype(np.float32) / 255.0)
            acc = im if acc is None else acc + im
        return to_srgb(acc / len(ks)).astype(np.float32)
    p = os.path.join(IN, 'f%04d.png' % f)
    return cv2.imread(p, cv2.IMREAD_UNCHANGED)[:, :, :3].astype(np.float32) / 255.0


def ss(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ssa(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def over(img, mask, col, a=1.0):
    m = (mask * a)[:, :, None]
    return img * (1 - m) + col[None, None, :] * m


def lum(img):
    return img @ np.array([0.114, 0.587, 0.299], np.float32)


def radial_scale(ch, s):
    """scale one channel about the frame centre by s (radial chromatic aberration)."""
    h, w = ch.shape
    M = np.float32([[s, 0, (1 - s) * w / 2], [0, s, (1 - s) * h / 2]])
    return cv2.warpAffine(ch, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def scope(img, s, f):
    h, w = img.shape[:2]
    k = w / 1080.0
    sg = seg_of(f)
    io = 1.0
    if sg:                                  # 4 f iris: opens from 35 % on the first frames, closes on the last
        a, b = sg
        io = min(0.35 + 0.65 * ss((f - a + 1) / 4.0), 0.35 + 0.65 * ss((b - f + 1) / 4.0))
    cx, cy, R = w * 0.5, h * 0.47, w * 0.47 * io
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot(xx - cx, yy - cy) / R
    # radial fringe at the field edge (the scope glass, not our camera lens)
    b_, g_, r_ = cv2.split(img)
    img = cv2.merge([radial_scale(b_, 1.0 - 0.004), g_, radial_scale(r_, 1.0 + 0.004)])
    # cold green-grey grade; bright FX keep their own colour (the gold cloud stays gold), field pulled down
    L = lum(img)[:, :, None]
    cold = (L * np.array([0.86, 0.97, 0.88], np.float32) * 0.92 + img * 0.25) * 0.85
    keep = ssa((L - 0.70) / 0.25)
    img = cold * (1 - keep) + img * keep
    # soft inner vignette + the eye-relief crescent (eye a touch off-axis, drifting slowly)
    img = img * (1 - 0.35 * np.clip((r - 0.55) / 0.45, 0, 1) ** 2)[:, :, None]
    ang = 2.3 + 0.25 * math.sin(f * 0.07)
    ox, oy = math.cos(ang) * 0.10 * R, math.sin(ang) * 0.10 * R
    r2 = np.hypot(xx - (cx + ox), yy - (cy + oy)) / R
    cres = ssa((r2 - 0.86) / 0.16) * (r < 1.0)
    img = img * (1 - 0.75 * cres)[:, :, None]
    # feathered field edge with a thin bright rim, then the dark eyepiece housing (graded, not flat black)
    rim = np.exp(-((r - 1.0) / 0.012) ** 2)
    img = img + rim[:, :, None] * np.array([0.10, 0.16, 0.22], np.float32)
    out_m = ssa((r - 0.985) / 0.03)
    house = np.array([0.030, 0.034, 0.036], np.float32)[None, None, :] * (1.0 + 0.9 * np.exp(-((r - 1.06) / 0.05) ** 2))[:, :, None]
    house = house * (1.0 - 0.6 * np.clip((r - 1.1) / 0.8, 0, 1))[:, :, None]
    img = img * (1 - out_m[:, :, None]) + house * out_m[:, :, None]
    # PE reticle: pointed post from the bottom to the centre, two horizontal posts from the sides with a gap
    lay = np.zeros((h, w), np.float32)
    t = int(round(9 * k))
    gap = int(round(26 * k))
    tip = np.array([[cx, cy], [cx - 9 * k, cy + 34 * k], [cx + 9 * k, cy + 34 * k]], np.int32)
    cv2.fillPoly(lay, [tip], 1.0, cv2.LINE_AA)
    cv2.rectangle(lay, (int(cx - t), int(cy + 34 * k)), (int(cx + t), int(cy + R + 10)), 1.0, -1, cv2.LINE_AA)
    cv2.rectangle(lay, (int(cx - R - 10), int(cy - t * 0.8)), (int(cx - gap - 40 * k), int(cy + t * 0.8)), 1.0, -1, cv2.LINE_AA)
    cv2.rectangle(lay, (int(cx + gap + 40 * k), int(cy - t * 0.8)), (int(cx + R + 10), int(cy + t * 0.8)), 1.0, -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.8 * k) * (r < 1.0)
    img = over(img, lay, np.array([0.02, 0.025, 0.02], np.float32), 0.96)
    return img


RING_R = {'puff': (100, 112), 'cloud': (70, 120), 'lens': (60, 110)}


def ring(img, p, t, kind='', fade=1.0, f_in=99):
    if p is None or t <= 0 or p[2] <= 0 or fade <= 0:
        return img
    h, w = img.shape[:2]
    k = w / 1080.0
    x, y = p[0] * k, p[1] * k
    a = 1.0 if f_in < 8 else (1 - 0.45 * ss((t - 0.6) / 0.4))
    a *= fade
    rad0, rad1 = RING_R.get(kind, (46, 96))
    rr = (rad0 + (rad1 - rad0) * (1 - (1 - min(1, t)) ** 3)) * k
    lay = np.zeros((h, w), np.float32)
    und = np.zeros((h, w), np.float32)
    cv2.circle(lay, (int(x), int(y)), int(rr), 1.0, int(12 * k), cv2.LINE_AA)
    cv2.circle(und, (int(x), int(y)), int(rr), 1.0, int(18 * k), cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 9 * k)
    img = over(img, cv2.GaussianBlur(und, (0, 0), 1.5 * k), DARK, 0.60 * a)
    img = over(img, np.clip(glow * 1.2, 0, 1), PEACH, 0.40 * a)
    return over(img, lay, PEACH, a)


def ghost_plume(img, base, top, a):
    if a <= 0 or base is None or top is None:
        return img
    h, w = img.shape[:2]
    k = w / 1080.0
    bx, by = base[0] * k, base[1] * k
    tx, ty = top[0] * k, top[1] * k
    cx, cy = (bx + tx) / 2, (by + ty) / 2
    ax_ = max(30 * k, math.hypot(tx - bx, ty - by) * 0.5)
    bx_ = max(40 * k, ax_ * 0.28)
    # keep the dashed outline inside the frame (it sat half off the right edge)
    m = 24 * k
    cx = min(max(cx, bx_ + m), w - bx_ - m)
    cy = min(max(cy, ax_ * 0.3 + m), h - ax_ * 0.3 - m)
    ang = math.degrees(math.atan2(ty - by, tx - bx)) + 90
    lay = np.zeros((h, w), np.float32)
    und = np.zeros((h, w), np.float32)
    for i in range(30):
        a0 = i * 12
        cv2.ellipse(lay, (int(cx), int(cy)), (int(bx_), int(ax_)), ang, a0, a0 + 7, 1.0, int(10 * k), cv2.LINE_AA)
        cv2.ellipse(und, (int(cx), int(cy)), (int(bx_), int(ax_)), ang, a0, a0 + 7, 1.0, int(16 * k), cv2.LINE_AA)
    img = over(img, und, DARK, 0.55 * a)
    return over(img, lay, PEACH, 0.95 * a)


def arrow(img, p0, p1, a, col=PALE):
    if a <= 0 or p0 is None or p1 is None:
        return img
    h, w = img.shape[:2]
    k = w / 1080.0
    q0 = np.array(p0[:2]) * k
    q1 = np.array(p1[:2]) * k
    d = q1 - q0
    L = np.linalg.norm(d)
    if L < 5:
        q1 = q0 + np.array([0, -120 * k])
        d = q1 - q0
        L = np.linalg.norm(d)
    q1 = q0 + d * ss(a / 0.6)
    lay = np.zeros((h, w), np.float32)
    cv2.arrowedLine(lay, tuple(int(v) for v in q0), tuple(int(v) for v in q1), 1.0, int(6 * k), cv2.LINE_AA, tipLength=min(0.35, 40 * k / max(L, 1)))
    return over(img, lay, col, 0.9 * ss(a / 0.2))


def reflection(img, p, a, lens):
    """S16: the clearing mirrored in the enemy's objective (sky, the dark tree line, the bright snow of your
    mound), bent like a dome, so the glass reads as glass and not a dark-blue void."""
    if p is None or a <= 0 or p[2] <= 0:
        return img
    h, w = img.shape[:2]
    k = w / 1080.0
    R = 0.017 / p[2] * lens / 36.0 * 1920 * k
    if R < 6:
        return img
    x, y = p[0] * k, p[1] * k
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = (xx - x) / R, (yy - y) / R
    rr = np.hypot(u, v)
    disc = ssa((1.0 - rr) / 0.06)
    vb = v + 0.25 * u * u                    # curved horizon on the dome
    sky = np.array([0.95, 0.90, 0.82], np.float32)
    trees = np.array([0.20, 0.22, 0.18], np.float32)
    snow = np.array([0.93, 0.94, 0.96], np.float32)
    t1 = ssa((vb + 0.05) / 0.10)[:, :, None]
    t2 = ssa((vb - 0.18) / 0.10)[:, :, None]
    plate = sky * (1 - t1) + trees * t1
    plate = plate * (1 - t2) + snow * t2
    plate = plate * (1.0 - 0.55 * ssa((rr - 0.55) / 0.45))[:, :, None]          # darker toward the rim
    hot = np.exp(-(((u + 0.35) / 0.16) ** 2 + ((v + 0.42) / 0.09) ** 2))        # window highlight
    plate = plate + hot[:, :, None] * 0.6
    m = (disc * a * 0.75)[:, :, None]
    return img * (1 - m) + np.clip(plate, 0, 1) * m


def pin(img, p, a):
    """S18: a peach map pin over your mound in the wide."""
    if p is None or a <= 0 or p[2] <= 0:
        return img
    h, w = img.shape[:2]
    k = w / 1080.0
    x, y = p[0] * k, p[1] * k
    lay = np.zeros((h, w), np.float32)
    und = np.zeros((h, w), np.float32)
    lift = 70 * k
    rr = 26 * k
    for L_, th in ((lay, 10), (und, 16)):
        cv2.circle(L_, (int(x), int(y - lift)), int(rr), 1.0, int(th * k), cv2.LINE_AA)
        tri = np.array([[x - rr * 0.62, y - lift + rr * 0.8], [x + rr * 0.62, y - lift + rr * 0.8], [x, y - 6 * k]], np.int32)
        cv2.fillPoly(L_, [tri], 1.0, cv2.LINE_AA)
        cv2.circle(L_, (int(x), int(y)), int(5 * k), 1.0, -1, cv2.LINE_AA)
    img = over(img, cv2.GaussianBlur(und, (0, 0), 1.5 * k), DARK, 0.6 * a)
    return over(img, lay, PEACH, a)


def lids(img, o):
    """eyelids opening: o 0 closed .. 1 open; warm, backlit (light through the skin), soft curved edges."""
    if o >= 0.999:
        return img
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - w / 2) / (w / 2)
    gap = (0.02 + 0.98 * o) * h * 0.55
    top = h / 2 - gap * (1 - 0.35 * u * u)
    bot = h / 2 + gap * (1 - 0.35 * u * u)
    soft = 22.0 * w / 1080
    m = np.clip(np.clip((top - yy) / soft + 0.5, 0, 1) + np.clip((yy - bot) / soft + 0.5, 0, 1), 0, 1)
    dist = np.minimum(np.abs(yy - top), np.abs(yy - bot)) / h
    glow = 0.55 + 0.75 * np.exp(-dist / 0.12)           # brighter near the lid edge, where the skin is thinnest
    col = LID[None, None, :] * glow[:, :, None] * (0.85 + 0.15 * (1 - u * u))[:, :, None]
    return img * (1 - m[:, :, None]) + col * m[:, :, None]


def lensfx(img):
    """3D shots: bloom over the near-clipped highlights (the sunlit snow sits below the knee), 12 % vignette,
    0.4 % radial chromatic aberration."""
    h, w = img.shape[:2]
    k = w / 1080.0
    lin = to_lin(img)
    src = np.clip((lin - 0.90) / 0.10, 0, 1) * lin
    if src.max() > 0.01:
        b1 = cv2.GaussianBlur(src, (0, 0), 10 * k)
        b2 = cv2.GaussianBlur(src, (0, 0), 40 * k)
        warm = np.array([0.85, 0.95, 1.0], np.float32)
        lin = lin + (0.35 * b1 + 0.25 * b2) * warm
    img = to_srgb(lin).astype(np.float32)
    b_, g_, r_ = cv2.split(img)
    img = cv2.merge([radial_scale(b_, 1.0 - 0.002), g_, radial_scale(r_, 1.0 + 0.002)])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rn = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) / math.sqrt(2)
    return img * (1 - 0.12 * ssa((rn - 0.35) / 0.65))[:, :, None]


def finish(img, f):
    """0.5 % grain + TPDF dither, deterministic per frame."""
    rng = np.random.default_rng(1009 + f)
    h, w = img.shape[:2]
    g = rng.standard_normal((h, w), dtype=np.float32) * 0.005
    tp = rng.random((h, w, 3), dtype=np.float32) + rng.random((h, w, 3), dtype=np.float32) - 1.0
    return np.clip((img + g[:, :, None]) * 255 + tp + 0.5, 0, 255).astype(np.uint8)


def ring_age(f, kind):
    """frames since the ring of this kind first showed (counted back through the state: any render order)."""
    f0 = f
    while f0 > 1:
        pv = S.get(str(f0 - 1), {}).get('outline')
        if not pv or pv[0] != kind or pv[2] <= 0:
            break
        f0 -= 1
    return f - f0


for f in range(A, B + 1):
    st = S.get(str(f), {})
    img = load(f)
    h, w = img.shape[:2]
    if st.get('wake_blur', 0) > 0:
        r = st['wake_blur'] * 22 * w / 1080
        if r > 0.3:
            img = cv2.GaussianBlur(img, (0, 0), r)
    if st.get('mode') == 'scope':
        img = scope(img, st, f)
    elif 'lids' not in st:
        img = lensfx(img)
    rf = st.get('reflection')
    if rf:
        img = reflection(img, rf[0], rf[1], st.get('lens', 50.0))
    ol = st.get('outline')
    if ol and ol[2] > 0:
        img = ring(img, ol[1], ol[2], ol[0], st.get('outline_fade', 1.0), ring_age(f, ol[0]))
    gp = st.get('ghost_plume', 0)
    if gp:
        img = ghost_plume(img, st.get('plume_base'), st.get('plume_top'), gp)
    ae = st.get('arrow_eye_post', 0)
    if ae:
        img = arrow(img, st.get('notch'), st.get('post'), ae)
    if st.get('pin_a', 0) > 0:
        img = pin(img, st.get('pin'), st['pin_a'])
    if 'lids' in st:
        img = lids(img, st['lids'])
    wo = max(st.get('whiteout', 0), st.get('whitein', 0), st.get('whiteflash', 0))
    if wo > 0:
        img = img * (1 - wo) + np.array([0.93, 0.95, 0.96], np.float32) * wo
    cv2.imwrite(os.path.join(OUT, 'f%04d.png' % f), finish(img, f))
    if f % 50 == 0:
        print('post', f, flush=True)
print('POST DONE', A, B)
