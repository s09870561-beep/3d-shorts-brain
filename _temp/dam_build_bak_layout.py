"""Dam reel world layout: analytic valley + numpy heightfield shared by every build module.
Units: metres (diorama scale ~1:10). River flows +X (left->right seen from the front camera). Cutaway face at Y = 0.
Dam axis at X = 0..2.75 (upstream face x=0). Village downstream right (x 7.5..12.5, y 5..10.5)."""
import math
import numpy as np

# ------------------------------------------------------------------ key numbers
RES_LVL = 2.70           # full reservoir level (B5-B8)
CREST = 3.15             # gravity dam / thin wall crest
DAM_X0, DAM_CREST_W, DAM_TOE_X = 0.0, 0.45, 2.75
DAM_Y1 = 6.30            # dam far end (butts the spillway wall)
SPILL_Y0, SPILL_Y1 = 6.30, 7.30      # spillway channel (between dam end and hillside)
SPILL_CREST = 2.72
SPILL_X0, SPILL_X1 = -2.6, 2.9        # horizontal approach channel
CHUTE = [(2.9, 6.80), (4.6, 6.05), (6.3, 5.05), (7.35, 4.35)]   # stepped chute centreline (x, y)
CHUTE_Z1 = -0.35                      # chute toe level
PH_X0, PH_X1, PH_Y0, PH_Y1, PH_Z = 2.95, 5.05, 0.0, 2.30, 0.18   # powerhouse plinth
PEN_Y, PEN_Z, PEN_R = 0.95, 0.46, 0.125                          # penstock axis
PIT_X0, PIT_X1, PIT_Y1, PIT_Z = 3.40, 4.50, 1.30, -0.42   # wheel pit footprint + floor
WHEEL_C = (3.95, 0.95, 0.98)          # Pelton wheel centre (x, y, z); axis along +Y
WHEEL_RP = 0.52                       # pitch radius (jet tangent)
GEN_C = (3.95, 2.12, 0.98)            # generator centre (axis +Y)
VILLAGE = (7.4, 13.2, 5.7, 11.6)      # x0, x1, y0, y1

X_DENSE, Y_DENSE = (-13.5, 13.5), (0.0, 17.5)
X_ALL, Y_ALL = (-60.0, 60.0), (0.0, 85.0)
RES, RES_OUT = 0.04, 0.32
BASE_Z = -9.5          # deep enough that the high 22 mm valley camera never sees under the block


def smooth(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t): return a + (b - a) * t


# ------------------------------------------------------------------ numpy gradient noise
_rng = np.random.RandomState(1337)
_P = np.concatenate([_rng.permutation(256)] * 2)
_G = np.stack([np.cos(np.arange(256) * 2 * np.pi / 256 * 7.0 + 0.3), np.sin(np.arange(256) * 2 * np.pi / 256 * 7.0 + 0.3)], 1)
_G = _G[_rng.permutation(256)]


def perlin(x, y):
    xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64)
    xf = x - xi; yf = y - yi; xi &= 255; yi &= 255
    u = xf * xf * xf * (xf * (xf * 6 - 15) + 10); v = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    def g(ix, iy, dx, dy):
        h = _P[_P[ix] + iy]; gr = _G[h]
        return gr[..., 0] * dx + gr[..., 1] * dy
    n00 = g(xi, yi, xf, yf); n10 = g(xi + 1, yi, xf - 1, yf)
    n01 = g(xi, yi + 1, xf, yf - 1); n11 = g(xi + 1, yi + 1, xf - 1, yf - 1)
    return lerp(lerp(n00, n10, u), lerp(n01, n11, u), v) * 1.4


def fbm(x, y, oct=5, lac=2.03, gain=0.5, seed=0.0):
    a, f, s, norm = 1.0, 1.0, 0.0, 0.0
    for i in range(oct):
        s = s + a * perlin(x * f + seed * 17.3 + i * 31.7, y * f - seed * 9.1 + i * 13.3); norm += a
        a *= gain; f *= lac
    return s / norm


def ridged(x, y, oct=5, seed=0.0):
    a, f, s, norm = 1.0, 1.0, 0.0, 0.0
    for i in range(oct):
        n = 1.0 - np.abs(perlin(x * f + seed * 5.1 + i * 7.7, y * f + seed * 3.3 - i * 11.1))
        s = s + a * n * n; norm += a; a *= 0.5; f *= 2.1
    return s / norm


# ------------------------------------------------------------------ river
def yc(x):
    x = np.asarray(x, dtype=float); t = smooth(-0.6, 2.6, x)
    return 0.55 + 3.0 * t + 0.20 * np.sin(x * 0.37 + 1.0) * (1 - t) + 0.30 * np.sin(x * 0.23 - 1.2) * smooth(4.0, 9.0, x)


