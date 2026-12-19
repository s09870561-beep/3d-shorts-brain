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


def pitch_of(d):
    d = Vector(d).normalized()
    return math.degrees(math.asin(max(-1.0, min(1.0, d.z))))


def pitch_by(d, deg):
    """Rotate direction d up (+) / down (-) by deg about its horizontal axis."""
    d = Vector(d).normalized()
    ax = d.cross(Vector((0, 0, 1)))
    if ax.length < 1e-6:
        return d
    return (Matrix.Rotation(math.radians(deg), 3, ax.normalized()) @ d).normalized()


def yaw_by(d, deg):
    return (Matrix.Rotation(math.radians(deg), 3, 'Z') @ Vector(d)).normalized()


def clamp_pitch(pos, target, lo=-35.0, hi=89.0):
    """Keep the view pitch inside [lo, hi] degrees (no looking straight down at the snow on a dash)."""
    pos = Vector(pos)
    d = (Vector(target) - pos).normalized()
    p = pitch_of(d)
    if p < lo:
        d = pitch_by(d, lo - p)
    elif p > hi:
        d = pitch_by(d, hi - p)
    return pos + d * 10.0


def kick(f, f0, dur, deg, freq=12.0, seed=0.0):
    """Rotational shake (deg pitch/yaw) decaying over dur frames: the camera body takes the shot, not just a slide."""
    if f < f0 or f > f0 + dur:
        return 0.0, 0.0
    t = (f - f0) / dur
    a = deg * (1 - t) ** 2
    w = 2 * math.pi * freq / 30.0
    return a * math.sin((f - f0) * w + seed), a * 0.7 * math.sin((f - f0) * w * 1.3 + 1.1 + seed)


def cam(pos, target, lens=50.0, roll=0.0, fstop=None, focus=None, rot=(0.0, 0.0)):
    pos = Vector(pos)
    target = Vector(target)
    RIG.location = pos
    if rot[0] or rot[1]:
        d = yaw_by(pitch_by(target - pos, rot[0]), rot[1])
        target = pos + d * (target - pos).length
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
NOW = [1.0]                  # the frame go() is evaluating (shots pass it implicitly to simo())
# idle periods divide f1053 - f1 exactly, so the loop frame breathes in the same phase as frame 1
BREATH_T = 1052.0 / 13.0     # 80.9 f, 2.7 s
SWAY_T = 1052.0 / 8.0        # 131.5 f


def idle(f):
    """Breathing (spine deg) and head sway (rad): characters never freeze (panel lesson 'breathing characters')."""
    br = 0.9 * math.sin(2 * math.pi * (f - 1.0) / BREATH_T)
    sw = math.radians(0.4) * math.sin(2 * math.pi * (f - 4.0) / SWAY_T)
    return br, sw


EYE_BASE = (6.0, 10.0)      # gaze (yaw deg, pitch deg) from the rig's rest gaze: downrange along the bore, not at the stock
LID_BASE = 0.0


def simo(eye=None, lid=None, still=False, **prm):
    f = NOW[0]
    if not still:
        br, sw = idle(f)
        prm['breathe'] = prm.get('breathe', 0.0) + br
        prm['head_yaw'] = prm.get('head_yaw', 0.0) + sw
    eye = eye if eye is not None else EYE_BASE
    lid = LID_BASE if lid is None else lid
    key = tuple(sorted((k, (tuple(round(x, 5) for x in v) if hasattr(v, '__len__') else round(v, 5)))
                       for k, v in prm.items() if v is not None))
    key = key + (tuple(round(x, 5) for x in RIFLE_S.matrix_world.translation),
                 tuple(round(x, 5) for x in RIFLE_S.matrix_world.to_quaternion()),
                 tuple(round(x, 4) for x in eye), round(lid, 4))
    if _last_pose.get('k') == key:
        return
    simo_pose.pose(SIMO_RIG, SIMO_ROOT, RIFLE_S, **prm)
    eyes(SIMO_RIG, eye, lid)
    _last_pose['k'] = key


def eyes(arm, eye, lid):
    """Turn both eyeballs about the head's own up / side axes (after pose(), which resets them), and the upper lids."""
    hm = (arm.matrix_world @ arm.pose.bones['head_07'].matrix).to_3x3()
    el, er = P.head(arm, 'eye_l_011'), P.head(arm, 'eye_r_013')
    side = (el - er).normalized()                            # head's left
    fwd = Vector((0.0, 1.0, 0.0))                            # prone and aiming: the face looks down the bore (+Y)
    up = side.cross(fwd).normalized()
    if up.z < 0:
        up = -up
    yaw, pitch = eye
    for n in ('eye_l_011', 'eye_r_013'):
        if yaw:
            P.turn(arm, n, up, math.radians(yaw))
        if pitch:
            P.turn(arm, n, side, math.radians(-pitch))
    if lid:
        for n in ('eyelid_l_017', 'eyelid_r_019'):
            if n in arm.pose.bones:
                P.turn(arm, n, side, math.radians(-lid))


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
    """exhales = list of (t0, strength, [blob indices][, size, life, direction, seed]) -- blobs are reused, latest wins.
    direction/seed default to BR_DIR and a t0-based seed; the S01/S22 wisp passes both so f1053 == f1 exactly."""
    used = set()
    el, er, mo = face_pts()
    for ex in exhales:
        t0, s, idx = ex[:3]
        size = ex[3] if len(ex) > 3 else 1.0
        life = ex[4] if len(ex) > 4 else 64.0
        dirv = Vector(ex[5]).normalized() if len(ex) > 5 and ex[5] is not None else BR_DIR
        sd = ex[6] if len(ex) > 6 else None
        origin = mo + dirv * 0.02
        for j, bi in enumerate(idx):
            if f >= t0 + j * 2.5 - 0.0:
                puff(BREATH[bi], f, t0 + j * 2.5, origin, dirv + Vector((0.08 * (j - 1), 0, 0.05 * j)),
                     v0=1.0 * s, r1=(0.20 + 0.06 * j) * size, dmax=3.5 * s,
                     seed=(bi * 1.3 + t0 * 0.01) if sd is None else sd + j, life=life)
                used.add(bi)
    for i, ob in enumerate(BREATH):
        if i not in used:
            setfx(ob, 0.0)
            ob.hide_render = True
            ob.hide_viewport = True


# ---------------- glints ----------------
GLINTS = ('GLINT_E', 'GLINT_S', 'BOKEH_GLINT')


def glint(name, pos, glow, size, cap=True):
    """Camera-facing star card. Call AFTER cam(). A card is never allowed to cover the lens: its size is capped at
    5 % of its distance and it hides inside 4 cm (the f653 white frames were the camera inside GLINT_E)."""
    ob = O[name]
    ob.location = pos
    camp = RIG.location
    dist = (camp - Vector(pos)).length
    if cap:
        size = min(size, 0.05 * dist)
    if dist < 0.04:
        glow = 0.0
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
OPT = lambda n: O.get(n)
BURST = [O[n] for n in ('BURST_%d' % i for i in range(6)) if n in O]
SHARDS = [O[n] for n in ('SHARD_%d' % i for i in range(12)) if n in O]
CLUMP = [O[n] for n in ('SNOW_CLUMP_%d' % i for i in range(3)) if n in O]
# lights keyed per shot (b17): name -> energy when on
G_LOC0 = O['GHOST_HOOD'].location.copy()
FL_BASIS0 = O['FLASH_LIGHT'].matrix_basis.copy()
SHOT_LIGHTS = ('FILL_SNOWBOUNCE', 'RIM_ENEMY', 'EYE_CATCH', 'CHIN_BOUNCE', 'MOON')


