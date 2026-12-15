"""Gate 3: ONE continuous single-take camera on CAM_RIG_MASTER (+ CAM_Main lens/DoF), baked per frame.
Key poses (frame, cam, target, lens, fstop) are interpolated per component with monotone cubic Hermite (Fritsch-
Carlson: smooth C1, never overshoots -> no floaty wobble); aim by look-at; impact tremors added in camera space.
Loop lock: frame N == frame 1 exactly (cine_04 village hero pose)."""
import bpy, math, json, os
import numpy as np
from mathutils import Vector, Quaternion
import dm_keys as K, dm_cam as CM

PV = CM.POSES["village_payoff"]                    # cine_04 hero = frame 1 = frame N
HERO03 = CM.POSES["gravity_turbine"]               # approved cine_03 hero (roaring jet)
SX, SY = (0.15, 0.85), (0.25, 0.85)                # 9:16 safe zone (x, y from the bottom)


def frame(pts, az, el, lens, fill=0.9, aspect=1080 / 1920):
    """Solve a camera that looks along a fixed direction (az/el in degrees: direction from the subject TO the camera)
    and places every hero point inside the safe zone shrunk by 'fill' (1 = touching the edges), as close as possible.
    Returns (cam_pos, target, lens)."""
    az, el = math.radians(az), math.radians(el)
    w = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    f = -w; r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    P = [Vector(p) for p in pts]; O = sum(P, Vector()) / len(P)
    A = [((p - O).dot(r), (p - O).dot(u), (p - O).dot(f)) for p in P]
    tv = 18.0 / lens; th = tv * aspect                      # AUTO sensor fit, portrait: 36 mm spans the height
    cx, cy = 0.5 * (SX[0] + SX[1]), 0.5 * (SY[0] + SY[1])
    X0, X1 = [(cx + (x - cx) * fill - 0.5) * 2 * th for x in SX]
    Y0, Y1 = [(cy + (y - cy) * fill - 0.5) * 2 * tv for y in SY]
    def feas(T):
        d = [c + T for (_, _, c) in A]
        if min(d) <= 0.3: return None
        alo = max(a - X1 * di for (a, _, _), di in zip(A, d)); ahi = min(a - X0 * di for (a, _, _), di in zip(A, d))
        blo = max(b - Y1 * di for (_, b, _), di in zip(A, d)); bhi = min(b - Y0 * di for (_, b, _), di in zip(A, d))
        return ((alo + ahi) / 2, (blo + bhi) / 2) if alo <= ahi and blo <= bhi else None
    lo, hi = 0.0, 60.0
    for _ in range(60):
        m = (lo + hi) / 2
        if feas(m) is None: lo = m
        else: hi = m
    ca, cb = feas(hi); C = O + r * ca + u * cb - f * hi
    return tuple(C), tuple(C + f * (hi + sum(a[2] for a in A) / len(A))), lens


def screen_point(pose, sx, sy, dist, aspect=1080 / 1920):
    """world point seen at screen (sx, sy) (0..1, y from the bottom) at 'dist' metres from the camera of pose (cam, tgt, lens)."""
    cam, tgt, lens = Vector(pose[0]), Vector(pose[1]), pose[2]
    f = (tgt - cam).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = r.cross(f)
    tv = 18.0 / lens; th = tv * aspect
    d = (f + r * ((sx - 0.5) * 2 * th) + u * ((sy - 0.5) * 2 * tv)).normalized()
    return cam + d * dist


# g4fix: loop pose = finale hero ~15 % tighter on wheel + dynamo + lines + cottages (frame 1 == frame N stays exact)
_pc, _pt = Vector(PV[0]), Vector(PV[1]); _w = (_pc - _pt).normalized()
PV_AZ, PV_EL = math.degrees(math.atan2(_w.y, _w.x)), math.degrees(math.asin(_w.z))
FINALE = [(3.95, 0.95, 1.62), (3.95, 2.12, 1.40), (3.95, 0.95, 0.30), (8.4, 7.2, 1.35), (10.9, 9.4, 1.25), (9.7, 8.6, 0.6)]
PV_POSE = (PV[0], PV[1], 25.0 * 1.15)          # same approved cine_04 position/aim, 15 % tighter lens