def half_w(x): return 1.75 - 0.55 * smooth(-0.6, 2.6, x)


def zbed(x): return -0.62 - 0.035 * np.asarray(x, dtype=float)


def zbank(x): return zbed(x) + 0.78


def river_level(x, state_off=0.50):
    """Free-flowing river surface (no dam)."""
    return zbed(x) + state_off


# ------------------------------------------------------------------ heightfield
def _seg_dist(px, py, pts):
    """distance from points to a polyline, and the param (0..1 along total length)"""
    best = np.full(px.shape, 1e9); par = np.zeros(px.shape)
    L = [0.0]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(bx - ax, by - ay))
    for k, ((ax, ay), (bx, by)) in enumerate(zip(pts, pts[1:])):
        dx, dy = bx - ax, by - ay; l2 = dx * dx + dy * dy
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / l2, 0, 1)
        d = np.hypot(px - (ax + t * dx), py - (ay + t * dy))
        m = d < best; best = np.where(m, d, best); par = np.where(m, (L[k] + t * math.sqrt(l2)) / L[-1], par)
    return best, par


def height(X, Y, detail=True):
    """Terrain height (m). X, Y arrays."""
    X = np.asarray(X, dtype=float); Y = np.asarray(Y, dtype=float)
    c = yc(X); w = half_w(X); dy = Y - c; a = np.abs(dy) / w
    zb, zk = zbed(X), zbank(X)
    # riverbed: flat-ish bottom, cobbly undulation
    s = smooth(0.22, 1.0, a)
    chan = zb + (zk - zb) * s + 0.06 * fbm(X * 1.7, Y * 1.7, 3, seed=2) * (1 - s)
    # near (front) side of the channel: low terrace (powerhouse / gravel bar)
    d_front = np.maximum(-dy - w, 0.0)
    near = zk + 0.20 * smooth(0.0, 0.9, d_front) + 0.05 * fbm(X * 0.9, Y * 0.9, 3, seed=5)
    # far side: floodplain -> hills -> mountains
    d = np.maximum(dy - w, 0.0)
    n1 = fbm(X * 0.11, Y * 0.11, 5, seed=1)
    hill_h = (5.3 + 1.6 * n1 + 1.2 * np.sin(X * 0.19 + 0.7)) * (1 - 0.62 * smooth(4.5, 9.5, X))
    hill = zk + 0.32 * smooth(0.0, 1.6, d) + hill_h * smooth(0.7, 6.2, d) ** 1.15
    # gullies (erosion) running downhill on the hill band
    gul = ridged(X * 0.42 + 0.3 * fbm(X * 0.2, Y * 0.2, 2, seed=8), Y * 0.06, 3, seed=4)
    gmask = smooth(0.1, 0.6, fbm(X * 0.15 + 2, Y * 0.15, 2, seed=14) + 0.3)
    hill = hill - 0.12 * smooth(0.6, 0.97, gul) * gmask      # softened 0.32 -> 0.12: no diagonal ribbing * smooth(1.5, 4.0, d) * (1 - smooth(9.0, 12.0, Y))
    # mountains (ridged peaks, rising away from camera)
    rmt = ridged(X * 0.045 + 3.0, Y * 0.06, 6, seed=3)
    y_on = 11.0 + 3.0 * smooth(5.0, 10.0, X)
    mtn = (1.6 + 3.8 * rmt + 2.0 * fbm(X * 0.03, Y * 0.03, 4, seed=6)) * smooth(y_on, y_on + 9.0, Y)   # lowered: sky above the range
    far = 4.0 * smooth(28.0, 75.0, Y) * (0.6 + 0.8 * ridged(X * 0.025 - 1.0, Y * 0.025, 5, seed=9))
    hill = hill + mtn + far
    # stepped strata on steep bands (weathered rock benches)
    step = 0.55
    zq = np.floor(hill / step) * step + step * smooth(0.55, 1.0, (hill / step) % 1.0)
    cliffmask = smooth(0.35, 0.75, fbm(X * 0.08 + 5, Y * 0.08, 3, seed=11) + 0.5) * smooth(3.0, 6.0, d)
    hill = lerp(hill, zq, 0.18 * cliffmask)                  # benches 0.55 -> 0.18: no stripe terracing
    # village shelf (downstream right)
    vx0, vx1, vy0, vy1 = VILLAGE
    wv = smooth(vx0 - 3.2, vx0 + 0.4, X) * (1 - smooth(vy1 - 0.4, vy1 + 2.2, Y)) * (1 - smooth(vx1 + 0.8, vx1 + 3.0, X))
    vill = zk + 0.55 + 0.085 * np.maximum(Y - (c + w), 0) + 0.10 * fbm(X * 0.5, Y * 0.5, 3, seed=7)
    hill = lerp(hill, np.minimum(hill, vill) * 0.25 + vill * 0.75, wv * smooth(0.2, 1.4, d))
    z = np.where(dy < 0, np.where(a < 1, chan, near), np.where(a < 1, chan, hill))
    # powerhouse terrace (flat, just above bank)
    wp = smooth(PH_X0 - 0.9, PH_X0 - 0.1, X) * (1 - smooth(PH_X1 + 0.2, PH_X1 + 1.2, X)) * (1 - smooth(PH_Y1 - 0.2, PH_Y1 + 0.7, Y))
    z = lerp(z, PH_Z - 0.02, wp)
    # Pelton wheel pit / tailrace: carved to below the pit floor so the terrace grass never covers it
    pit = (X > PIT_X0 - 0.02) & (X < PIT_X1 + 0.02) & (Y < PIT_Y1 + 0.02)
    z = np.where(pit, np.minimum(z, PIT_Z - 0.06), z)
    # dam foundation bench (z just below crest-side ground), keyed under the dam footprint
    # spillway: horizontal approach channel + chute
    sd, _ = _seg_dist(X, Y, [(SPILL_X0 - 1.2, (SPILL_Y0 + SPILL_Y1) / 2), (SPILL_X1, (SPILL_Y0 + SPILL_Y1) / 2)])
    zs = SPILL_CREST - 0.06
    ws = 1 - smooth(0.62, np.where(Y > (SPILL_Y0 + SPILL_Y1) / 2, 1.9, 1.35), sd)
    ws = ws * smooth(SPILL_X0 - 2.8, SPILL_X0 - 1.0, X) * (1 - smooth(SPILL_X1 + 0.1, SPILL_X1 + 0.9, X))
    z = lerp(z, np.minimum(z, zs), ws)
    cd, cp = _seg_dist(X, Y, CHUTE)
    zc = lerp(SPILL_CREST - 0.06, CHUTE_Z1 - 0.06, cp)
    wc = 1 - smooth(0.62, 1.3, cd)
    z = lerp(z, np.minimum(z, zc), wc)
    if detail:
        z = z + 0.035 * fbm(X * 2.3, Y * 2.3, 4, seed=12) * smooth(0.3, 1.5, d) + 0.012 * fbm(X * 7.0, Y * 7.0, 2, seed=13)
    return z