def reset():
    for n in GLINTS:
        if n in O:
            O[n]['glow'] = 0.0
            O[n].color = (0, 0, 0, 1)
            O[n].hide_render = True
    O['MUZZLE_FLASH'].hide_render = True
    O['FLASH_LIGHT'].data.energy = 0.0
    O['FLASH_LIGHT'].matrix_basis = FL_BASIS0
    for n in SHOT_LIGHTS:
        if n in O:
            O[n].data.energy = 0.0
    for ob in BURST + CLUMP:
        setfx(ob, 0.0)
        ob.hide_render = True
        ob.location = (0, 0, -100)
    for ob in SHARDS:
        ob.hide_render = True
        ob.location = (0, 0, -100)
        ob.scale = (1, 1, 1)
    for n in ('BULLET_TRAIL', 'SCOPE_BERM', 'REFL_PLATE'):
        if n in O:
            O[n].hide_render = True
    if 'RIFLE_SCOPE' in O:
        scope_rifle(True)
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
    O['GHOST_HOOD'].delta_location = (0, 0, 0)
    O['GHOST_HOOD'].location = G_LOC0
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


FROST_LOOP = 0.30            # light frost on f1 == f1053 (S22's frost creeps back to it)
TILT01 = Vector((0.0, 0.0, -0.05))   # ~3 deg down: the blurred spruce band sits high in frame for the bokeh glint
# the wisp leaves the lips sideways (frame left), never toward the lens; S22 replays it so f1053 == f1
WISP_DIR = Vector((0.80, 0.55, 0.10))
WISP = lambda t0: (t0, 0.40, [0], 0.75, 34.0, WISP_DIR, 7.0)


def s01_cam(f):
    """S01 face camera (also S22's last frame: the loop lock)."""
    tgt, el = face_target()
    d = keys(f, [(1, 0.98), (30, 0.80)], ease=lambda t: eout(t, 2.5))
    return tgt + FACE_DIR * d, tgt + TILT01, el


def screen_point(fx, fy, dist):
    """World point at screen fraction (fx, fy from top-left) and distance from the CURRENT camera (after cam())."""
    R3 = RIG.rotation_quaternion.to_matrix()
    k = CAM.data.lens / CAM.data.sensor_width            # sensor fits the 1920 height
    W, H = 1080.0, 1920.0
    dv = R3 @ Vector(((fx - 0.5) * W / (k * H), (0.5 - fy) / k, -1.0))
    return RIG.location + dv.normalized() * dist


def face_lights():
    """S01/S22 face: a tiny camera-side catchlight in the eye and a warm snow bounce under the chin (the chin sat in a
    dead purple-grey band)."""
    el, er, mo = face_pts()
    ec, cb = O.get('EYE_CATCH'), O.get('CHIN_BOUNCE')
    if ec is not None:
        ec.location = RIG.location + (el - RIG.location) * 0.55 + Vector((0, 0, 0.06))
        ec.data.energy = 3.0
    if cb is not None:
        cb.location = mo + Vector((0.0, 0.10, -0.14))
        cb.rotation_mode = 'QUATERNION'
        cb.rotation_quaternion = (mo - cb.location).to_track_quat('-Z', 'Y')
        cb.data.energy = 6.0


@shot(1, 37)
def s01(f):
    # frame 1 = something on your body already happening + danger: the frost races over the lashes, a breath wisp
    # leaves the lips, the eyes dart downrange on "forty", a shiver runs through him, a glint blinks in the trees
    sac = ss(lin(f, 16, 18)) - ss(lin(f, 26, 31))
    shiver = math.radians(0.5) * math.sin(math.pi * (f - 16) / 2.0) * (1 - lin(f, 16, 25)) if 16 <= f <= 25 else 0.0
    simo(eye=(EYE_BASE[0] + 6.0 * sac, EYE_BASE[1] + 2.0 * sac), head_roll=shiver)
    jaw(0.0)
    frost(keys(f, [(1, FROST_LOOP), (16, 1.0)], ease=lambda t: eout(t, 1.6)))
    pos, tgt, el = s01_cam(f)
    cam(pos, tgt, 85, fstop=2.4, focus=el)
    face_lights()
    breath(f, [WISP(-3.0)])          # age 4 f on f1: still at the lips, over the dark stock
    if 7 <= f <= 13:
        g = 18.0 * math.sin(math.pi * lin(f, 7, 13))
        glint('BOKEH_GLINT', screen_point(0.685, 0.20, 60.0), g, 1.2)
    STATE['frost_race'] = lin(f, 1, 16)


EXHALE = (47, 1.1, [1, 2, 3, 4], 0.70, 40.0)     # "Breathe out": a 0.4-0.5 m gold jet that thins in ~1 s


def glint_plant(f):
    """The f70s plant for S15's 'that flash in the trees?': a star on his objective while the tree line is in frame."""
    g = keys(f, [(72.0, 0.0), (76.0, 22.0), (80.0, 0.0)], ease=ss)
    if g > 0:
        glint('GLINT_E', enemy_scope_pos(0.03), g, 8.0)      # ~4 % star at 240 m on a 35 mm lens (2.6 read as a 1 % dot)


def s02_cam(f):
    f = min(f, 77.0)
    tgt, el = face_target()
    cl = BREATH[2].location.copy() if BREATH[2].get('dens', 0) > 0 else tgt + BR_DIR * 0.3
    # spherical crane: pull straight back, then rise over Simo (1.0 m, not 1.5: no top-down view) to an
    # over-the-shoulder view of the far trees
    t = keys(f, [(37, 0.0), (49, 0.06), (63, 0.42), (76, 1.0)], ease=ss)
    p_face = tgt + FACE_DIR * 0.80
    p_back = tgt + FACE_DIR * 1.9 + Vector((0, 0, 0.35))
    p_top = tgt + Vector((-0.9, -0.3, 1.0))
    p_sh = tgt + Vector((-0.12, -0.55, 0.22))       # tight behind his head: hood fills the lower frame
    pos = spline([p_face, p_back, p_top, p_sh], t)
    far = enemy_scope_pos()
    # one slerp from the cloud to the tree line (f58-74): the far scope ends ~13 deg above centre (y ~28 %)
    d_cloud = (tgt.lerp(cl, 0.45) - pos).normalized()
    d_far = pitch_by(yaw_by((far - pos).normalized(), -2.0), -13.0)
    d = d_cloud.slerp(d_far, ss(lin(f, 58, 74)), d_cloud)
    target = clamp_pitch(pos, pos + d, -35.0)
    lens = keys(f, [(37, 85), (52, 40), (70, 35)])
    return pos, target, lens, cl


@shot(37, 77)
def s02(f):
    # inhale on "Breathe" (lip-part f37), deflate as the breath goes out
    infl = 1.2 * ss(lin(f, 38, 44)) - 2.7 * ss(lin(f, 47, 60))
    simo(breathe=infl)
    jaw(keys(f, [(37, 0.0), (43, 1.0), (60, 0.8), (72, 0.2)]))
    frost(1.0)
    breath(f, [EXHALE])
    pos, target, lens, cl = s02_cam(f)
    cam(pos, target, lens, fstop=keys(f, [(37, 4.0), (56, 4.0), (66, 16.0)]), focus=cl)
    glint_plant(f)