def K_(fr, pts, az, el, lens, fill=0.9, fstop=11.0):
    c, t, l = frame(pts, az, el, lens, fill); return (fr, c, t, l, fstop)


LINE = [(0.25, 0.28, 0.50), (0.25, 2.58, 0.50), (0.25, 0.0, -0.35), (0.40, 1.4, 0.0)]
JETS = [(1.15, 1.2, -0.2), (1.4, 0.4, -0.25)]
LAKE = [(-1.2, 1.6, 0.3), (-1.2, 0.0, 0.0)]
WALL = [(0.0, 0.0, 2.5), (0.0, 6.3, 2.5), (0.4, 7.0, 2.25), (0.0, 0.0, -0.4)]
CHUTE = [(0.4, 6.85, 2.25), (2.4, 6.86, 1.3), (4.05, 5.68, 0.1), (4.8, 4.2, -0.4)]
CUT = [(-1.65, 0.0, -0.55), (0.65, 0.0, 3.17), (0.65, 0.0, -1.25), (-1.8, 0.0, 2.72)]
UPPER = [(-1.8, 0.0, 1.55), (0.65, 0.0, 3.19), (-1.8, 0.0, 3.05), (0.65, 0.0, 1.55)]       # wall top + rising lake
CUTLOW = [(-1.6, 0.0, -0.55), (1.75, -0.1, -0.85), (0.3, 0.0, 1.0), (0.65, 0.0, -1.25)]
DAM = [(0.0, 0.0, 3.15), (2.93, 0.0, -1.2), (0.0, 0.0, -1.45), (0.0, 3.0, 3.15)]
PH = [(2.97, 0.95, 1.55), (3.95, 0.95, 0.98), (3.0, 0.0, 0.2), (4.55, 0.95, 0.45)]
GEN = [(3.95, 0.95, 1.5), (3.95, 2.12, 0.98), (3.4, 0.6, 0.3), (4.6, 2.6, 0.5)]
#        frame  hero points         az    el   lens  fill  f-stop
KEYS = [
    (1, PV_POSE[0], PV_POSE[1], PV_POSE[2], 11.0),                 # S01 loop pose, already moving (boulder #1 in frame)
    K_(12,  LINE + JETS + [(0.30, 3.02, 0.55)], -34, 44, 27.0, 0.86),        # whip-swoop onto the boulder line (boulder #1 lands f13)
    K_(100, LINE + JETS,            -30,  43,  28.0, 0.90),        # slow orbit: boulders keep slamming, water swells
    K_(178, LINE + JETS,            -27,  40,  30.0, 0.94),
    K_(198, LINE[:3] + JETS[:1],    -30,  34,  32.0, 1.00, 5.6),   # push-in on "gaps" (f189): red jets
    K_(212, LINE[:3] + JETS[:1],    -31,  35,  32.0, 0.98, 5.6),
    K_(232, LINE + LAKE,            -38,  40,  27.0, 0.90),        # crane up over the sealed wall (0.3 s early)
    K_(300, LINE + LAKE,            -43,  38,  27.0, 0.93),        # orbit with the rising lake
    K_(348, LINE + LAKE,            -46,  36,  27.0, 0.95),
    K_(374, LINE[:3] + [(0.9, 1.5, -0.1)], -33, 26, 32.0, 1.00, 5.6),   # punchy push: "rim" f374
    K_(440, LINE[:3] + [(0.9, 1.5, -0.1)], -31, 27, 32.0, 0.98, 5.6),   # overtop f407, washout tremor f444
    K_(478, LINE[:2] + [(1.6, 1.2, -0.3), (2.6, 1.5, -0.45)], -60, 32, 28.0, 0.90),   # pan downstream with the debris
    K_(512, LINE[:2] + [(1.6, 1.2, -0.3), (2.6, 1.5, -0.45)], -62, 36, 28.0, 0.92),
    K_(530, WALL,                   -52,  36,  26.0, 0.90),        # wall rises + spillway opening (f542)
    K_(566, WALL + CHUTE[:2],       -40,  38,  26.0, 0.92),
    K_(640, CHUTE + WALL[1:3],      -28,  36,  26.0, 0.92),        # track down the chute with the floodwater
    K_(706, CHUTE,                  -24,  33,  27.0, 0.95),
    K_(735, UPPER,                  -90,   6,  40.0, 0.92),        # dive in tight on the wall top + lake surface
    K_(805, UPPER,                  -90,   7,  40.0, 0.98),        # push while 3 courses stack up and the lake climbs
    K_(842, CUT,                    -90,   7,  40.0, 0.93),        # pull back: full depth as the pressure scale ignites
    K_(900, CUT,                    -88,   6,  40.0, 0.98),        # hold the full wall while the top arrows land
    K_(955, CUTLOW + CUT[:1],       -90,   4,  40.0, 0.92),        # tilt down with the arrows building top->bottom
    K_(1003, CUTLOW,                -88,   3,  42.0, 1.00, 5.6),   # tension push into the base: "cracks" f1004
    K_(1040, CUTLOW,                -87,   3,  42.0, 0.98, 5.6),
    K_(1068, DAM,                  -114,  22,  30.0, 0.80),        # pull back into a 3/4 arc
    K_(1140, DAM,                   -92,  24,  30.0, 0.86),
    K_(1219, DAM,                   -66,  22,  30.0, 0.92),        # confident arc while the dam thickens
    K_(1245, PH,                    -58,  26,  30.0, 0.90),        # glide down the dam face to the powerhouse
    K_(1278, PH,                    -55,  24,  30.0, 0.92),        # pit reveal + assembly
    K_(1300, [(2.97, 0.95, 2.35), (2.97, 0.95, 0.55), (3.95, 0.95, 0.98), (4.5, 0.95, 0.55)], -50, 18, 34.0, 0.82, 5.6),   # push to the gate: "gate" f1284, handwheel
    (1350, (5.75, -2.30, 1.80), (3.45, 1.02, 0.80), 32.0, 5.6),
    (1378, HERO03[0], HERO03[1], HERO03[2], 5.6),                  # approved cine_03 hero: "roaring jet" f1378
    (1410, (6.10, -2.60, 1.84), (3.60, 1.10, 0.74), 32.0, 5.6),
    K_(1440, GEN,                   -70,  34,  28.0, 0.90),        # pull back past the spinning wheel + dynamo
    (1505, (2.60, -3.00, 3.10), (7.50, 5.50, 0.90), 26.0, 11.0),   # follow the golden pulse along the lines
    (1531, tuple(Vector(PV_POSE[0]) + Vector((0.07, -0.04, 0.01))), tuple(Vector(PV_POSE[1]) + Vector((-0.08, -0.06, 0.005))), PV_POSE[2], 11.0),
    (1554, tuple(Vector(PV_POSE[0]) + Vector((0.01, -0.001, 0.001))), PV_POSE[1], PV_POSE[2], 11.0),   # micro-drift ...
    (1560, PV_POSE[0], PV_POSE[1], PV_POSE[2], 11.0),              # ... lands EXACTLY on the frame-1 pose
]
SHAKES = [(13, 0.010, 2), (24, 0.008, 2), (35, 0.008, 2), (46, 0.007, 2), (57, 0.007, 2), (68, 0.006, 2), (79, 0.006, 2),
          (90, 0.006, 2), (444, 0.030, 3), (1004, 0.032, 3), (1378, 0.018, 2)]


