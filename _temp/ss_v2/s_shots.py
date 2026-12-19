"""Snow sniper: every animated value as a function of the (float) frame.
go(f) is called from a frame_change_pre handler (s_load.py). Shots register with @shot(a, b).
Word frames (snowsniper_timestamps.json): Minus 2, forty 16, Breathe 37, out 54, enemy 78, sniper 83,
aiming 107, cloud 123, So 137, mouth 163, snow 176, No 197, cloud 202, shot 233, blasts 246, white 286, puff 297,
pour 326, freezes 360, scope 390, fogs 401, flashes 433, sun 459, aim 484, iron 506, sights 514, lower 544,
flash 574, trees 587, sniper 617, you 639, fire 666, first 670, 100 706, 500 744, hits 763, exploding 806,
bullet 820, shatters 833, jaw 853, wake 874, day 893, war 901, ends 913, Simo 952, deadliest 993, history 1026.
"""
import bpy, math, sys
from mathutils import Vector, Quaternion, Matrix

sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import importlib
import layout, pose_lib as P, simo_pose
for _m in (layout, P, simo_pose):
    importlib.reload(_m)

N = 1053
O = bpy.data.objects
SHOTS = []
STATE = {}          # per-frame state written by shots, read by post (overlays)


def shot(a, b):
    def deco(fn):
        SHOTS.append((a, b, fn))
        return fn
    return deco


# ---------------- easing / paths ----------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lin(f, a, b):
    return clamp((f - a) / float(b - a)) if b != a else (1.0 if f >= b else 0.0)


def ss(t):                       # smoothstep
    t = clamp(t)
    return t * t * (3 - 2 * t)


def sm(t):                       # smootherstep
    t = clamp(t)
    return t * t * t * (t * (t * 6 - 15) + 10)


def eout(t, p=3.0):
    t = clamp(t)
    return 1 - (1 - t) ** p


def ein(t, p=3.0):
    t = clamp(t)
    return t ** p


def back_out(t, s=1.4):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def mix(a, b, t):
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    return Vector(a).lerp(Vector(b), t)