@shot(77, 105)
def s03(f):
    simo()
    jaw(0.2)
    breath(f, [EXHALE])          # same exhale as S02: continuous
    E = layout.ENEMY.copy()
    E.z = layout.ground_z(E.x, E.y)
    he = P.head(ENEMY_RIG, 'head_07')
    sh_r = P.head(ENEMY_RIG, 'upperarm_r_049')
    start, t_start, _, _ = s02_cam(77.0)            # = S02's last camera
    side = E + Vector((-1.4, -1.6, 0.9))            # front-right of him, outside his rifle line
    # over-the-shoulder landing: right of and above his right shoulder (he faces -Y, his right is -X), behind him
    land = sh_r + Vector((-0.32, 0.95, 0.30))
    # 1) the dash: one smootherstep along the sight line, 1.8 m arch; lands on him by "sniper" (f83)
    u = sm(lin(f, 77, 85))
    p1 = start.lerp(side, u) + Vector((0, 0, 1.8 * math.sin(math.pi * u)))
    # 2) the swing round his right side to behind him over 12 f, braking with a small overshoot
    w = back_out(lin(f, 84, 96), 1.3)
    ra, rb = side - E, land - E
    a0 = math.atan2(ra.y, ra.x)
    a1 = math.atan2(rb.y, rb.x)
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    if a0 - a1 > math.pi:
        a1 += 2 * math.pi
    ang = a0 + (a1 - a0) * w
    rad = mix(ra.xy.length, rb.xy.length, w) + 0.35 * math.sin(math.pi * clamp(w))
    p2 = E + Vector((math.cos(ang) * rad, math.sin(ang) * rad, mix(ra.z, rb.z, w)))
    pos = p1.lerp(p2, ss(lin(f, 83, 86)))
    # 3) push toward his scope (ease-in) before the cut into it
    sc_e = O['RIFLE_E_SCOPE_EYEPIECE'].matrix_world.translation.copy()
    pos = pos.lerp(sc_e + (pos - sc_e) * 0.45, ein(lin(f, 96, 104), 2.2))
    # view: S02's direction slerps onto him over f77-81 (no backward/downward look), then down his barrel to you
    d0 = (t_start - start).normalized()
    # look at a point 5 m past his head along the approach: the camera brakes 2 m from him, and aiming AT the head
    # whipped the view 40-70 deg/f as it arrived (path check f84-86)
    appr = Vector(((side - start).x, (side - start).y, 0)).normalized()
    d_him = (he + Vector((0, 0, 0.1)) + appr * 5.0 * ss(lin(f, 79, 85)) - pos).normalized()
    d = d0.slerp(d_him, sm(lin(f, 77, 81)), d0)
    mound = Vector((0.0, 0.1, 0.25))
    d_ots = yaw_by((mound - pos).normalized(), 4.0)     # your mound right of centre, his hat and scope frame left
    d = d.slerp(d_ots, ss(lin(f, 86, 95)), d)
    d_sc = (sc_e - pos).normalized()
    d = d.slerp(d_sc, ein(lin(f, 97, 104), 2.0) * 0.6, d)
    target = clamp_pitch(pos, pos + d, -15.0)
    lens = keys(f, [(77, 35), (83, 28), (95, 32), (104, 50)], ease=ss)
    cam(pos, target, lens)
    glint_plant(f)
    STATE['whoosh'] = (77, 95)


@shot(105, 137)
def s04(f):
    simo()
    jaw(keys(f, [(104, 0.2), (108, 0.9), (124, 0.5)]))
    frost(1.0)
    tgt, el = face_target()
    breath(f, [(47, 1.1, [1, 2], 0.70, 40.0), (106, 1.8, [3, 4, 0], 1.2, 70.0)])
    sp = enemy_scope_pos(0.06)          # just in front of his objective: the view down his scope
    cl = BREATH[4].location.copy() if BREATH[4].get('dens', 0) > 0 else tgt + BR_DIR * 0.3
    # scope view: very long lens from the enemy's scope; reticle lock = view centring on the cloud
    off = Vector((0.45, 0, 0.18)) * (1 - back_out(lin(f, 105, 118), 1.2))
    scope_view(f, sp, cl + off, keys(f, [(118, 2400), (136, 2480)]))   # a slow 3 % creep: the lock stays alive
    STATE['mode'] = 'scope'
    STATE['reticle_lock'] = lin(f, 105, 118)
    STATE['outline'] = ('cloud', cl, lin(f, 121, 128))



def scope_view(f, sp, target, lens):
    """Enemy-scope POV: his breathing sways the reticle 1-2 px; SCOPE_BERM (a snow crest only these views see) hides
    your hood, so the only giveaways are the cloud, the puff and the flash."""
    sway = Vector((0.006 * math.sin(2 * math.pi * f / 61.0), 0.0, 0.004 * math.sin(2 * math.pi * f / 47.0 + 1.0)))
    cam(sp, Vector(target) + sway, lens)
    if 'SCOPE_BERM' in O:
        O['SCOPE_BERM'].hide_render = False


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
        k = 1.0 if f < f0 + 1 else 0.35
        fl.hide_render = False
        # a different roll per shot: the 5-point star is not the same sticker every time
        fl.matrix_world = Matrix.Translation(p) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ \
            Matrix.Rotation(f0 * 1.7, 4, 'Y') @ Matrix.Diagonal((k, 0.8 + 0.6 * k, k, 1.0))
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
    H = scale * (1.5 * (1 - math.exp(-7.0 * age)) + 0.18 * age)          # column height: fits the 9:16 frame
    W = scale * (0.10 + 0.42 * (1 - math.exp(-3.0 * age)) + 0.05 * age)  # column half-width
    fade = 1.0 - ss((f - f0 - 55) / 80.0)
    wind = side * (0.10 * age * age)
    col = PLUME[0]
    col.hide_render = False
    col.location = base + Vector((0, 0, H * 0.5)) + flat * (0.15 * H) + wind
    col.rotation_mode = 'QUATERNION'
    col.rotation_quaternion = Quaternion((0, 0, 1), 0.3) @ Vector((flat.x * 0.15, flat.y * 0.15, 1)).normalized().to_track_quat('Z', 'Y')
    col.scale = (W, W * 0.85, max(H * 0.55, 0.05))
    setfx(col, 4.2 * (0.55 / max(W, 0.05)) * eout(clamp(age / 0.05), 2) * fade, Vector((0.3, 1.1 + age * 0.2, 0.5 - age * 0.35)))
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
    m_pos = mo + Vector((-0.58, 0.42, 0.28))        # 12 cm higher: the arm passes under the frame centre
    ax = (mo.lerp(SCOOP, 0.5) - m_pos).normalized()  # the macro's view axis
    app = m_pos - ax * 2.5                           # the dash arrives along that axis (no 63 deg snap on landing)
    # 1) reverse dash down the sight-line, arched 4 m (the frame bottom sees far snow, not the ground edge)
    u = sm(lin(f, 137, 144))
    # quadratic bezier whose last leg comes in ALONG the macro axis (a straight dash arrived down the sight-line
    # and the view turned 75 deg in one frame at f143.5 to line up with the macro)
    c_ = app - ax * 12.0 + Vector((0, 0, 1.5))
    dash = sp * (1 - u) ** 2 + c_ * (2 * (1 - u) * u) + app * (u * u)
    # 2) the last 2.5 m along the view axis, braking with a ~2 cm overshoot
    v = back_out(lin(f, 144, 150), 1.3)
    land = app.lerp(m_pos, v)
    push = m_pos + (focus - m_pos) * 0.18 * ss(lin(f, 150, 196))
    pos = dash if f < 144 else (land if f < 150 else push)
    # view: fixed directions slerped over 7 f (the sight-line -> the macro axis), so the turn rate is bounded
    # (~20 deg/f) whatever the path does; position-dependent aims swung 40-75 deg/f near the landing
    d_face = (Vector((0.0, 0.1, 0.15)) - sp).normalized()
    d_mac = (focus - pos).normalized()
    d_ax = (focus - m_pos).normalized()
    dv = d_face.slerp(d_ax, ss(lin(f, 138.5, 145.5)), d_face)
    tgt_ = pos + dv.slerp(d_mac, ss(lin(f, 144, 147)), dv)
    lens = math.exp(mix(math.log(2400), math.log(50), eout(lin(f, 137, 142), 2)))
    cam(pos, tgt_, lens, fstop=keys(f, [(144, 16.0), (149, 2.8)]) if f >= 144 else None, focus=focus)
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
    # searching: scan - check - scan. Starts where the cloud was (0.9 m left of the hood), never rests on him
    # (>= 0.4 m off the hood), and the last sweep runs the way S07's whip continues
    xs = keys(f, [(197, -0.90), (201, -0.90), (205, 0.75), (208, 0.75), (212, -0.55)], ease=sm)
    if f > 212:
        xs = -0.55 - 1.4 * ein(lin(f, 212, 215), 2.0)      # accelerates into the whip to S07
    zs = 0.42 + 0.05 * math.sin(lin(f, 197, 215) * math.pi * 3.0)
    scope_view(f, sp, face + Vector((xs, 0.0, zs)), 2400)
    STATE['mode'] = 'scope'
    STATE['search'] = lin(f, 197, 215)