def pchip(t, ts, ys):
    """monotone cubic Hermite (Fritsch-Carlson) per column of ys at times t."""
    ts = np.asarray(ts, float); ys = np.asarray(ys, float); h = np.diff(ts); d = np.diff(ys, axis=0) / h[:, None]
    m = np.zeros_like(ys)
    for i in range(1, len(ts) - 1):
        a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        m[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0.0)
    m[0] = d[0] * 0.5; m[-1] = 0.0                 # frame 1 already moving; the loop frame arrives at rest
    t = np.asarray(t, float); i = np.clip(np.searchsorted(ts, t) - 1, 0, len(ts) - 2)
    hh = h[i]; s = (t - ts[i]) / hh
    h00, h10, h01, h11 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s, -2 * s**3 + 3 * s**2, s**3 - s**2
    return h00[:, None] * ys[i] + h10[:, None] * hh[:, None] * m[i] + h01[:, None] * ys[i + 1] + h11[:, None] * hh[:, None] * m[i + 1]


def sample(N):
    fr = np.arange(1, N + 1)
    ts = [k[0] for k in KEYS]
    Y = np.array([[*k[1], *k[2], k[3], k[4]] for k in KEYS])
    V = pchip(fr, ts, Y)
    return fr, V


def build():
    sc = bpy.context.scene; N = sc.frame_end
    rig, cam = CM.rig()
    rig.rotation_mode = "QUATERNION"
    global KEYS
    b1 = bpy.data.objects.get("HERO_Boulder_5")                     # boulder #1 plunge: keep it in shot during the whip
    if b1 is not None and not any(k[0] == 6 for k in KEYS):
        sc.frame_set(6); bp = b1.matrix_world.translation.copy()
        k12 = next(k for k in KEYS if k[0] == 12)
        c6 = Vector(PV_POSE[0]).lerp(Vector(k12[1]), 0.40)
        KEYS = sorted(KEYS + [(6, tuple(c6), tuple(bp), 0.5 * (PV_POSE[2] + k12[3]), 11.0)], key=lambda k: k[0])
        sc.frame_set(1)
    fr, V = sample(N)
    loc, rot = [], []; prev = None
    for j, f in enumerate(fr):
        p = Vector(V[j, 0:3]); tg = Vector(V[j, 3:6])
        q = (tg - p).to_track_quat("-Z", "Y")
        sh = Vector((0, 0, 0))
        for (fs, amp, n) in SHAKES:                               # decaying jolt in camera space
            u = f - fs
            if 0 <= u <= n + 3:
                a = amp * math.exp(-0.9 * u) * (1 if u <= n else 0.35)
                sh += Vector((a * math.sin(2.7 * u + fs), a * math.cos(3.3 * u + 1.7 * fs), 0))
        p = p + q @ sh
        if prev is not None and prev.dot(q) < 0: q = -q
        prev = q; loc.append(p); rot.append(q)
    frs = [int(f) for f in fr]
    for i in range(3): K.bake(rig, "location", frs, [p[i] for p in loc], index=i)
    for i in range(4): K.bake(rig, "rotation_quaternion", frs, [q[i] for q in rot], index=i)
    cd = cam.data; cd.dof.use_dof = True
    K.bake(cd, "lens", frs, list(V[:, 6]))
    K.bake(cd, "dof.aperture_fstop", frs, list(V[:, 7]))
    K.bake(cd, "dof.focus_distance", frs, [float((Vector(V[j, 3:6]) - loc[j]).length) for j in range(len(fr))])
    print("CAMRIG PV_POSE", [round(x, 3) for x in PV_POSE[0]], [round(x, 3) for x in PV_POSE[1]], PV_POSE[2], "old", PV[0], PV[1])
    print("CAMRIG baked", len(fr), "frames; loop lock d=", (loc[0] - loc[-1]).length, "lens", V[0, 6], V[-1, 6])