def crom(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def spline(pts, t):
    """Catmull-Rom through pts (list of Vectors), t in [0,1] by index."""
    pts = [Vector(p) for p in pts]
    n = len(pts) - 1
    x = clamp(t) * n
    i = min(int(x), n - 1)
    u = x - i
    p0 = pts[max(i - 1, 0)]
    p3 = pts[min(i + 2, n)]
    return crom(p0, pts[i], pts[i + 1], p3, u)


def keys(f, ks, ease=sm):
    """ks = [(frame, value), ...] -> eased piecewise interpolation."""
    if f <= ks[0][0]:
        return ks[0][1] if not isinstance(ks[0][1], (tuple, list)) else Vector(ks[0][1])
    for (fa, va), (fb, vb) in zip(ks, ks[1:]):
        if f <= fb:
            return mix(va, vb, ease(lin(f, fa, fb)))
    v = ks[-1][1]
    return v if not isinstance(v, (tuple, list)) else Vector(v)


def shake(f, f0, dur, amp, freq=2.3, seed=0.0):
    if f < f0 or f > f0 + dur:
        return Vector()
    t = (f - f0) / dur
    a = amp * (1 - t) ** 2
    return Vector((math.sin(f * freq * 3.1 + seed) * a, math.sin(f * freq * 2.3 + 1.7 + seed) * a * 0.6,
                   math.sin(f * freq * 2.7 + 4.1 + seed) * a))


# ---------------- scene handles ----------------
RIG = O['CAM_RIG_MASTER']
CAM = O['CAM']
SIMO_RIG = O['SIMO_RIG']
SIMO_ROOT = O['SIMO_ROOT']
RIFLE_S = O['RIFLE_S']
BASE_RS = RIFLE_S.matrix_world.copy()          # aiming pose (b3); recoil offsets from it per frame
SUN = O['SUN']
WORLD = bpy.context.scene.world.node_tree.nodes
DAY = {'q': SUN.rotation_quaternion.copy(), 'e': SUN.data.energy, 'bg': WORLD['Background'].inputs['Strength'].default_value
       if 'Background' in WORLD else 0.45}
LUMP = O['SNOW_LUMP']
CRUMBS = [O['SNOW_CRUMB_%d' % i] for i in range(10)]


def aim(pos, a, b, w):
    """Target point that turns the view from point a to point b by blending DIRECTIONS (slerp).
    Lerping a near and a far point jumps to the far one almost at once."""
    pos = Vector(pos)
    da = (Vector(a) - pos).normalized()
    db = (Vector(b) - pos).normalized()
    return pos + da.slerp(db, clamp(w), da) * 10.0


def keep_in(pos, target, pt, maxang):
    """Turn the view from `target` toward `pt` just enough that pt sits within maxang degrees of the centre."""
    pos = Vector(pos)
    d = (Vector(target) - pos).normalized()
    dp = (Vector(pt) - pos).normalized()
    ang = math.degrees(d.angle(dp, 0.0))
    if ang <= maxang:
        return Vector(target)
    return pos + d.slerp(dp, (ang - maxang) / ang) * 10.0


def cam(pos, target, lens=50.0, roll=0.0, fstop=None, focus=None):
    pos = Vector(pos)
    target = Vector(target)
    RIG.location = pos
    q = (target - pos).to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    RIG.rotation_quaternion = q
    CAM.data.lens = lens
    d = CAM.data.dof
    if fstop:
        d.use_dof = True
        d.aperture_fstop = fstop
        d.focus_distance = (Vector(focus) - pos).length if focus is not None else (target - pos).length
    else:
        d.use_dof = False
    STATE['cam'] = (pos, target, lens)


# ---------------- Simo ----------------
_last_pose = {}


def simo(**prm):
    key = tuple(sorted((k, (tuple(round(x, 5) for x in v) if hasattr(v, '__len__') else round(v, 5)))
                       for k, v in prm.items() if v is not None))
    key = key + (tuple(round(x, 5) for x in RIFLE_S.matrix_world.translation),
                 tuple(round(x, 5) for x in RIFLE_S.matrix_world.to_quaternion()))
    if _last_pose.get('k') == key:
        return
    simo_pose.pose(SIMO_RIG, SIMO_ROOT, RIFLE_S, **prm)
    _last_pose['k'] = key


def jaw(open_amt):
    pb = SIMO_RIG.pose.bones['jaw_09']
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = (open_amt * 0.22, 0, 0)


def face_pts():
    el = P.head(SIMO_RIG, 'eye_l_011')
    er = P.head(SIMO_RIG, 'eye_r_013')
    mo = (P.head(SIMO_RIG, 'mouth_l_015') + P.head(SIMO_RIG, 'mouth_r_016')) / 2
    return el, er, mo


def frost(grow):
    md = O['SIMO_BODY'].modifiers.get('FrostGN')
    if md:
        k = md.node_group.interface.items_tree['Grow'].identifier
        try:
            sk = getattr(md.properties.inputs, k)
            if abs(sk.value - grow) > 1e-4:
                sk.value = grow
        except Exception:
            if abs(md[k] - grow) > 1e-4:
                md[k] = grow


# ---------------- breath ----------------
BREATH = [O['BREATH_%d' % i] for i in range(5)]
BR_DIR = Vector((-0.40, 0.90, -0.02)).normalized()


def set_col(ob, c):
    """Colour-only changes are not re-synced by the render (ICE_PATCH stayed at its saved colour): touch the
    transform as well so the object is re-evaluated."""
    c = tuple(c)
    if any(abs(a - b) > 1e-6 for a, b in zip(ob.color, c)):
        ob.color = c
        ob.location = ob.location.copy()
        ob.update_tag()


def setfx(ob, dens, drift=Vector()):
    """Volume FX objects read density/drift from the object colour (EEVEE-safe)."""
    ob['dens'] = dens
    ob.color = (min(dens, 100.0) / 100.0, (drift.x % 10) / 10.0, (drift.y % 10) / 10.0, (drift.z % 10) / 10.0)


def puff(ob, f, t0, origin, direction, v0=1.1, r0=0.025, r1=0.30, life=48.0, dmax=6.0, rise=0.10, seed=0.0):
    age = (f - t0) / 30.0
    if f < t0 or f > t0 + life:
        setfx(ob, 0.0)
        ob.hide_render = True
        ob.hide_viewport = True
        return
    ob.hide_render = False
    ob.hide_viewport = False
    k = 2.2                                   # drag
    dist = v0 * (1 - math.exp(-k * age)) / k
    p = Vector(origin) + Vector(direction).normalized() * dist + Vector((0.05, 0, rise)) * age * age
    r = r0 + (r1 - r0) * (1 - math.exp(-2.6 * age))
    lf = (f - t0) / life
    # optical depth ~ constant while the puff grows: density ~ 1/r; dmax scales the peak opacity
    d = dmax * (0.6 / max(r, 0.02)) * eout(lin(lf, 0, 0.08), 2) * (1 - ss(lin(lf, 0.25, 1.0)))
    ob.location = p
    # a jet: stretched along its travel at first, relaxing to a round cloud as it slows
    stretch = 1.0 + 1.1 * math.exp(-1.6 * age)
    ob.scale = (r * 0.85, r * stretch, r * 0.8)
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = Vector(direction).normalized().to_track_quat('Y', 'Z') @ Quaternion((0, 1, 0), seed + age * 0.4)
    setfx(ob, d, Vector((seed * 3 + age * 0.7, seed * 1.7 - age * 0.5, seed + age * 0.3)))


def breath(f, exhales):
    """exhales = list of (t0, strength, [blob indices][, size, life]) -- blobs are reused, latest wins."""
    used = set()
    el, er, mo = face_pts()
    origin = mo + BR_DIR * 0.02
    for ex in exhales:
        t0, s, idx = ex[:3]
        size = ex[3] if len(ex) > 3 else 1.0
        life = ex[4] if len(ex) > 4 else 64.0
        for j, bi in enumerate(idx):
            if f >= t0 + j * 2.5 - 0.0:
                puff(BREATH[bi], f, t0 + j * 2.5, origin, BR_DIR + Vector((0.08 * (j - 1), 0, 0.05 * j)),
                     v0=1.0 * s, r1=(0.20 + 0.06 * j) * size, dmax=3.5 * s, seed=bi * 1.3 + t0 * 0.01, life=life)
                used.add(bi)
    for i, ob in enumerate(BREATH):
        if i not in used:
            setfx(ob, 0.0)
            ob.hide_render = True
            ob.hide_viewport = True


# ---------------- glints ----------------
def glint(name, pos, glow, size):
    ob = O[name]
    ob.location = pos
    camp = RIG.location
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = (camp - Vector(pos)).to_track_quat('Z', 'Y')
    ob.scale = (size, size, size)
    ob['glow'] = glow
    ob.color = (max(glow, 0.0) / 50.0, 0, 0, 1)
    ob.hide_render = glow <= 0.0
    ob.hide_viewport = glow <= 0.0


def enemy_scope_pos(ahead=0.0):
    """Front of the enemy's scope objective (RIFLE_E_SCOPE_LENS), optionally pushed `ahead` metres
    along the rifle toward Simo. The old ground-based guess sat inside his head."""
    re_ = O['RIFLE_E']
    fwd = re_.matrix_world.to_3x3() @ Vector((0.0, 1.0, 0.0))
    return O['RIFLE_E_SCOPE_LENS'].matrix_world.translation + fwd.normalized() * ahead


# ---------------- reset per frame ----------------
def reset():
    for n in ('GLINT_E', 'GLINT_S'):
        O[n]['glow'] = 0.0
        O[n].color = (0, 0, 0, 1)
        O[n].hide_render = True
    O['MUZZLE_FLASH'].hide_render = True
    O['FLASH_LIGHT'].data.energy = 0.0
    for i in range(6):
        ob = O['PLUME_%d' % i]
        setfx(ob, 0.0)
        ob.hide_render = True
    RIFLE_S.matrix_world = BASE_RS
    # breath blobs keep their last state between frames: a shot without breath() inherited a fog in front of the lens
    for ob in BREATH:
        setfx(ob, 0.0)
        ob.hide_render = True
        ob.hide_viewport = True
    for ob in [LUMP] + CRUMBS:
        ob.hide_render = True
        ob.location = (0, 0, -100)
    set_col(O['ICE_PATCH'], (0, 0, 0, 1))
    O['WATER'].hide_render = True
    set_col(O['SCOPE_FROST'], (0, 0, 0, 1))
    for n in ('GHOST_HOOD', 'ARROW_E', 'ARROW_DROP'):
        O[n].hide_render = True
    sun_day(layout.SUN_DIR)
    O['BULLET'].location = (0, 0, -100)
    O['BULLET_TIP'].hide_render = True
    for i in range(6):
        hg = O.get('H_CAL_HINGE_%d' % i)
        if hg:
            hg.rotation_euler = (0, 0, 0)
            hg.delta_location = (0, 0, 0)
            for ob in [O['H_CAL_P%d' % i]] + list(O['H_CAL_P%d' % i].children):
                ob.hide_render = False
    if O.get('CANTEEN'):
        # hiding the empty does not hide its mesh child: park it and hide the mesh as well
        O['CANTEEN'].matrix_world = Matrix.Translation((0, 0, -100))
        O['CANTEEN'].hide_render = True
        O['CANTEEN_MESH'].hide_render = True
    STATE.clear()
    STATE['mode'] = '3d'


# ================= SHOTS =================
FACE_DIR = Vector((-0.62, 1.0, 0.18)).normalized()


def face_target():
    el, er, mo = face_pts()
    return (el + er) / 2 * 0.5 + mo * 0.5, el


@shot(1, 37)
def s01(f):
    simo()
    jaw(0.0)
    frost(keys(f, [(1, 0.45), (13, 0.55), (21, 1.0)], ease=eout))
    tgt, el = face_target()
    d = keys(f, [(1, 0.98), (30, 0.80)], ease=lambda t: eout(t, 2.5))
    pos = tgt + FACE_DIR * d + shake(f, 15, 6, 0.0025)
    cam(pos, tgt, 85, fstop=2.4, focus=el)
    breath(f, [])        # f1 stays crisp: any residual wisp fogged the lens and hid the eye


@shot(37, 77)
def s02(f):
    simo()
    jaw(keys(f, [(38, 0.0), (44, 1.0), (60, 0.8), (72, 0.2)]))
    frost(1.0)
    tgt, el = face_target()
    breath(f, [(47, 1.25, [1, 2, 3, 4])])
    # cloud centre for framing
    cl = BREATH[2].location.copy() if BREATH[2].get('dens', 0) > 0 else tgt
    look = keys(f, [(37, 0.0), (66, 1.0)])
    # spherical crane: pull straight back, then rise over Simo to an over-the-shoulder view of the far trees
    t = keys(f, [(37, 0.0), (51, 0.05), (63, 0.40), (76, 1.0)], ease=ss)
    p_face = tgt + FACE_DIR * 0.80
    p_back = tgt + FACE_DIR * 1.9 + Vector((0, 0, 0.35))
    p_top = tgt + Vector((-0.9, -0.3, 1.5))
    p_sh = tgt + Vector((-0.12, -0.55, 0.22))       # tight behind his head: hood fills the lower frame
    pos = spline([p_face, p_back, p_top, p_sh], t)
    far = enemy_scope_pos()
    aim_cloud = tgt.lerp(cl, 0.45)              # between hood and cloud: he stays in frame as the cloud thins
    target = aim(pos, aim_cloud, far, ss(lin(f, 67, 76)))
    # the crane over his head lost him at f70-74: keep the hood within 13 deg of the centre
    hood = P.head(SIMO_RIG, 'head_07') + Vector((0, 0, 0.06))
    target = keep_in(pos, target, hood, 13.0)
    lens = keys(f, [(37, 85), (52, 40), (70, 35)])
    cam(pos, target, lens, fstop=4.0 if f < 62 else None, focus=cl)
    if 68 <= f <= 76:
        glint('GLINT_E', enemy_scope_pos(0.03), 14.0 * math.sin(math.pi * lin(f, 68, 75)), 1.4)


@shot(77, 105)
def s03(f):
    simo()
    jaw(0.2)
    breath(f, [(47, 1.25, [1, 2, 3, 4])])          # same exhale as S02: continuous
    E = layout.ENEMY.copy()
    E.z = layout.ground_z(E.x, E.y)
    tgt, el = face_target()
    start = tgt + Vector((-0.12, -0.55, 0.22))      # = S02 end (p_sh)
    land = E + Vector((-0.15, 0.85, 0.70))          # above/behind his right shoulder (he faces -Y)
    side = E + Vector((-1.4, -1.6, 0.9))            # front-right of him, outside his rifle line
    # 1) the dash: one smootherstep over 10 f along the sight line, arched 2.2 m over the snow
    u = sm(lin(f, 77, 87))
    p1 = start.lerp(side, u) + Vector((0, 0, 2.2 * math.sin(math.pi * u)))
    # 2) the swing round his right side to behind him, braking with a 3 f overshoot
    w = back_out(lin(f, 86, 94), 1.6)
    ra, rb = side - E, land - E
    a0 = math.atan2(ra.y, ra.x)
    a1 = math.atan2(rb.y, rb.x)
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    if a0 - a1 > math.pi:
        a1 += 2 * math.pi
    ang = a0 + (a1 - a0) * w
    rad = mix(ra.xy.length, rb.xy.length, w)
    p2 = E + Vector((math.cos(ang) * rad, math.sin(ang) * rad, mix(ra.z, rb.z, w)))
    pos = p1.lerp(p2, ss(lin(f, 84.5, 87)))
    pos = pos + Vector((0.02, -0.12, -0.04)) * ss(lin(f, 95, 104))   # creep in over his shoulder
    look_field = Vector((0.0, 0.0, 0.3))
    hood = P.head(SIMO_RIG, 'head_07') + Vector((0, 0, 0.06))
    t0 = keep_in(pos, E + Vector((0, 0, 0.5)), hood, 13.0)       # = S02's last framing, released over the dash
    t0 = aim(pos, t0, E + Vector((0, 0, 0.5)), sm(lin(f, 77, 83)))
    target = aim(pos, t0, look_field, ss(lin(f, 87, 96)))
    lens = keys(f, [(77, 35), (84, 28), (92, 32), (104, 36)])
    cam(pos, target, lens)
    STATE['whoosh'] = (77, 95)


@shot(105, 137)
def s04(f):
    simo()
    jaw(keys(f, [(104, 0.2), (108, 0.9), (124, 0.5)]))
    frost(1.0)
    tgt, el = face_target()
    breath(f, [(47, 1.25, [1, 2]), (106, 1.8, [3, 4, 0], 1.7, 70.0)])
    sp = enemy_scope_pos(0.06)          # just in front of his objective: the view down his scope
    cl = BREATH[4].location.copy() if BREATH[4].get('dens', 0) > 0 else tgt + BR_DIR * 0.3
    # scope view: very long lens from the enemy's scope; reticle lock = view centring on the cloud
    off = Vector((0.45, 0, 0.18)) * (1 - back_out(lin(f, 105, 118), 1.2))
    cam(sp, cl + off, 2400, fstop=None)   # 3.7 m tall frame at 246 m: the cloud reads
    STATE['mode'] = 'scope'
    STATE['reticle_lock'] = lin(f, 105, 118)
    STATE['outline'] = ('cloud', cl, lin(f, 121, 128))



# ---------------- rifle fire ----------------
def muzzle():
    m = RIFLE_S.matrix_world
    return m.translation.copy(), (m.to_3x3() @ Vector((0, 1, 0))).normalized()


def recoil(f, f0):
    """Kick back 3.5 cm + 2.5 deg muzzle rise over 2 f, settle by f0 + 7 (with a small overshoot)."""
    if f < f0:
        return
    t = f - f0
    k = eout(clamp(t / 2.0), 2) if t < 2 else 1.0 - back_out(clamp((t - 2) / 5.0), 1.2)
    k = max(-0.15, k)
    M = BASE_RS
    back = (M.to_3x3() @ Vector((0, -1, 0))) * 0.035 * k
    pivot = M @ Vector((0, -1.10, 0))                  # rotate about the shoulder pocket
    R = Matrix.Rotation(math.radians(2.5) * k, 4, M.to_3x3() @ Vector((1, 0, 0)))
    RIFLE_S.matrix_world = Matrix.Translation(back) @ Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot) @ M