def dam_section_x(z):
    """Downstream face x at height z (gravity dam)."""
    return DAM_X0 + DAM_CREST_W + (CREST - 0.35 - np.minimum(z, CREST - 0.35)) * (DAM_TOE_X - DAM_CREST_W) / (CREST - 0.35 + 0.45)


def axis(x0, x1, dense, res, res_out):
    a = np.arange(dense[0], dense[1] + 1e-9, res)
    left = np.arange(dense[0] - res_out, x0 - 1e-9, -res_out)[::-1]
    right = np.arange(dense[1] + res_out, x1 + 1e-9, res_out)
    if len(left) and left[0] > x0: left = np.concatenate([[x0], left])
    return np.concatenate([left, a, right])


def grid():
    xs = axis(X_ALL[0], X_ALL[1], X_DENSE, RES, RES_OUT)
    ys = np.arange(Y_DENSE[0], Y_DENSE[1] + 1e-9, RES)
    ys = np.concatenate([ys, np.arange(Y_DENSE[1] + RES_OUT, Y_ALL[1] + 1e-9, RES_OUT)])
    X, Y = np.meshgrid(xs, ys)
    return xs, ys, X, Y


_cache = {}


def field():
    if "f" not in _cache:
        xs, ys, X, Y = grid(); Z = height(X, Y)
        _cache["f"] = (xs, ys, Z)
    return _cache["f"]


def h_at(x, y):
    """Bilinear lookup of the built heightfield."""
    xs, ys, Z = field()
    x = np.asarray(x, dtype=float); y = np.asarray(y, dtype=float)
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2); j = np.clip(np.searchsorted(ys, y) - 1, 0, len(ys) - 2)
    tx = (x - xs[i]) / (xs[i + 1] - xs[i]); ty = (y - ys[j]) / (ys[j + 1] - ys[j])
    return (Z[j, i] * (1 - tx) * (1 - ty) + Z[j, i + 1] * tx * (1 - ty) + Z[j + 1, i] * (1 - tx) * ty + Z[j + 1, i + 1] * tx * ty)