SIDE_YAW = 32.0      # S07/S10: swung from a side profile to a front three-quarter (the spruce wall behind the plume)
SIDE_LOOK = -0.40    # look point along the bore from the muzzle (m)
SIDE_LENS = 28.0
WHIP_SIGN = 1.0      # S07/S10 whip-in direction (matched to the outgoing scope sweep)


def side_cam(f, crane=0.0, pull=0.0):
    """S07/S10 framing: low front three-quarter from his right. Head ~x 25 %, muzzle ~x 60 %, the plume rising up
    the centre column against the dark spruce edge (it was white-on-sky at the frame edge, under the UI column)."""
    p, d = BASE_RS.translation.copy(), (BASE_RS.to_3x3() @ Vector((0, 1, 0))).normalized()
    look = p + d * SIDE_LOOK + Vector((0, 0, 0.05))
    off = Matrix.Rotation(math.radians(SIDE_YAW), 3, 'Z') @ Vector((2.15, -0.45, 0.14)) * 1.35
    # crane: rotate the offset up about the look point
    ax = off.cross(Vector((0, 0, 1))).normalized()
    off = Matrix.Rotation(math.radians(crane), 3, ax) @ off
    off = off * (1.0 + pull)
    return look + off, look


def side_whip(f, f0, dur, amt):
    """The whip-in from the scope view: arrives with a yaw swing that continues the outgoing sweep's direction."""
    return WHIP_SIGN * amt * (1.0 - eout(lin(f, f0, f0 + dur), 3))


@shot(215, 292)
def s07(f):
    recoil(f, 233)
    # breath-hold settle before the trigger (f229-232), the shoulder takes the kick a frame after the rifle
    hold = ss(lin(f, 228, 232)) * (1 - ss(lin(f, 236, 244)))
    kickh = math.radians(2.0) * ss(lin(f, 234, 236)) * (1 - ss(lin(f, 237, 241)))
    simo(breathe=-0.6 * hold, head_pitch=math.radians(-0.5) * hold + kickh)
    jaw(0.05)
    frost(1.0)
    flash(f, 233)
    plume(f, 233.5, scale=1.0)
    crane = 20.0 * ss(lin(f, 250, 291))
    pos, look = side_cam(f, crane=crane, pull=0.30 * ss(lin(f, 248, 291)))
    fwd = (BASE_RS.to_3x3() @ Vector((0, 1, 0))).normalized()
    # the frame moves up the bore onto the plume as it rises (reached by "blasts" f246), then up its column
    tgt_ = look + fwd * 0.12 * ss(lin(f, 236, 246)) + Vector((0, 0, 0.55 * ss(lin(f, 246, 291))))
    pos = pos + shake(f, 233, 5, 0.004) + shake(f, 246, 4, 0.002)
    k1, k2 = kick(f, 233, 6, 0.35), kick(f, 246, 5, 0.15, seed=1.3)
    cam(pos, tgt_, SIDE_LENS, fstop=5.6, focus=look, rot=(k1[0] + k2[0], k1[1] + k2[1] + side_whip(f, 215, 6, 9.0)))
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
    # the snap starts 0.3 m off the plume's edge (f292 shows trees and snow, not a grey wash)
    start = pc + Vector((0.95, 0.0, 0.45))
    w = back_out(lin(f, 292, 296), 1.8)
    t = start.lerp(pc, clamp(w, 0.0, 1.2))
    scope_view(f, sp, t, 1500)
    STATE['mode'] = 'scope'
    STATE['outline'] = ('puff', pc, lin(f, 297, 304))


# ================= S09-S12 =================
PATCH = O['ICE_PATCH']


def ice_state(f):
    """wet radius, freeze radius (m) and sparkle as functions of the frame; persists after S09."""
    wet = 0.17 * eout(lin(f, 327, 348), 2)
    frz = 0.19 * ss(lin(f, 356, 366))
    spk = ss(lin(f, 359, 368))
    return wet, frz, spk


def set_ice(f):
    """Call AFTER any sun change in the shot: the sparkles are sun glints, gated by the sun (they glowed at night)."""
    wet, frz, spk = ice_state(f)
    sun = clamp(SUN.data.energy / max(DAY['e'], 1e-6))
    set_col(PATCH, (wet / 0.5, frz / 0.5, spk * sun, 1))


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
        for bp, q, rr in zip(pts, (spout, mid, land), (1.0, 0.62, 0.33)):
            bp.co = q
            bp.radius = rr                                       # 6 mm at the spout tapering to 2 mm
        w.data.bevel_depth = 0.006 * (1 - ss(lin(f, 340, 347))) + 0.0005
        # droplets at the landing point
        for i, sh in enumerate(SHARDS[:6]):
            t0 = 328 + i * 2.7
            a = ((f - t0) % 8.0) / 30.0
            if f >= t0 and f < 346:
                sh.hide_render = False
                ang = i * 2.1
                v = Vector((math.cos(ang) * 0.35, math.sin(ang) * 0.35, 0.55))
                sh.location = land + v * a - Vector((0, 0, 4.9 * a * a)) + Vector((0, 0, 0.004))
                sh.scale = (0.5, 0.5, 0.5)
    # camera: top three-quarter macro from his right, arcing ~60 deg round the patch to a low view from in
    # front of the muzzle (the glazed patch, the barrel and the mound behind it); never below the snow
    # the muzzle is in every frame (the referent of "pour water on it"); the arc ends low (~16 deg), looking toward
    # the low sun so the glaze catches it
    a = keys(f, [(317, 0.0), (330, 0.1), (364, 1.0)], ease=sm)
    mt = muzzle()[0]
    ang = mix(math.radians(-14.0), math.radians(40.0), a)
    rad = mix(0.62, 0.85, a)
    hgt = mix(0.52, 0.25, a)
    pos = c + Vector((math.cos(ang) * rad, math.sin(ang) * rad, hgt))
    pos.z = max(pos.z, layout.ground_z(pos.x, pos.y) + 0.09)
    look = c.lerp(mt, 0.35) + Vector((0, 0.0, mix(-0.01, 0.03, a)))
    cam(pos, look, 40, fstop=4.0, focus=c)
    STATE['whoosh'] = None


@shot(372, 395)
def s10(f):
    set_ice(f)
    recoil(f, 376)
    # the proof shot: breath hold, kick into the shoulder, then a bolt cycle fills the hold (f382-392)
    hold = ss(lin(f, 372, 375)) * (1 - ss(lin(f, 379, 386)))
    kickh = math.radians(2.0) * ss(lin(f, 377, 379)) * (1 - ss(lin(f, 380, 384)))
    rg = O['RIFLE_S_R_GRIP'].matrix_world.translation
    fw_ = (BASE_RS.to_3x3() @ Vector((0, 1, 0))).normalized()
    bolt = ss(lin(f, 382, 386)) * (1 - ss(lin(f, 388, 392)))
    rh = rg + Vector((0.0, 0.0, -0.035)) + (Vector((0.03, 0.0, 0.05)) - fw_ * 0.06) * bolt if bolt > 0 else None
    simo(breathe=-0.6 * hold, head_pitch=math.radians(-0.5) * hold + kickh, r_hand=rh)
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
            cr.scale = (1.2, 1.2, 1.2)
    # the same camera as S07 on "blasts" (so the ghost of that plume lands where it was), plus a 3 % push
    pos, look = side_cam(f)
    tgt_ = look + fw_ * 0.12
    pos = pos + (tgt_ - pos) * 0.03 * ss(lin(f, 372, 394))
    pos = pos + shake(f, 376, 5, 0.004)
    k1 = kick(f, 376, 6, 0.35)
    cam(pos, tgt_, SIDE_LENS, fstop=5.6, focus=look, rot=(k1[0], k1[1] + side_whip(f, 372, 5, 6.0)))
    STATE['ghost_plume'] = lin(f, 380, 386) * (1 - lin(f, 390, 394))
    # the box of the S07 plume at "blasts" (same camera): foot beside the muzzle, 1.5 m column leaning downrange
    p_, d_ = muzzle()
    fl_ = Vector((d_.x, d_.y, 0)).normalized()
    b_ = p_ + fl_ * 0.25
    b_.z = layout.ground_z(b_.x, b_.y) + 0.03
    STATE['plume_base'] = b_
    STATE['plume_top'] = b_ + Vector((0, 0, 1.5)) + fl_ * 0.22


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
    # one continuous orbit (no hitch at f402), then an eased creep through the flare (no dead stop at f436)
    phi = keys(f, [(395, 160.0), (436, 35.0)], ease=sm) - 7.0 * eout(lin(f, 436, 447), 2)
    phi = math.radians(phi)
    rad = keys(f, [(395, 0.17), (430, 0.30)], ease=ss)
    off = (fw * math.cos(phi) + up * math.sin(phi)) * rad + Vector((0, 0, 0.06))
    look = e.lerp(l_, keys(f, [(395, 0.0), (412, 0.1), (436, 1.0)], ease=sm))
    pos = ctr + off
    # focus on the tube surface the camera sees (not its axis, 15 mm behind it), then on the objective rim
    foc = look + (pos - look).normalized() * 0.015
    foc = foc.lerp(l_ + (pos - l_).normalized() * 0.012, ss(lin(f, 424, 430)))
    cam(pos, look, 85, fstop=8.0, focus=foc)
    # the sun crosses the objective: a star peaking on "flashes" (f432-434), 30 % by f440
    g = keys(f, [(427, 0.0), (432, 26.0), (434, 26.0), (440, 7.8), (447, 5.0)], ease=ss) if f >= 427 else 0.0
    if g > 0:
        glint('GLINT_S', l_ + fw * 0.004, g, 0.05, cap=False)   # on the glass centre, not a lens-width beside it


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
    scope_view(f, sp, t, keys(f, [(451, 1500), (470, 1750)]))
    glint('GLINT_S', l_ + fw * 0.004, 9.0 * (0.85 + 0.15 * math.sin(f * 1.7)), 1.1)
    STATE['mode'] = 'scope'
    STATE['outline'] = ('flash', l_, lin(f, 452, 458))