def flash(f, f0):
    fl = O['MUZZLE_FLASH']
    lt = O['FLASH_LIGHT']
    if f0 <= f < f0 + 2.5:
        p, d = muzzle()
        k = 1.0 if f < f0 + 1 else 0.45
        fl.hide_render = False
        fl.matrix_world = Matrix.Translation(p) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ \
            Matrix.Diagonal((k, 0.8 + 0.6 * k, k, 1.0))
        lt.data.energy = 900.0 * k
    STATE.setdefault('fire', f0)


PLUME = [O['PLUME_%d' % i] for i in range(6)]


def plume(f, f0, scale=1.0):
    """The snow kicked up by the muzzle blast: one tall stretched column that hangs in the low sun, a wide
    burst at its foot, a cap on top and two drifting wisps. Volume noise lives in object space, so the
    stretched column gets vertical streaks."""
    p, d = muzzle()
    flat = Vector((d.x, d.y, 0)).normalized()
    side = flat.cross(Vector((0, 0, 1)))
    base = p + flat * 0.25
    base.z = layout.ground_z(base.x, base.y) + 0.03
    age = (f - f0) / 30.0
    if f < f0:
        for ob in PLUME:
            setfx(ob, 0.0); ob.hide_render = True
        return
    H = scale * (2.4 * (1 - math.exp(-7.0 * age)) + 0.25 * age)          # column height
    W = scale * (0.10 + 0.42 * (1 - math.exp(-3.0 * age)) + 0.05 * age)  # column half-width
    fade = 1.0 - ss((f - f0 - 55) / 80.0)
    wind = side * (0.10 * age * age)
    col = PLUME[0]
    col.hide_render = False
    col.location = base + Vector((0, 0, H * 0.5)) + flat * (0.15 * H) + wind
    col.rotation_mode = 'QUATERNION'
    col.rotation_quaternion = Quaternion((0, 0, 1), 0.3) @ Vector((flat.x * 0.15, flat.y * 0.15, 1)).normalized().to_track_quat('Z', 'Y')
    col.scale = (W, W * 0.85, max(H * 0.55, 0.05))
    setfx(col, 3.2 * (0.55 / max(W, 0.05)) * eout(clamp(age / 0.05), 2) * fade, Vector((0.3, 1.1 + age * 0.2, 0.5 - age * 0.35)))
    # foot burst, cap, wisps (normal puffs)
    # foot burst: two low, wide sheets that hug the snow and merge into the column foot (they read as balls when
    # they flew out round and separate)
    puff(PLUME[1], f, f0, base, (flat * 0.9 + side * 0.35 + Vector((0, 0, 0.15))).normalized(), v0=2.0 * scale, r0=0.05,
         r1=0.75 * scale, life=140.0, dmax=1.8, rise=0.10, seed=1.7)
    puff(PLUME[2], f, f0 + 0.5, base, (flat * 0.9 - side * 0.35 + Vector((0, 0, 0.15))).normalized(), v0=1.9 * scale, r0=0.05,
         r1=0.70 * scale, life=140.0, dmax=1.8, rise=0.10, seed=2.9)
    for ob in PLUME[1:3]:
        if ob.scale[0] > 0:
            ob.scale = (ob.scale[0] * 1.25, ob.scale[1] * 1.1, ob.scale[2] * 0.55)
    puff(PLUME[3], f, f0 + 1.0, base, (flat * 0.25 + Vector((0, 0, 1))).normalized(), v0=6.0 * scale, r0=0.05,
         r1=0.62 * scale, life=140.0, dmax=2.2, rise=0.08, seed=4.1)
    puff(PLUME[4], f, f0 + 3.0, base + Vector((0, 0, 1.0)), (side + Vector((0, 0, 0.6))).normalized(), v0=1.2 * scale,
         r0=0.10, r1=0.55 * scale, life=140.0, dmax=1.6, rise=0.05, seed=5.3)
    puff(PLUME[5], f, f0 + 2.0, base, (flat + Vector((0, 0, 0.12))).normalized(), v0=3.8 * scale, r0=0.05,
         r1=0.45 * scale, life=140.0, dmax=2.2, rise=0.02, seed=6.6)


