"""python post.py IN_DIR OUT_DIR STATE.json [A B]
Per-frame 2D layer over the rendered frames (captions/stats come later in libass):
- merges blur samples fNNNN_k.png in linear light (or takes fNNNN.png),
- enemy scope view (STATE mode 'scope'): round field, PU three-post reticle, lens edge, cold grade,
- peach (#F5B88A) outline pulse on the giveaway (STATE outline),
- S10 dashed ghost of the vanished plume, S13 eye->post arrow,
- white-out (S19), white-in + eyelids + wake blur (S20), white flash (S21).
Works at any size (scales from 1080x1920)."""
import sys, os, json, glob, math
import numpy as np
import cv2

IN, OUT, ST = sys.argv[1:4]
A, B = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1, 1053)
S = json.load(open(ST))
os.makedirs(OUT, exist_ok=True)
PEACH = np.array([138, 184, 245], np.float32) / 255.0      # BGR of #F5B88A
PALE = np.array([255, 225, 190], np.float32) / 255.0       # pale blue (BGR)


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
        return to_srgb(acc / len(ks))
    p = os.path.join(IN, 'f%04d.png' % f)
    return cv2.imread(p, cv2.IMREAD_UNCHANGED)[:, :, :3].astype(np.float32) / 255.0


def ss(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def over(img, mask, col, a=1.0):
    m = (mask * a)[:, :, None]
    return img * (1 - m) + col[None, None, :] * m


def scope(img, s, f):
    h, w = img.shape[:2]
    cx, cy, R = w * 0.5, h * 0.47, w * 0.47
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot(xx - cx, yy - cy) / R
    # cold green-grey grade + soft inner vignette
    lum = (img @ np.array([0.114, 0.587, 0.299], np.float32))[:, :, None]
    cold = lum * np.array([0.86, 0.97, 0.88], np.float32) * 0.92 + img * 0.25
    img = cold * (1 - 0.35 * np.clip((r - 0.55) / 0.45, 0, 1) ** 2)[:, :, None]
    # lens edge: thin bright rim with a little chromatic fringe, black outside
    rim = np.exp(-((r - 1.0) / 0.012) ** 2)
    img = img + rim[:, :, None] * np.array([0.10, 0.16, 0.22], np.float32)
    out_m = np.clip((r - 1.0) / 0.006, 0, 1)
    img = img * (1 - out_m[:, :, None]) + np.array([0.012, 0.014, 0.013], np.float32) * out_m[:, :, None]
    # PU reticle: pointed post from the bottom to the centre, two horizontal posts from the sides with a gap
    lay = np.zeros((h, w), np.float32)
    k = w / 1080.0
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


def ring(img, p, t, rad0=46, rad1=96, dashed=False):
    if p is None or t <= 0 or p[2] <= 0:
        return img
    h, w = img.shape[:2]
    k = w / 1080.0
    x, y = p[0] * k, p[1] * k
    a = ss(t / 0.25) * (1 - 0.55 * ss((t - 0.6) / 0.4))
    rr = (rad0 + (rad1 - rad0) * (1 - (1 - min(1, t)) ** 3)) * k
    lay = np.zeros((h, w), np.float32)
    if dashed:
        for i in range(24):
            a0 = i * 15
            cv2.ellipse(lay, (int(x), int(y)), (int(rr), int(rr)), 0, a0, a0 + 9, 1.0, int(6 * k), cv2.LINE_AA)
    else:
        cv2.circle(lay, (int(x), int(y)), int(rr), 1.0, int(7 * k), cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 9 * k)
    img = over(img, np.clip(glow * 1.2, 0, 1), PEACH, 0.45 * a)
    return over(img, lay, PEACH, a)


def ghost_plume(img, base, top, a):
    if a <= 0 or base is None or top is None:
        return img
    h, w = img.shape[:2]
    k = w / 1080.0
    bx, by = base[0] * k, base[1] * k
    tx, ty = top[0] * k, top[1] * k
    lay = np.zeros((h, w), np.float32)
    cx, cy = (bx + tx) / 2, (by + ty) / 2
    ax_ = max(30 * k, abs(by - ty) * 0.5)
    bx_ = max(24 * k, abs(by - ty) * 0.22)
    ang = math.degrees(math.atan2(ty - by, tx - bx)) + 90
    for i in range(30):
        a0 = i * 12
        cv2.ellipse(lay, (int(cx), int(cy)), (int(bx_), int(ax_)), ang, a0, a0 + 7, 1.0, int(5 * k), cv2.LINE_AA)
    return over(img, lay, PEACH, 0.9 * a)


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


def lids(img, o):
    """eyelids opening: o 0 closed .. 1 open; curved edges, soft."""
    if o >= 0.999:
        return img
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - w / 2) / (w / 2)
    gap = (0.02 + 0.98 * o) * h * 0.55
    top = h / 2 - gap * (1 - 0.35 * u * u)
    bot = h / 2 + gap * (1 - 0.35 * u * u)
    soft = 18.0 * w / 1080
    m = np.clip((top - yy) / soft + 0.5, 0, 1) + np.clip((yy - bot) / soft + 0.5, 0, 1)
    return img * (1 - np.clip(m, 0, 1))[:, :, None] + np.array([0.01, 0.012, 0.02], np.float32) * np.clip(m, 0, 1)[:, :, None]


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
    ol = st.get('outline')
    if ol:
        img = ring(img, ol[1], ol[2])
    gp = st.get('ghost_plume', 0)
    if gp:
        img = ghost_plume(img, st.get('plume_base'), st.get('plume_top'), gp)
    ae = st.get('arrow_eye_post', 0)
    if ae:
        img = arrow(img, st.get('notch'), st.get('post'), ae)
    if 'lids' in st:
        img = lids(img, st['lids'])
    wo = max(st.get('whiteout', 0), st.get('whitein', 0), st.get('whiteflash', 0))
    if wo > 0:
        img = img * (1 - wo) + np.array([0.93, 0.95, 0.96], np.float32) * wo
    cv2.imwrite(os.path.join(OUT, 'f%04d.png' % f), np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8))
    if f % 50 == 0:
        print('post', f, flush=True)
print('POST DONE', A, B)