# ================= S13-S17 =================
def snowbounce(f, a, b):
    """Cool bounce from the sunlit snow under the rifle in the POV shots: the blurred rear sight reads as blued
    metal (L55-70), not a black smear."""
    lt = O.get('FILL_SNOWBOUNCE')
    if lt is None:
        return
    M = RIFLE_S.matrix_world
    lt.location = M @ Vector((0.0, -0.45, -0.9))
    lt.rotation_mode = 'QUATERNION'
    lt.rotation_quaternion = (M @ Vector((0.0, -0.45, 0.0)) - lt.location).to_track_quat('-Z', 'Y')
    lt.data.energy = 32.0 * ss(lin(f, a, a + 3)) * (1 - ss(lin(f, b - 3, b)))

def eye_view(lead=0.0):
    """Sight-picture camera, from the measured rifle mesh (rifle-local, muzzle at y 0): front post tip
    (0, -0.025, 0.0252), rear notch (0, -0.69, 0.0157) between ears up to 0.025 at y -0.72. The old anchors put
    the line through the rear sight block, which filled the frame as a blur. The camera sits 11 cm behind the
    notch, 3 mm above the post tip, looking parallel to the bore: blurred rear sight band low in frame, the
    post tip just under the centre, the target on top of it."""
    M = RIFLE_S.matrix_world
    R3 = M.to_3x3()
    pos = M @ Vector((0.0, -0.80 + lead, 0.0285)) + Vector((0.0, 0.0, 0.0004 * math.sin(2 * math.pi * NOW[0] / 60.0)))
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
    pos_eye, rn, fp, d = eye_view()
    # 1) S12 cuts here: open on the iron-sight rifle beside him and push in 0.15 m (the old lateral slide off the
    #    scoped rifle ran at 150-180 % of the frame width per frame)
    side1 = rn + Vector((-0.42, -0.22, 0.13))      # wide enough to read the whole iron-sight rifle
    p1 = side1 + (side1 - rn).normalized() * 0.15 * (1.0 - sm(lin(f, 471, 483)))
    t1 = rn
    # 2) settle behind the eye; the notch/post alignment closes on "iron sights" (f506-514)
    v = sm(lin(f, 484, 500))
    mis = Vector((0.006, 0.0, 0.010)) * (1.0 - ss(lin(f, 504, 514)))
    pos = p1.lerp(pos_eye + mis, v)
    tgt_ = aim(pos, t1, fp + d * 30.0, v)
    foc = rn.lerp(fp, ss(lin(f, 500, 512)))
    lens = keys(f, [(471, 45), (486, 45), (510, 55), (514, 55), (534, 62)])
    cam(pos, tgt_, lens, fstop=keys(f, [(486, 4.0), (494, 5.6)]), focus=foc)
    snowbounce(f, 486, 535)
    STATE['sight_click'] = 514
    STATE['arrow_eye_post'] = lin(f, 514, 526)


@shot(535, 565)
def s14(f):
    set_ice(f)
    # head drops from scope height to the iron-sight line on "lower" (f544): 3 f anticipation, overshoot
    HL0 = 0.08                                  # scope height above the iron-sight line (8 cm: the drop reads, >= 25 px)
    hl = -HL0 + HL0 * back_out(lin(f, 541, 549), 1.6) - 0.008 * math.sin(math.pi * lin(f, 538, 541))
    simo(head_low=hl)
    jaw(0.05)
    frost(1.0)
    el, er, mo = face_pts()
    head = P.head(SIMO_RIG, 'head_07')
    # ghost of the old head at scope height: lifted in WORLD Z from its own (parent-deformed) placement
    # (delta_location in the hood's bone-parent space slid it back along the body)
    g = O['GHOST_HOOD']
    g.hide_render = f < 540
    GL = 0.12                                   # ghost lift: the drop exaggerated a little so it reads on a phone
    lift = GL * (HL0 + hl) / HL0 if f >= 540 else 0.0
    g.delta_location = (0, 0, 0)
    g.location = G_LOC0
    bpy.context.view_layer.update()
    g.matrix_world = Matrix.Translation((0, 0, lift)) @ g.matrix_world
    # enemy's sight line passes just over the lowered head
    sp = enemy_scope_pos()
    old_eye = er + Vector((0, 0, lift))
    ae = O['ARROW_E']
    if f >= 547:
        tgt_line = old_eye + Vector((0, 0, 0.012))
        d = (tgt_line - sp).normalized()
        st = tgt_line - d * 2.6
        ae.hide_render = False
        L = 2.6 * ss(lin(f, 547, 556)) + 0.35
        ae.matrix_world = Matrix.Translation(st) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Diagonal((2.0, L, 2.0, 1))
    ad = O['ARROW_DROP']
    if f >= 544:
        ad.hide_render = False
        top = old_eye + Vector((-0.14, 0, 0.0))  # 8 cm in front of the face on the camera side, not inside the ghost
        dn = Vector((0, 0, -1))
        L = max(0.02, lift - 0.025) * ss(lin(f, 544, 551)) + 0.001
        ad.matrix_world = Matrix.Translation(top) @ dn.to_track_quat('Y', 'X').to_matrix().to_4x4() @ Matrix.Diagonal((2.5, L, 2.5, 1))
    look = head + Vector((0.0, 0.14 + 0.057, 0.05))   # panned 8 % left: the spruce trunk clears the heads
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
    start = tgt + Vector((-0.14, -0.62, 0.27))
    end = tgt.lerp(sp, 0.42) + Vector((0, 0, 1.2))
    u = sm(lin(f, 565, 592))
    pos = start.lerp(end, u) + Vector((0, 0, 0.6 * math.sin(math.pi * u)))
    pos = pos + Vector((0, 1.0, 0)) * ss(lin(f, 592, 600))
    lens = keys(f, [(565, 35), (592, 85), (600, 90)])
    cam(pos, sp + Vector((0, 0, 0.2)), lens)
    # the callback: the S11 star shape at ~5 % of the width on "flash" (f574), then settling at 12
    g = keys(f, [(570, 0.0), (573, 40.0), (576, 40.0), (582, 12.0)], ease=ss) if f >= 570 else 0.0
    glint('GLINT_E', enemy_scope_pos(0.03), g, keys(f, [(570, 3.2), (576, 3.2), (582, 2.2)]))
    STATE['whoosh'] = (565, 592)
    STATE['outline'] = ('glint', enemy_scope_pos(), lin(f, 576, 584))