def plume_centre():
    pts = [ob.location for ob in PLUME[:4] if ob.get('dens', 0) > 0.05]
    return sum(pts, Vector()) / len(pts) if pts else muzzle()[0]


# ================= S05-S08 =================
SCOOP = Vector((-0.24, 0.78, 0.0))
SCOOP.z = layout.ground_z(SCOOP.x, SCOOP.y) + 0.015


def lhand_path(f):
    """S05: left mitten leaves the fore-end, scoops snow off the mound, presses it to the mouth, returns."""
    lh = O['RIFLE_S_L_HAND'].matrix_world.translation + Vector((0, 0, -0.05))
    el, er, mo = face_pts()
    mouth = mo + Vector((-0.02, 0.06, -0.035))
    s_in = SCOOP + Vector((0.03, 0.08, 0.045))
    s_out = SCOOP + Vector((0.0, -0.05, 0.02))
    lift = mo.lerp(SCOOP, 0.45) + Vector((-0.06, 0.0, 0.10))
    ks = [(139, lh), (146, s_in), (150, s_out), (156, lift), (163, mouth), (172, mouth + Vector((0, 0.01, 0.0))),
          (184, lift + Vector((0.04, 0.12, -0.02))), (193, lh)]
    return keys(f, ks, ease=sm)


def lhand_dir(f):
    return keys(f, [(139, Vector((0.25, 0.85, -0.1))), (145, Vector((0.05, 0.75, -0.65))),
                    (151, Vector((0.10, 0.55, -0.25))), (158, Vector((0.35, -0.55, 0.25))),
                    (176, Vector((0.35, -0.55, 0.25))), (190, Vector((0.25, 0.85, -0.1)))], ease=sm)


@shot(137, 197)
def s05(f):
    frost(1.0)
    hp = lhand_path(f)
    simo(l_hand=hp, l_dir=lhand_dir(f), l_curl=keys(f, [(139, 0.7), (146, 0.35), (151, 0.85), (186, 0.85), (193, 0.7)]))
    jaw(keys(f, [(137, 0.1), (157, 0.15), (161, 0.85), (166, 0.6), (172, 0.15), (180, 0.1)]))
    el, er, mo = face_pts()
    hand = P.head(SIMO_RIG, 'hand_l_026')
    # snow lump: appears in the scoop, rides the palm, squashes into the mouth
    if 148 <= f < 170:
        LUMP.hide_render = False
        # Eric's bone axes don't follow the chain: place by the commanded hand direction instead
        LUMP.location = hand + lhand_dir(f).normalized() * 0.06 + Vector((0, 0, 0.03))
        g = ss(lin(f, 148, 151)) * (1.0 - 0.75 * ss(lin(f, 162, 169)))
        LUMP.scale = (g * 1.1, g, g * (0.8 + 0.2 * (1 - ss(lin(f, 162, 169)))))
        LUMP.rotation_euler = (0.3, 0.2 + f * 0.01, 0.5)
    # crumbs fall off the lips on "snow" (f176)
    for i, c in enumerate(CRUMBS):
        t0 = 171 + i * 0.9
        if t0 <= f < t0 + 22:
            a = (f - t0) / 30.0
            c.hide_render = False
            sd = Vector(((i % 3 - 1) * 0.12, 0.10 + 0.03 * (i % 4), 0.05))
            c.location = mo + Vector((0.0, 0.03, -0.02)) + sd * a - Vector((0, 0, 4.9 * a * a))
            c.location.z = max(c.location.z, layout.ground_z(c.location.x, c.location.y) + 0.004)
    # camera: reverse dash down the sight-line from his scope to a macro of the mitten and mouth
    sp = enemy_scope_pos(0.06)
    focus = hand.lerp(mo, ss(lin(f, 150, 163)))
    m_pos = mo + Vector((-0.58, 0.42, 0.16))
    u = sm(lin(f, 137, 146))
    dash = sp.lerp(m_pos, u) + Vector((0, 0, 1.6 * math.sin(math.pi * u)))
    push = m_pos + (focus - m_pos) * 0.18 * ss(lin(f, 150, 196))
    pos = dash if f < 146 else push
    tgt_ = aim(pos, Vector((0.0, 0.1, 0.15)), focus, ss(lin(f, 141, 147)))
    lens = math.exp(mix(math.log(2400), math.log(50), eout(lin(f, 137, 142), 2)))
    cam(pos, tgt_, lens, fstop=2.8 if f >= 147 else None, focus=focus)
    STATE['whoosh'] = (137, 146)
    if f < 140:
        STATE['mode'] = 'scope'


@shot(197, 215)
def s06(f):
    simo()
    jaw(0.05)
    frost(1.0)
    sp = enemy_scope_pos(0.06)
    face = Vector((0.0, 0.1, 0.15))
    # searching: the crosshair sweeps left, right, left; nothing there
    t = lin(f, 197, 215)
    sweep = Vector((0.9 * math.sin(t * math.pi * 2.0) * (0.6 + 0.4 * t), 0.0, 0.10 * math.sin(t * math.pi * 3.0)))
    cam(sp, face + sweep, 2400)
    STATE['mode'] = 'scope'
    STATE['search'] = t


def side_cam(f, crane=0.0, pull=0.0):
    """S07/S10 framing: low side profile of the rifle on the mound, muzzle frame right (camera on his
    right, backlit by the low sun so the plume glows)."""
    p, d = BASE_RS.translation.copy(), (BASE_RS.to_3x3() @ Vector((0, 1, 0))).normalized()
    look = p + d * -0.62 + Vector((0, 0, 0.03))
    off = Vector((2.15, -0.45, 0.14))
    # crane: rotate the offset up about the look point
    ax = off.cross(Vector((0, 0, 1))).normalized()
    off = Matrix.Rotation(math.radians(crane), 3, ax) @ off
    off = off * (1.0 + pull)
    return look + off, look


@shot(215, 292)
def s07(f):
    recoil(f, 233)
    simo()
    jaw(0.05)
    frost(1.0)
    flash(f, 233)
    plume(f, 233.5)
    crane = 20.0 * ss(lin(f, 246, 291))
    pos, look = side_cam(f, crane=crane, pull=0.35 * ss(lin(f, 244, 291)))
    # whip-pan in from S06: the first 5 f arrive with a yaw swing
    swing = (1.0 - eout(lin(f, 215, 221), 3)) * 0.9
    tgt_ = look + Vector((0, 0, 0.45 * ss(lin(f, 244, 291)))) + Vector((0, 1, 0)) * 0.6 * ss(lin(f, 240, 285))
    tgt_ = tgt_ + Vector((0, -swing * 2.0, 0))
    pos = pos + shake(f, 233, 5, 0.004) + shake(f, 246, 4, 0.002)
    cam(pos, tgt_, 35)
    STATE['whoosh'] = (215, 221)


@shot(292, 317)
def s08(f):
    simo()
    jaw(0.05)
    frost(1.0)
    plume(f, 233.5)
    sp = enemy_scope_pos(0.06)
    pc = plume_centre()
    face = Vector((0.0, 0.1, 0.15))
    w = back_out(lin(f, 292, 296), 1.8)
    t = face.lerp(pc, clamp(w, 0.0, 1.2))
    cam(sp, t, 1500)
    STATE['mode'] = 'scope'
    STATE['outline'] = ('puff', pc, lin(f, 297, 304))


# ================= S09-S12 =================
PATCH = O['ICE_PATCH']


def ice_state(f):
    """wet radius, freeze radius (m) and sparkle as functions of the frame; persists after S09."""
    wet = 0.24 * eout(lin(f, 327, 348), 2)
    frz = 0.27 * ss(lin(f, 356, 366))
    spk = ss(lin(f, 359, 368))
    return wet, frz, spk


def set_ice(f):
    wet, frz, spk = ice_state(f)
    set_col(PATCH, (wet / 0.5, frz / 0.5, spk, 1))


@shot(317, 372)
def s09(f):
    set_ice(f)
    c = PATCH.location.copy()
    # his arm cannot reach past the muzzle lying prone: the canteen tips in from the top of the frame (held off
    # frame), pours onto the snow in front of the muzzle and lifts out again; his hands stay on the rifle
    simo()
    jaw(0.05)
    frost(1.0)
    tilt = keys(f, [(317, 0.3), (322, 0.6), (327, 1.9), (344, 2.05), (350, 0.9), (360, 0.4)], ease=sm)
    pour = c + Vector((-0.07, 0.04, 0.24))          # far side of the patch from the camera
    away = keys(f, [(317, Vector((-0.14, 0.02, 0.30))), (324, Vector((0, 0, 0))), (349, Vector((0, 0, 0))),
                    (362, Vector((-0.12, 0.04, 0.32)))], ease=sm)
    can = O.get('CANTEEN')
    spout = pour
    if can is not None and f < 364:
        can.hide_render = False
        O['CANTEEN_MESH'].hide_render = False
        R = Matrix.Rotation(tilt, 3, Vector((1, -0.6, 0)).normalized()) @ Matrix.Rotation(math.radians(30), 3, 'Z')
        sl = O['CANTEEN_SPOUT'].location.copy()
        loc = pour + away - R @ sl
        can.matrix_world = Matrix.Translation(loc) @ R.to_4x4()
        spout = loc + R @ sl
    # water stream f326-346, thinning at the end
    if 326 <= f < 347:
        w = O['WATER']
        w.hide_render = False
        land = c + Vector((0.0, 0.02, 0.0))
        mid = spout.lerp(land, 0.5) + Vector((0.01, 0.01, 0.0))
        pts = w.data.splines[0].bezier_points
        for bp, q in zip(pts, (spout, mid, land)):
            bp.co = q
        w.data.bevel_depth = 0.0055 * (1 - ss(lin(f, 340, 347))) + 0.0005
    # camera: top three-quarter macro from his right, arcing ~60 deg round the patch to a low view from in
    # front of the muzzle (the glazed patch, the barrel and the mound behind it); never below the snow
    a = keys(f, [(317, 0.0), (330, 0.1), (364, 1.0)], ease=sm)
    ang = mix(math.radians(-14.0), math.radians(40.0), a)
    rad = mix(0.52, 0.62, a)
    hgt = mix(0.50, 0.30, a)                         # the glaze only reads from above: no grazing view
    pos = c + Vector((math.cos(ang) * rad, math.sin(ang) * rad, hgt))
    pos.z = max(pos.z, layout.ground_z(pos.x, pos.y) + 0.09)
    look = c + Vector((0, 0.0, mix(-0.01, 0.04, a)))
    cam(pos, look, 50, fstop=4.0, focus=c)
    STATE['whoosh'] = None


@shot(372, 395)
def s10(f):
    set_ice(f)
    recoil(f, 376)
    simo()
    jaw(0.05)
    frost(1.0)
    flash(f, 376)
    # a few ice crystals ticked off the glaze, nothing else
    p, d = muzzle()
    base = PATCH.location
    for i, cr in enumerate(CRUMBS[:6]):
        t0 = 376.5 + i * 0.4
        if t0 <= f < t0 + 14:
            a = (f - t0) / 30.0
            cr.hide_render = False
            v = Vector(((i % 3 - 1) * 0.5, 0.6 + 0.1 * i, 1.4 + 0.2 * (i % 2)))
            cr.location = base + Vector(((i - 2.5) * 0.03, 0.05, 0.01)) + v * a - Vector((0, 0, 4.9 * a * a))
            cr.scale = (0.6, 0.6, 0.6)
    pos, look = side_cam(f)
    swing = (1.0 - eout(lin(f, 372, 377), 3)) * 0.5
    tgt_ = look + Vector((0, -swing * 2.0, 0))
    pos = pos + shake(f, 376, 5, 0.004)
    cam(pos, tgt_, 35)
    STATE['ghost_plume'] = lin(f, 380, 386) * (1 - lin(f, 390, 394))


def scope_pts():
    e = O['RIFLE_SCOPE_SCOPE_EYEPIECE'].matrix_world.translation.copy()
    l_ = O['RIFLE_SCOPE_SCOPE_LENS'].matrix_world.translation.copy()
    M = O['RIFLE_SCOPE'].matrix_world.to_3x3()
    return e, l_, (M @ Vector((0, 1, 0))).normalized(), (M @ Vector((0, 0, 1))).normalized()


@shot(395, 448)
def s11(f):
    set_ice(f)
    simo()
    jaw(0.05)
    frost(1.0)
    e, l_, fw, up = scope_pts()
    set_col(O['SCOPE_FROST'], (ss(lin(f, 399, 412)), 0, 0, 1))
    ctr = e.lerp(l_, 0.5)
    phi = math.radians(keys(f, [(395, 160.0), (402, 150.0), (436, 35.0), (447, 28.0)], ease=sm))
    rad = keys(f, [(395, 0.17), (412, 0.22), (430, 0.30), (447, 0.30)])
    off = (fw * math.cos(phi) + up * math.sin(phi)) * rad + Vector((0, 0, 0.06))
    look = e.lerp(l_, keys(f, [(395, 0.0), (412, 0.1), (436, 1.0)], ease=sm))
    cam(ctr + off, look, 85, fstop=3.2, focus=look)
    g = 0.0
    if 428 <= f <= 447:
        g = 26.0 * (ss(lin(f, 428, 433)) * (1 - 0.65 * ss(lin(f, 436, 447))))
    if g > 0:
        glint('GLINT_S', l_ + fw * 0.012, g, 0.07)          # a star on the glass, not a white-out