S16_STOP = 0.27      # the push stops with the objective ring in frame (it ended inside the glass: 15 f of dark blue)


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
    # the dash lands off his right shoulder (it flew OVER him to land behind: a 234 deg/f flip at f606)
    behind = E + Vector((-1.35, 0.35, 0.80))
    front = lensp + fwE * 0.85 + Vector((0.55, 0, 0.18))
    near = lensp + fwE * S16_STOP + Vector((0.0, 0, 0.004))
    # dash into the trees (6 f), swing round his right side to a three-quarter front, push to his objective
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
    p3 = front.lerp(near, v) + Vector((0.0, 0.0, 0.002 * math.sin(2 * math.pi * f / 37.0))) * ss(lin(f, 640, 646))
    pos = p1 if f < 607 else (p2 if f < 622 else p3)
    target = aim(pos, E + Vector((0, 0, 0.45)), lensp, ss(lin(f, 612, 624)))
    lens = keys(f, [(601, 50), (622, 60), (642, 90)])
    # DoF on through the whole shot (no pop at f622); on "you" the focus racks from the glass rim to the reflected
    # clearing (a reflection's image sits at the reflected object's distance, ~250 m)
    fs = keys(f, [(601, 16.0), (622, 4.0)])
    fd = (lensp - pos).length
    fd = math.exp(mix(math.log(max(fd, 0.05)), math.log(250.0), ss(lin(f, 638, 645))))
    cam(pos, target, lens, fstop=fs, focus=pos + (target - pos).normalized() * fd)
    # "this is the flash": his glass flashes on "you" (f639)
    g = keys(f, [(633, 0.0), (639, 14.0), (646, 0.0)], ease=ss) if 633 <= f <= 646 else 0.0
    glint('GLINT_E', lensp + fwE * 0.004, g, 0.03)
    lt = O.get('RIM_ENEMY')
    if lt is not None:
        hh = P.head(ENEMY_RIG, 'head_07')
        lt.location = hh + Vector((-0.25, 0.35, 0.30))           # behind/above him, camera-right
        lt.rotation_mode = 'QUATERNION'
        lt.rotation_quaternion = (hh - lt.location).to_track_quat('-Z', 'Y')
        lt.data.energy = 50.0
    if 'REFL_PLATE' in O:
        O['REFL_PLATE'].hide_render = True
    STATE['whoosh'] = (601, 607)
    STATE['outline'] = ('lens', lensp, lin(f, 628, 636))
    STATE['outline_fade'] = 1.0 - lin(f, 638, 642)
    STATE['reflection'] = (lensp, ss(lin(f, 636, 644)))


def sight_pos(fp, sp):
    aimp = sp - Vector((0, 0, HOLD))
    ln_ = (aimp - fp).normalized()
    return fp - ln_ * (0.665 + 0.30) + Vector((0, 0, 0.003)), aimp


HOLD = 1.0           # 6 o'clock hold (m at 246 m): the star sits just above the post tip, not behind it