@shot(448, 471)
def s12(f):
    set_ice(f)
    simo()
    jaw(0.05)
    frost(1.0)
    e, l_, fw, up = scope_pts()
    sp = enemy_scope_pos(0.06)
    face = Vector((0.0, 0.1, 0.15))
    w = back_out(lin(f, 448, 451), 1.8)
    t = face.lerp(l_, clamp(w, 0.0, 1.2))
    cam(sp, t, 1500)
    glint('GLINT_S', l_ + fw * 0.012, 9.0 * (0.85 + 0.15 * math.sin(f * 1.7)), 1.1)
    STATE['mode'] = 'scope'
    STATE['outline'] = ('flash', l_, lin(f, 452, 458))


# ================= S13-S17 =================
def eye_view(lead=0.0):
    """Sight-picture camera, from the measured rifle mesh (rifle-local, muzzle at y 0): front post tip
    (0, -0.025, 0.0252), rear notch (0, -0.69, 0.0157) between ears up to 0.025 at y -0.72. The old anchors put
    the line through the rear sight block, which filled the frame as a blur. The camera sits 11 cm behind the
    notch, 3 mm above the post tip, looking parallel to the bore: blurred rear sight band low in frame, the
    post tip just under the centre, the target on top of it."""
    M = RIFLE_S.matrix_world
    R3 = M.to_3x3()
    pos = M @ Vector((0.0, -0.80 + lead, 0.0285))
    rn = M @ Vector((0.0, -0.69, 0.0157))
    fp = M @ Vector((0.0, -0.025, 0.0252))
    d = (R3 @ Vector((0, 1, 0))).normalized()
    STATE['notch'] = rn
    STATE['post'] = fp
    return pos, rn, fp, d


@shot(471, 535)
def s13(f):
    set_ice(f)
    # shouldering: the rifle comes up from slightly low and back into the aiming pose on f484
    k = sm(lin(f, 471, 476)) * (1.0 - sm(lin(f, 478, 486)))      # dips off the shoulder, then shoulders on f484
    M = BASE_RS
    RIFLE_S.matrix_world = Matrix.Translation((M.to_3x3() @ Vector((0, -1, 0))) * 0.05 * k + Vector((0, 0, -0.03 * k))) @ M
    simo(head_pitch=0.10 * k)
    jaw(0.05)
    frost(1.0)
    e, l_, fw, up = scope_pts()
    pos_eye, rn, fp, d = eye_view()
    # 1) lateral slide off the scoped rifle (S11 ended in front of its objective)
    side0 = l_ + fw * 0.30 + up * 0.10 + Vector((0, 0, 0.06))
    side1 = rn + Vector((-0.42, -0.22, 0.13))      # wide enough to read the whole iron-sight rifle
    u = sm(lin(f, 471, 484))
    p1 = side0.lerp(side1, u)
    t1 = l_.lerp(rn, ss(lin(f, 471, 482)))
    # 2) settle behind the eye; the notch/post alignment closes on "iron sights" (f506-514)
    v = sm(lin(f, 484, 500))
    mis = Vector((0.006, 0.0, 0.010)) * (1.0 - ss(lin(f, 504, 514)))
    pos = p1.lerp(pos_eye + mis, v)
    tgt_ = aim(pos, t1, fp + d * 30.0, v)
    foc = rn.lerp(fp, ss(lin(f, 500, 512)))
    cam(pos, tgt_, keys(f, [(471, 70), (480, 45), (486, 45), (510, 55)]), fstop=5.6 if f >= 490 else 4.0, focus=foc)
    STATE['sight_click'] = 514
    STATE['arrow_eye_post'] = lin(f, 514, 526)


@shot(535, 565)
def s14(f):
    set_ice(f)
    # head drops from scope height to the iron-sight line on "lower" (f544): 3 f anticipation, overshoot
    hl = -0.06 + 0.06 * back_out(lin(f, 541, 549), 1.6) - 0.008 * math.sin(math.pi * lin(f, 538, 541))
    simo(head_low=hl)
    jaw(0.05)
    frost(1.0)
    el, er, mo = face_pts()
    head = P.head(SIMO_RIG, 'head_07')
    # ghost of the old head at scope height
    g = O['GHOST_HOOD']
    g.hide_render = f < 540
    # delta_location lives in the hood's basis space: undo parent world + parent inverse to lift it in world Z
    gw = (g.parent.matrix_world.to_3x3() @ g.matrix_parent_inverse.to_3x3()).inverted() if g.parent else Matrix.Identity(3)
    GL = 0.11                                   # ghost lift: the 6 cm drop exaggerated so it reads on a phone
    g.delta_location = gw @ Vector((0, 0, GL * (0.06 + hl) / 0.06)) if f >= 540 else Vector((0, 0, 0))
    # enemy's sight line passes just over the lowered head
    sp = enemy_scope_pos()
    old_eye = er + Vector((0, 0, GL * (0.06 + hl) / 0.06))
    ae = O['ARROW_E']
    if f >= 547:
        tgt_line = old_eye + Vector((0, 0, 0.012))
        d = (tgt_line - sp).normalized()
        st = tgt_line - d * 2.6
        ae.hide_render = False
        L = 2.6 * ss(lin(f, 547, 556)) + 0.35
        ae.matrix_world = Matrix.Translation(st) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((1, L, 1, 1))
    ad = O['ARROW_DROP']
    if f >= 544:
        ad.hide_render = False
        top = old_eye + Vector((-0.06, 0, 0.0))
        dn = Vector((0, 0, -1))
        L = max(0.02, GL * (0.06 + hl) / 0.06 - 0.025) * ss(lin(f, 544, 551)) + 0.001
        ad.matrix_world = Matrix.Translation(top) @ dn.to_track_quat('Y', 'X').to_matrix().to_4x4() @ Matrix.Diagonal((1, L, 1, 1))
    look = head + Vector((0.0, 0.14, 0.05))
    pos = look + Vector((-1.75, -0.05, 0.10)) + Vector((0.15, 0, 0)) * ss(lin(f, 535, 564))
    cam(pos, look, 50, fstop=5.6, focus=head)
    STATE['dash_drop'] = lin(f, 544, 551)


@shot(565, 601)
def s15(f):
    set_ice(f)
    simo()
    jaw(0.05)
    frost(1.0)
    tgt, el = face_target()
    sp = enemy_scope_pos()
    start = tgt + Vector((-0.12, -0.55, 0.22))
    end = tgt.lerp(sp, 0.42) + Vector((0, 0, 1.2))
    u = sm(lin(f, 565, 592))
    pos = start.lerp(end, u) + Vector((0, 0, 0.6 * math.sin(math.pi * u)))
    pos = pos + Vector((0, 1.0, 0)) * ss(lin(f, 592, 600))
    lens = keys(f, [(565, 35), (592, 85), (600, 90)])
    cam(pos, sp + Vector((0, 0, 0.2)), lens)
    g = 0.0
    if 570 <= f <= 600:
        g = 16.0 * ss(lin(f, 571, 574)) * (1 - 0.5 * ss(lin(f, 578, 600)))
    glint('GLINT_E', enemy_scope_pos(0.03), g, 1.6)
    STATE['whoosh'] = (565, 592)
    STATE['outline'] = ('glint', enemy_scope_pos(), lin(f, 587, 596))


@shot(601, 653)
def s16(f):
    set_ice(f)
    simo()
    jaw(0.05)
    frost(1.0)
    E = layout.ENEMY.copy()
    E.z = layout.ground_z(E.x, E.y)
    tgt, el = face_target()
    sp = enemy_scope_pos()
    lensp = O['LENS_E'].matrix_world.translation.copy()
    fwE = (O['RIFLE_E'].matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    s15_end = tgt.lerp(sp, 0.42) + Vector((0, 0, 1.2)) + Vector((0, 1.0, 0))
    behind = E + Vector((0.55, 1.25, 0.75))
    front = lensp + fwE * 0.85 + Vector((0.55, 0, 0.18))
    near = lensp + fwE * 0.09 + Vector((0.0, 0, 0.004))
    # dash into the trees (6 f), swing round him from behind to a three-quarter front, push into his objective
    u = sm(lin(f, 601, 607))
    p1 = s15_end.lerp(behind, u) + Vector((0, 0, 1.0 * math.sin(math.pi * u)))
    w = sm(lin(f, 607, 622))
    ra, rb = behind - E, front - E
    a0 = math.atan2(ra.y, ra.x)
    a1 = math.atan2(rb.y, rb.x)
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    if a0 - a1 > math.pi:
        a1 += 2 * math.pi
    ang = a0 + (a1 - a0) * w
    # arched and widened mid-swing: the straight orbit ran through his arm at f615
    rad = mix(ra.xy.length, rb.xy.length, w) + 0.65 * math.sin(math.pi * w)
    p2 = E + Vector((math.cos(ang) * rad, math.sin(ang) * rad, mix(ra.z, rb.z, w) + 0.55 * math.sin(math.pi * w)))
    v = sm(lin(f, 622, 642))
    p3 = front.lerp(near, v)
    pos = p1 if f < 607 else (p2 if f < 622 else p3)
    target = aim(pos, E + Vector((0, 0, 0.45)), lensp, ss(lin(f, 612, 624)))
    lens = keys(f, [(601, 50), (622, 60), (642, 100)])
    cam(pos, target, lens, fstop=4.0 if f >= 622 else None, focus=lensp)
    STATE['whoosh'] = (601, 607)
    STATE['outline'] = ('lens', lensp, lin(f, 628, 636))


@shot(653, 691)
def s17(f):
    set_ice(f)
    recoil(f, 670)
    simo()
    jaw(0.05)
    frost(1.0)
    flash(f, 670)
    pos_eye, rn, fp, d = eye_view()
    sp = enemy_scope_pos(0.03)
    # S16 ended inside his objective: a reverse whip down the line to your eye (4 f), then the post lands on him
    lensp = O['LENS_E'].matrix_world.translation.copy()
    fwE = (O['RIFLE_E'].matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    start = lensp + fwE * 0.09
    u = sm(lin(f, 653, 657))
    pos = start.lerp(pos_eye, u) + Vector((0, 0, 1.2 * math.sin(math.pi * u)))
    # the post drifts onto the glint and settles 2 f before the shot
    drift = Vector((0.0, 0.0, 0.006)) * (1 - back_out(lin(f, 657, 668), 1.3)) + Vector((0.004, 0, 0)) * math.sin(lin(f, 657, 668) * math.pi)
    # sight picture: camera on the line from his glint through the post tip (3 mm over it), 0.775 m behind it
    ln_ = (sp - fp).normalized()
    pos_sp = fp - ln_ * 0.775 + Vector((0, 0, 0.003)) + drift
    pos = start.lerp(pos_sp, u) + Vector((0, 0, 1.2 * math.sin(math.pi * u)))
    tgt_ = aim(pos, sp, sp + drift * 40.0, ss(lin(f, 653, 659)))
    cam(pos, tgt_, keys(f, [(653, 100), (658, 60)]), fstop=5.6, focus=fp)          # the eye focuses on the post; the glint blooms
    g = 10.0 if f < 679 else 0.0
    glint('GLINT_E', sp, g * (0.9 + 0.1 * math.sin(f * 2.1)), 1.8)
    STATE['music_cut'] = 670 + 12
    STATE['whoosh'] = (653, 657)


# ================= sky / time-lapse =================
POLE = Vector((0.0, math.cos(math.radians(61)), math.sin(math.radians(61))))   # north = +Y, Kollaa ~61 N


def sun_day(dirv, night=0.0):
    """Point the sun along dirv (toward the sun), fade energy below the horizon, darken the sky at night."""
    dirv = Vector(dirv).normalized()
    SUN.rotation_mode = 'QUATERNION'
    SUN.rotation_quaternion = (-dirv).to_track_quat('-Z', 'Y')
    el = math.asin(max(-1.0, min(1.0, dirv.z)))
    SUN.data.energy = DAY['e'] * ss((el + 0.02) / 0.14)
    try:
        SUN.data.temperature = 3000 + 2400 * ss((el - 0.15) / 0.5)
    except Exception:
        pass
    if 'SUNDOT' in WORLD:
        WORLD['SUNDOT'].inputs[1].default_value = dirv
    if 'NIGHTMIX' in WORLD:
        WORLD['NIGHTMIX'].inputs['Factor'].default_value = night
    if 'Background' in WORLD:
        WORLD['Background'].inputs['Strength'].default_value = DAY['bg'] * (1.0 - 0.85 * night)


def timelapse(t, cycles=2.0):
    """t 0..1: the sun turns `cycles` days about the polar axis, ending where it began."""
    th = 2 * math.pi * cycles * t
    d = Matrix.Rotation(th, 3, POLE) @ layout.SUN_DIR.normalized()
    el = math.asin(max(-1.0, min(1.0, d.z)))
    night = 1.0 - ss((el + 0.10) / 0.16)
    sun_day(d, night)


# ================= S18, S21, S22 =================
def logdist(d0, d1, u):
    return math.exp(mix(math.log(d0), math.log(d1), u))


@shot(691, 793)
def s18(f):
    set_ice(f)
    simo()
    jaw(0.05)
    frost(1.0)
    tgt, el = face_target()
    u = sm(lin(f, 693, 782))
    # the frame centre leaves Simo in proportion to the (log-growing) distance, so he stays in frame while close
    dist = logdist(0.7, 560.0, u)
    ctr = tgt.lerp(Vector((0.0, 80.0, 0.0)), (dist - 0.7) / (560.0 - 0.7))
    dirv = Vector((-0.30, -0.85, 0.42)).normalized().slerp(Vector((-0.22, -0.62, 0.75)).normalized(), u)
    pos = ctr + dirv * dist
    pe, rn, fp, d = eye_view()
    sp = enemy_scope_pos(0.03)
    pe = fp - (sp - fp).normalized() * 0.775 + Vector((0, 0, 0.003))       # = S17's last camera
    pos = pe.lerp(pos, sm(lin(f, 691, 699)))
    tgt_ = aim(pos, sp, ctr, sm(lin(f, 691, 700)))
    cam(pos, tgt_, keys(f, [(691, 60), (705, 35), (782, 24)]))
    timelapse(lin(f, 702, 780), cycles=2.0)
    STATE['stat_100'] = lin(f, 706, 712)
    STATE['counter_500'] = (lin(f, 739, 763), lin(f, 763, 768))
    STATE['label_kollaa'] = lin(f, 760, 770)


@shot(928, 990)
def s21(f):
    simo()
    jaw(0.05)
    frost(0.30)
    set_ice(f)
    tgt, el = face_target()
    hi = tgt + Vector((-7.0, -12.0, 9.0))
    lo = tgt + Vector((-1.7, -2.4, 0.95))
    u = sm(lin(f, 928, 950))
    pos = hi.lerp(lo, u) + Vector((0.05, 0.04, -0.02)) * ss(lin(f, 950, 989))
    cam(pos, tgt + Vector((0.0, 0.45, -0.05)), 35)
    STATE['name_card'] = lin(f, 952, 962)
    STATE['whiteflash'] = 1.0 - lin(f, 928, 932)


@shot(990, 1054)
def s22(f):
    simo()
    jaw(0.0)
    tgt, el = face_target()
    frost(keys(f, [(990, 0.30), (1053, 0.45)], ease=ss))
    lo = Vector((-1.7, -2.4, 0.95)) + Vector((0.05, 0.04, -0.02))
    d0 = lo.length
    d1 = 0.98                                   # = S01 frame 1
    u = sm(lin(f, 990, 1053))
    # spherical push: straight in first, then orbit round to the three-quarter front
    w = ss(lin(f, 1005, 1053))
    dirv = lo.normalized().slerp(FACE_DIR, w)
    pos = tgt + dirv * logdist(d0, d1, u)
    lens = math.exp(mix(math.log(35.0), math.log(85.0), u))
    cam(pos, tgt + Vector((0.0, 0.45, -0.05)) * (1 - w), lens, fstop=2.4 if f > 1035 else None, focus=el)
    if f >= 1053:
        cam(tgt + FACE_DIR * 0.98, tgt, 85, fstop=2.4, focus=el)      # loop lock: exactly the f1 camera
    STATE['stat_deadliest'] = lin(f, 993, 1000)


# ================= S19-S20 =================
def impact_point():
    tgt, el = face_target()
    p = tgt + Vector((0.20, 0.42, 0.0))
    p.z = layout.ground_z(p.x, p.y) + 0.02
    return p


@shot(793, 862)
def s19(f):
    simo(head_low=0.0)
    jaw(0.05)
    frost(1.0)
    set_ice(f)
    tgt, el = face_target()
    head = P.head(SIMO_RIG, 'head_07')
    ip = impact_point()
    sp = enemy_scope_pos()
    d = (ip - sp).normalized()
    # framing: side-on to the bullet's path, from his right and a little behind: the hood, not the face
    # hood frame left, impact point frame right, the bullet crossing in from the right
    mid = (head + ip) * 0.5
    side_pos = mid + Vector((1.0, -0.22, 0.14)).normalized() * 1.65
    side_look = mid + Vector((0.0, 0.0, 0.02))
    # dive back down from the S18 wide (8 f)
    u = sm(lin(f, 793, 801))
    hi_dir = Vector((-0.22, -0.62, 0.75)).normalized()
    hi_pos = Vector((0.0, 80.0, 0.0)) + hi_dir * 560.0
    pos = side_pos.lerp(hi_pos, (1 - u) ** 3) if f < 801 else side_pos
    pos = pos + Vector((0.0, 0.10, 0.02)) * ss(lin(f, 801, 833))
    roll = math.radians(8.0) * eout(lin(f, 853, 856), 2)
    pos = pos + shake(f, 833, 5, 0.006) + shake(f, 853, 7, 0.012)
    tgt_ = aim(pos, Vector((0.0, 80.0, 0.0)), side_look, u)
    cam(pos, tgt_, keys(f, [(793, 24), (801, 50)]), roll=roll)
    # the bullet: in profile, slow motion over the last 1.5 m (f806-833)
    if 806 <= f < 833:
        dist = 1.5 * (1 - lin(f, 806, 833))
        O['BULLET_TIP'].hide_render = False
        b = O['BULLET']
        b.matrix_world = Matrix.Translation(ip - d * dist) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ \
            Matrix.Rotation(f * 0.9, 4, 'Y')
    # impact: snow and ice burst beside the hood (f833), a short orange pop (exploding round)
    if f >= 833:
        side = d.cross(Vector((0, 0, 1))).normalized()
        dirs = [Vector((0, 0, 1)), side + Vector((0, 0, 0.8)), -side + Vector((0, 0, 0.8)), -d + Vector((0, 0, 0.6)),
                side * 0.5 - d + Vector((0, 0, 0.3)), Vector((0, 0, 1)) - side * 0.3]
        for i, (ob, dv) in enumerate(zip(PLUME, dirs)):
            puff(ob, f, 833 + i * 0.4, ip, dv.normalized(), v0=3.2 - 0.3 * i, r0=0.03, r1=0.30 + 0.04 * i, life=60.0,
                 dmax=3.0, rise=0.04, seed=11.0 + i)
        for i, cr in enumerate(CRUMBS):
            a = (f - 833) / 30.0
            if a < 0.7:
                cr.hide_render = False
                v = Vector(((i % 5 - 2) * 0.6, -0.8 - 0.2 * (i % 3), 1.6 + 0.25 * (i % 4)))
                cr.location = ip + v * a - Vector((0, 0, 4.9 * a * a))
        if f < 835:
            fl = O['MUZZLE_FLASH']
            fl.hide_render = False
            fl.matrix_world = Matrix.Translation(ip) @ (-d).to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((0.5, 0.4, 0.5, 1))
            O['FLASH_LIGHT'].data.energy = 300.0
    STATE['slowmo'] = (806, 833)
    STATE['whiteout'] = ss(lin(f, 853, 861))
    STATE['music_cut'] = 833


HOS = Vector((0.0, 0.0, -40.0))


@shot(862, 928)
def s20(f):
    # indoors: no sun, the world light dimmed (the room is under the wide ground)
    sun_day(layout.SUN_DIR, 0.0)
    SUN.data.energy = 0.0
    if 'Background' in WORLD:
        WORLD['Background'].inputs['Strength'].default_value = DAY['bg'] * 0.12
    eye = HOS + Vector((-0.86, -0.60, 0.84))
    ceil = eye + Vector((0.25, 0.10, 2.0))
    cal = O['H_CAL_BOARD'].matrix_world.translation.copy()
    near_cal = cal + Vector((-0.04, -0.95, -0.06))
    # 1) POV on the ceiling as the lids open (post: lids + blur), 2) whip to the wall calendar (f880-890)
    w = sm(lin(f, 880, 890))
    pos = eye.lerp(near_cal, w) + Vector((0, 0, 0.12 * math.sin(math.pi * w)))
    look = aim(pos, ceil, cal, ss(lin(f, 879, 889)))
    lens = keys(f, [(862, 24), (879, 24), (890, 50), (927, 56)])
    pos = pos + (cal - near_cal).normalized() * 0.06 * ss(lin(f, 913, 927))
    cam(pos, look, lens, fstop=2.8 if f >= 890 else None, focus=cal)
    # tear-off pages: 8..12 March flip up and fly off, 13 stays (war ends, f913)
    for i in range(5):
        fi = 893 + i * 4.0
        hg = O['H_CAL_HINGE_%d' % i]
        if f >= fi:
            a = (f - fi) / 30.0
            hg.rotation_euler = (math.radians(-170) * ss(a / 0.12), 0, 0)
            hg.delta_location = Vector((0.03 * a, -0.4 * a, 0.25 * a + 1.2 * a * a))
            pg = O['H_CAL_P%d' % i]
            for ob in [pg] + list(pg.children):
                ob.hide_render = a > 0.35
    STATE['lids'] = ss(lin(f, 866, 877))
    STATE['wake_blur'] = 1.0 - ss(lin(f, 868, 880))
    STATE['whitein'] = 1.0 - ss(lin(f, 862, 868))
    STATE['stat_date'] = lin(f, 913, 919)

# ================= driver =================
def go(f):
    reset()
    for a, b, fn in SHOTS:
        if a <= f < b:
            fn(f)
            STATE['shot'] = fn.__name__
            break
    STATE['f'] = f
    return STATE