@shot(653, 691)
def s17(f):
    set_ice(f)
    recoil(f, 670)
    simo()
    jaw(0.05)
    frost(1.0)
    flash(f, 670)
    M = RIFLE_S.matrix_world
    rn = M @ Vector((0.0, -0.69, 0.0157))
    fp = M @ Vector((0.0, -0.025, 0.0252))
    STATE['notch'] = rn
    STATE['post'] = fp
    sp = enemy_scope_pos(0.03)
    # S16 stopped 0.27 m off his objective: a reverse whip down the line to your eye (4 f)
    lensp = O['LENS_E'].matrix_world.translation.copy()
    fwE = (O['RIFLE_E'].matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
    start = lensp + fwE * S16_STOP
    u = sm(lin(f, 653, 657))
    # the post drifts onto the star and settles 2 f before the shot; a breath bob keeps the POV alive
    drift = Vector((0.0, 0.0, 0.006)) * (1 - back_out(lin(f, 657, 668), 1.3)) + Vector((0.004, 0, 0)) * math.sin(lin(f, 657, 668) * math.pi)
    bob = Vector((0.0, 0.0, 0.0004 * math.sin(2 * math.pi * f / 60.0)))
    # sight picture: eye 0.30 m behind the notch (a real cheek weld), on the line from just under his star
    # through the post tip; 85 mm, f/11: the notch reads as a soft V, the tree line only slightly soft
    pos_sp, aimp = sight_pos(fp, sp)
    pos_sp = pos_sp + drift + bob
    pos = start.lerp(pos_sp, u) + Vector((0, 0, 1.2 * math.sin(math.pi * u)))
    d_line = (aimp + drift * 40.0 - pos).normalized()
    d_view = pitch_by(d_line, 1.2)                     # the sight line sits ~5 % below centre
    tgt_ = aim(pos, sp, pos + d_view * 10.0, ss(lin(f, 653, 659)))
    # after the shot the eye racks from the post to the tree line: the star is gone, snow slides off his branch
    fd = math.exp(mix(math.log((fp - pos).length), math.log(246.0), ss(lin(f, 675, 690))))
    k1 = kick(f, 670, 6, 0.6)
    cam(pos, tgt_, keys(f, [(653, 90), (658, 85)]), fstop=keys(f, [(653, 5.6), (659, 11.0)]),
        focus=pos + (tgt_ - pos).normalized() * fd, rot=k1)
    g = 0.0
    if f >= 657:
        g = keys(f, [(657, 6.0), (660, 18.0), (670, 18.0), (671, 10.0), (676, 0.0)], ease=ss) * (0.92 + 0.08 * math.sin(f * 2.1))
    glint('GLINT_E', sp, g, 3.0)
    # a snow clump slides off the branch over his head (>= 3 % of the width)
    clump(f, 673.0, sp + Vector((1.3, 0.4, 1.9)))
    snowbounce(f, 655, 691)
    STATE['music_cut'] = 670 + 12
    STATE['whoosh'] = (653, 657)


def clump(f, t0, origin):
    for i, ob in enumerate(CLUMP):
        puff(ob, f, t0 + i * 1.5, origin + Vector((0.25 * (i - 1), 0.1 * i, -0.15 * i)),
             Vector((0.15 * (i - 1), 0.05, -1.0)), v0=1.4, r0=0.25, r1=0.75 + 0.15 * i, life=26.0, dmax=4.0,
             rise=-2.6, seed=21.0 + i)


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
        WORLD['Background'].inputs['Strength'].default_value = DAY['bg'] * (1.0 - 0.55 * night)
    mo = O.get('MOON')
    if mo is not None:
        mo.rotation_mode = 'QUATERNION'
        mo.rotation_quaternion = dirv.to_track_quat('-Z', 'Y')        # opposite the sun
        mo.data.energy = 0.30 * night
    STATE['sun'] = ss((el + 0.02) / 0.14)


def timelapse(t, cycles=1.0):
    """t 0..1: the sun turns `cycles` days about the polar axis, ending where it began. The night is capped
    (sky x0.45, a cool moon fills it: snow luma 80-95, not a navy void) and dusk is ~3x wider than before."""
    th = 2 * math.pi * cycles * t
    d = Matrix.Rotation(th, 3, POLE) @ layout.SUN_DIR.normalized()
    el = math.asin(max(-1.0, min(1.0, d.z)))
    night = 1.0 - ss((el + 0.12) / 0.30)
    sun_day(d, night)


# ================= S18, S21, S22 =================
def logdist(d0, d1, u):
    return math.exp(mix(math.log(d0), math.log(d1), u))


S18_END = Vector((-0.26, -0.82, 0.515)).normalized()     # ~31 deg down at the top: the horizon and sky show


@shot(691, 793)
def s18(f):
    simo()
    jaw(0.05)
    frost(1.0)
    scope_rifle(False)
    tgt, el = face_target()
    u = sm(lin(f, 695, 782))
    # the frame centre leaves Simo in proportion to the (log-growing) distance, so he stays in frame while close
    dist = logdist(0.9, 560.0, u)
    ctr = tgt.lerp(Vector((0.0, 80.0, 0.0)), (dist - 0.9) / (560.0 - 0.9))
    dirv = Vector((-0.30, -0.80, 0.52)).normalized().slerp(S18_END, u)
    pull = ctr + dirv * dist
    M = RIFLE_S.matrix_world
    fp = M @ Vector((0.0, -0.025, 0.0252))
    sp = enemy_scope_pos(0.03)
    pe, aimp = sight_pos(fp, sp)                                    # = S17's last camera
    # spherical exit: rise 0.45 m and step left off the stock BEFORE pulling back (it flew backwards through his hood)
    early = pe + Vector((-0.25 * ss(lin(f, 691, 699)), 0.0, 0.45 * ss(lin(f, 691, 697))))
    pos = early.lerp(pull, sm(lin(f, 695, 704)))
    d_s17 = pitch_by((aimp - pe).normalized(), 1.2)
    tgt_ = aim(pos, pos + d_s17, ctr, sm(lin(f, 691, 701)))
    # S17's depth of field carries over (no optical seam), focus pulled out as the crane rises, then off
    fs = keys(f, [(691, 11.0), (705, 16.0)]) if f < 705 else None
    fd = logdist(0.97, 30.0, ss(lin(f, 691, 705)))
    cam(pos, tgt_, keys(f, [(691, 85), (705, 35), (782, 24)]), fstop=fs, focus=pos + (tgt_ - pos).normalized() * fd)
    # one day-night-day, eased in (the sun is still on f702 and sweeps from f710), dusk >= 8 f, night stays readable
    timelapse(sm(lin(f, 702, 782)), cycles=1.0)
    set_ice(f)
    STATE['stat_100'] = lin(f, 706, 712)
    STATE['counter_500'] = (lin(f, 730, 748), lin(f, 763, 768))
    STATE['label_kollaa'] = lin(f, 760, 770)
    STATE['pin'] = tgt
    STATE['pin_a'] = ss(lin(f, 726, 736)) * (1 - ss(lin(f, 786, 792)))


LO21 = Matrix.Rotation(math.radians(-8.0), 3, 'Z') @ Vector((-1.7, -2.4, 0.95))   # S21's end = S22's start
LO21 = LO21 * ((LO21.length - 0.40) / LO21.length)                                   # 0.4 m closer
HI21 = Vector((-7.0, -12.0, 9.0))


@shot(928, 990)
def s21(f):
    simo()
    jaw(0.05)
    frost(FROST_LOOP * 0.67)
    set_ice(f)
    scope_rifle(False)
    tgt, el = face_target()
    # one continuous descent to f985 with an 8 deg orbit toward his face: the hood turns to camera on "Haeyhae"
    u = eout(lin(f, 928, 986), 2.2)
    hi = Matrix.Rotation(math.radians(8.0), 3, 'Z') @ HI21
    pos = tgt + hi.lerp(LO21, u) + Vector((0, 0, 1.2 * math.sin(math.pi * u) * (1 - u)))
    look = tgt + Vector((0.0, 0.45, -0.05))
    cam(pos, look, 35)
    STATE['name_card'] = lin(f, 952, 962)
    STATE['whiteflash'] = 1.0 - ss(lin(f, 926, 932))


@shot(990, 1054)
def s22(f):
    # the frost creeps back to frame 1's state; the same wisp leaves the lips on the same frame offset
    simo()
    jaw(0.0)
    scope_rifle(False)
    tgt, el = face_target()
    frost(keys(f, [(990, FROST_LOOP * 0.67), (1053, FROST_LOOP)], ease=ss))
    breath(f, [WISP(1049.0)])        # = WISP(-3) on the loop (f1053 == f1)
    p1, t1, _ = s01_cam(1.0)
    d0 = LO21.length
    d1 = (p1 - tgt).length                       # = S01 frame 1
    u = sm(lin(f, 990, 1053))
    # spherical push: straight in first, then orbit round to the three-quarter front
    w = ss(lin(f, 1005, 1053))
    dirv = LO21.normalized().slerp((p1 - tgt).normalized(), w)
    pos = tgt + dirv * logdist(d0, d1, u)
    lens = math.exp(mix(math.log(35.0), math.log(85.0), u))
    # the aim offset dies quadratically: the face stays in frame for the whole last second (it was cut f1015-1038)
    target = t1 + Vector((0.0, 0.45, -0.05)) * (1 - w) ** 2
    fs = keys(f, [(990, 22.0), (1015, 11.0), (1040, 4.0), (1051, 2.4)])
    cam(pos, target, lens, fstop=fs, focus=el)
    if f >= 1053:
        cam(p1, t1, 85, fstop=2.4, focus=el)      # loop lock: exactly the f1 camera
    if f >= 1030:
        face_lights()
        O['EYE_CATCH'].data.energy *= ss(lin(f, 1030, 1040))
        O['CHIN_BOUNCE'].data.energy *= ss(lin(f, 1030, 1040))
    STATE['stat_deadliest'] = lin(f, 993, 1000)


# ================= S19-S20 =================
IP_OFF = Vector((0.24, 0.10, 0.0))     # beside the hood at jaw height, camera side (was 0.42 m ahead, at the frame edge)


def impact_point():
    el, er, mo = face_pts()
    p = mo + IP_OFF
    p.z = max(layout.ground_z(p.x, p.y) + 0.03, mo.z - 0.02)
    return p


def s19_react(f):
    """Simo's reaction to the hit: anticipation, flinch away from the burst, overshoot and settle, a second harder
    snap on "jaw" (non-graphic)."""
    ant = ss(lin(f, 829, 832)) * (1 - ss(lin(f, 832, 834)))
    fl = ss(lin(f, 833, 835))
    fl = fl * (1.0 + 0.25 * math.sin(math.pi * lin(f, 835, 841))) * (1.0 - 0.4 * ss(lin(f, 838, 852)))
    sn = ss(lin(f, 853, 855)) * (1.0 - 0.3 * ss(lin(f, 857, 861)))
    roll = math.radians(-10.0) * fl + math.radians(14.0) * sn
    yaw = math.radians(8.0) * fl - math.radians(3.0) * sn
    pitch = math.radians(1.0) * ant + math.radians(-2.0) * sn
    return roll, yaw, pitch, fl, sn


@shot(793, 862)
def s19(f):
    set_ice(f)
    scope_rifle(False)
    roll_h, yaw_h, pitch_h, fl, sn = s19_react(f)
    # the rifle muzzle dips 4 deg on the flinch and slips 6 deg off the cheek on "jaw" (about the grip)
    M = BASE_RS
    rg = O['RIFLE_S_R_GRIP'].matrix_world.translation.copy()
    dip = math.radians(-4.0) * fl + math.radians(-6.0) * sn
    if dip:
        R = Matrix.Rotation(dip, 4, M.to_3x3() @ Vector((1, 0, 0)))
        RIFLE_S.matrix_world = Matrix.Translation(rg) @ R @ Matrix.Translation(-rg) @ M
    simo(head_low=0.0, head_roll=roll_h, head_yaw=yaw_h, head_pitch=pitch_h, chest_yaw=-6.0 - 4.0 * fl)
    jaw(0.05)
    frost(1.0)
    tgt, el = face_target()
    head = P.head(SIMO_RIG, 'head_07')
    ip = impact_point()
    sp = enemy_scope_pos()
    d = (ip - sp).normalized()
    # framing: side-on to the bullet's path from his right: hood at x 30-40 %, the burst at the centre, the
    # bullet crossing in from frame right
    mid = (head + ip) * 0.5
    side_pos = mid + Vector((1.0, -0.22, 0.14)).normalized() * 1.65
    side_look = head.lerp(ip, 0.62) + Vector((0.0, 0.0, 0.03))
    # dive back down from the S18 wide (8 f); position and aim on the SAME curve, then a 3 f settle
    u = sm(lin(f, 793, 801))
    q = 1.0 - (1.0 - u) ** 3
    hi_pos = Vector((0.0, 80.0, 0.0)) + S18_END * 560.0
    pos = hi_pos.lerp(side_pos, q) if f < 801 else side_pos
    pos = pos + Vector((0.0, 0.0, -0.010)) * math.sin(math.pi * lin(f, 801, 804))
    # creep in through the slow motion, and on after the hit (no dead hold before "jaw")
    pos = pos + (side_look - pos).normalized() * (0.06 * ss(lin(f, 801, 833)) + 0.03 * ss(lin(f, 836, 852)))
    roll = math.radians(8.0) * eout(lin(f, 853, 856), 2)
    pos = pos + shake(f, 833, 5, 0.006) + shake(f, 853, 7, 0.012)
    tgt_ = aim(pos, Vector((0.0, 80.0, 0.0)), side_look, q)
    lens = keys(f, [(793, 24), (801, 50), (832, 65)])
    lens += 3.0 * ss(lin(f, 833, 834)) * (1 - ss(lin(f, 835, 840)))          # lens punch on "shatters"
    k1, k2 = kick(f, 833, 8, 1.2), kick(f, 853, 8, 0.8, seed=2.0)
    cam(pos, tgt_, lens, roll=roll, fstop=5.6 if f >= 801 else None, focus=head, rot=(k1[0] + k2[0], k1[1] + k2[1]))
    # the bullet: 2.6x, nose in profile, slow motion over its last 0.45 m (in frame f806-831), a heat trail behind
    if 806 <= f < 833:
        dist = 0.45 * (1 - lin(f, 806, 833)) + 0.012
        O['BULLET_TIP'].hide_render = False
        b = O['BULLET']
        b.matrix_world = Matrix.Translation(ip - d * dist) @ d.to_track_quat('Y', 'Z').to_matrix().to_4x4() @ \
            Matrix.Rotation(f * 0.9, 4, 'Y') @ Matrix.Diagonal((2.6, 2.6, 2.6, 1.0))
        tr = O.get('BULLET_TRAIL')
        if tr is not None:
            tr.hide_render = False
            L = 0.35 * ss(lin(f, 806, 810))
            tr.matrix_world = Matrix.Translation(ip - d * (dist + 0.02)) @ (-d).to_track_quat('Y', 'Z').to_matrix().to_4x4() @ \
                Matrix.Diagonal((1.0, L, 1.0, 1.0))
    # impact: an ICE-AND-SNOW burst beside the hood (its own FX, not the muzzle flash: a different meaning needs a
    # different shape), 35-40 % of the frame, hanging 20-30 f; shards fly away from the lens; a 1 f cool flash
    if f >= 833:
        side = d.cross(Vector((0, 0, 1))).normalized()
        away = (ip - RIG.location)
        away.z = 0.0
        away = away.normalized()
        dirs = [Vector((0, 0, 1)), side + Vector((0, 0, 0.8)), -side + Vector((0, 0, 0.8)), -d + Vector((0, 0, 0.6)),
                away + Vector((0, 0, 0.5)), Vector((0, 0, 1)) - side * 0.3]
        for i, (ob, dv) in enumerate(zip(BURST, dirs)):
            puff(ob, f, 833 + i * 0.4, ip, dv.normalized(), v0=1.6 - 0.12 * i, r0=0.02, r1=0.11 + 0.02 * i,
                 life=44.0, dmax=5.0, rise=0.02, seed=11.0 + i)
        for i, sh in enumerate(SHARDS):
            a = (f - 833) / 30.0
            if a < 0.6:
                sh.hide_render = False
                ang = 2 * math.pi * i / max(len(SHARDS), 1)
                v = (away * 0.9 + side * math.cos(ang) * 0.8 + Vector((0, 0, 1.2 + 0.4 * math.sin(ang * 3)))) * (1.1 + 0.15 * (i % 3))
                sh.location = ip + v * a - Vector((0, 0, 4.9 * a * a))
                sh.rotation_euler = (a * 9 + i, a * 7 - i, a * 5)
        if f < 834:
            O['FLASH_LIGHT'].data.energy = 60.0
            O['FLASH_LIGHT'].matrix_world = Matrix.Translation(ip + Vector((0, 0, 0.05)))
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
    ceil = eye + Vector((0.48, 0.82, 1.85))        # POV tilted ~20 deg off the zenith: the enamel shade reads in profile
    cal = O['H_CAL_BOARD'].matrix_world.translation.copy()
    near_cal = cal + Vector((-0.04, -0.95, -0.06))
    cal_look = cal + Vector((0.0, 0.0, -0.07))      # page high in frame: the weekday line above the captions (y < 1180)
    # 1) POV on the ceiling as the lids open (post: lids + blur), 2) whip to the wall calendar (f880-890)
    w = sm(lin(f, 880, 890))
    pos = eye.lerp(near_cal, w) + Vector((0, 0, 0.12 * math.sin(math.pi * w)))
    look = aim(pos, ceil, cal_look, ss(lin(f, 879, 889)))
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
    # lids: a flutter that lands on "wake" (open 30 %, close, then open), warm backlit skin in post
    STATE['lids'] = keys(f, [(862, 0.0), (866, 0.0), (869, 0.30), (871, 0.03), (873, 0.03), (878, 1.0)])
    STATE['wake_blur'] = 1.0 - ss(lin(f, 868, 880))
    STATE['whitein'] = 1.0 - ss(lin(f, 862, 872))
    STATE['stat_date'] = lin(f, 913, 919)

# ================= driver =================
_SCOPE_MESHES = [o for o in O['RIFLE_SCOPE'].children_recursive if o.type == 'MESH'] if 'RIFLE_SCOPE' in O else []


def scope_rifle(show):
    """The spare scoped rifle lies beside him until he has switched to iron sights for good (hidden from S18 on:
    a scope next to the man who refused scopes contradicts the story)."""
    for o in _SCOPE_MESHES:
        if o.hide_render == show:
            o.hide_render = not show


ENEMY_RIG, ENEMY_ROOT, RIFLE_E = O['ENEMY_RIG'], O['ENEMY_ROOT'], O['RIFLE_E']
_EP = layout.ENEMY.copy()
_EP.z = layout.ground_z(_EP.x, _EP.y) + 0.17
_last_enemy = {}


def enemy(f=None, flinch=0.0):
    """The enemy's pose (b8 values) re-applied per frame: breathing and head sway in the shots that show him, a fixed
    pose everywhere else (deterministic whatever order the frames render in). Aiming eye (his right) open, the other
    eye squeezed 70 % shut."""
    br, sw = idle(f + 23.0) if f is not None else (0.0, 0.0)
    key = (round(br, 4), round(sw, 5), round(flinch, 4))
    if _last_enemy.get('k') == key:
        return
    simo_pose.pose(ENEMY_RIG, ENEMY_ROOT, RIFLE_E, facing=math.pi, base_loc=_EP, chest_yaw=-4.0, breathe=br,
                   head_yaw=sw)
    eyes(ENEMY_RIG, (0.0, 4.0), 0.0)
    if 'eyelid_l_017' in ENEMY_RIG.pose.bones:
        hm = ENEMY_RIG.pose.bones
        el, er = P.head(ENEMY_RIG, 'eye_l_011'), P.head(ENEMY_RIG, 'eye_r_013')
        P.turn(ENEMY_RIG, 'eyelid_l_017', (el - er).normalized(), math.radians(LID_SQUINT))
    jb = ENEMY_RIG.pose.bones.get('jaw_09')
    if jb:
        jb.scale = (1.06, 1.06, 1.06)          # heavier jaw: not Simo's face (rest() resets scale every pose)
    _last_enemy['k'] = key


LID_SQUINT = 22.0


def go(f):
    NOW[0] = f
    reset()
    sh = next((fn.__name__ for a, b, fn in SHOTS if a <= f < b), '')
    enemy(f if sh in ('s02', 's03', 's15', 's16', 's17') else None)
    for a, b, fn in SHOTS:
        if a <= f < b:
            fn(f)
            STATE['shot'] = fn.__name__
            break
    STATE['f'] = f
    return STATE
