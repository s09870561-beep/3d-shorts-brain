# LUCAS: whole reel as go(f). Loaded by s_load.py as module "sh"; a frame_change_pre handler calls go(frame).
# Fractional f is allowed (motion-blur subframes). Every per-shot property is reset in reset() first.
import bpy, math, sys
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler as E
lc = sys.modules["lc"]
D = bpy.data
FLOOR = -1.09                      # trench floor height near x = -1..2 (measured)
def ob(n): return D.objects[n]
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lin(f, a, b): return clamp((f - a) / (b - a)) if b != a else float(f >= b)
def ss(t): t = clamp(t); return t * t * (3 - 2 * t)
def sm(f, a, b): return ss(lin(f, a, b))
def eo(t, p=3): t = clamp(t); return 1 - (1 - t) ** p          # ease out
def ei(t, p=3): t = clamp(t); return t ** p                      # ease in
def lerp(a, b, t): return a + (b - a) * t
def vl(a, b, t): return V(a).lerp(V(b), t)

# ------------------------------------------------------------------ camera
def cam(loc, target, lens, roll=0., shake=0., f=0., dof=None, fstop=4., up=None):
    rig = ob("CAM_RIG_MASTER"); c = ob("CAM")
    loc = V(loc); target = V(target)
    if shake:
        s = shake
        # v2 2026-12-18: handheld sway at 2-5 Hz (was 9-20 Hz: inside the half-frame shutter the camera swung back and forth
        # and EEVEE motion blur printed 2-3 copies of every high-contrast detail -> "barcode" eyes on close-ups)
        loc = loc + V((math.sin(f * .54) * .6 + math.sin(f * 1.23) * .4, math.cos(f * .66) * .5, math.sin(f * .89) * .5)) * s * .01
        target = target + V((math.sin(f * .77), math.cos(f * .49), math.sin(f * 1.06))) * s * .012
    d = (target - loc).normalized()
    if up is not None:
        z = -d; x = V(up).cross(z).normalized(); y = z.cross(x)
        q = M((x, y, z)).transposed().to_quaternion()
    else: q = d.to_track_quat("-Z", "Y")
    if roll: q = Q(d, math.radians(roll)) @ q
    rig.rotation_mode = "QUATERNION"; rig.location = loc; rig.rotation_quaternion = q
    c.location = (0, 0, 0); c.rotation_euler = (0, 0, 0); c.data.lens = lens
    c.data.dof.use_dof = dof is not None
    if dof is not None: c.data.dof.focus_distance = dof; c.data.dof.aperture_fstop = fstop

# ------------------------------------------------------------------ props / fx helpers
def place(n, loc, rot=(0, 0, 0), scale=None, vis=True):
    o = ob(n); o.location = loc; o.rotation_mode = "XYZ"; o.rotation_euler = rot
    if scale is not None: o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    for x in [o] + list(o.children_recursive): x.hide_render = not vis; x.hide_viewport = not vis
def hide(n): place(n, (0, 0, -500), vis=False)

def ballistic(p0, p1, t, h):
    """point on an arc from p0 to p1 (t 0..1) with apex height h above the straight line"""
    p = vl(p0, p1, t); p.z += 4 * h * t * (1 - t); return p

def grenade_state(f):
    """Grenade A: thrown from the enemy side, over the parapet, lands at your feet on f31, small bounce.
    Grenade B bounces in on f38-44. Both sit until Jack takes them (S04 handles their final spots)."""
    A0, A1 = V((-0.95, 0.42, FLOOR + 1.25)), V((-0.60, 0.04, FLOOR + .03))
    if f <= 31:   pa = ballistic(A0, A1, ei(lin(f, -3, 31), 1.6), .12); ra = (f * .21, f * .13, f * .05)
    elif f <= 37: t = lin(f, 31, 37); pa = vl(A1, A1 + V((-.06, -.03, 0)), t); pa.z = A1.z + .05 * math.sin(math.pi * t); ra = (31 * .21 + 1.57 * t, 4.0, 1.5)
    else:         pa = A1 + V((-.06, -.03, 0)); ra = (31 * .21 + 1.57, 4.0, 1.5)
    B0, B1 = V((-0.80, 0.56, FLOOR + 1.44)), V((-0.46, -0.16, FLOOR + .03))     # hook v2: BOTH grenades in the air from frame 1 ("Two grenades")
    if f <= 41: pb = ballistic(B0, B1, ei(lin(f, -6, 41), 1.5), .14); rb = (f * .3 + .8, f * .1, .4)
    elif f <= 46: t = lin(f, 41, 46); pb = vl(B1, B1 + V((-.08, .02, 0)), t); pb.z = B1.z + .04 * math.sin(math.pi * t); rb = (41 * .3 + 1.57 * t, 4.1, .4)
    else: pb = B1 + V((-.08, .02, 0)); rb = (41 * .3 + 1.57, 4.1, .4)
    return pa, ra, pb, rb


# ------------------------------------------------------------------ fx buffers (written once per frame in go)
FXN = ("FX_SMOKE", "FX_DUST", "FX_DEBRIS", "FX_FRAG", "FX_FIRE")
FXB = {}
def fx_clear():
    for n in FXN: FXB[n] = []
    l = D.objects.get("FX_FLASH")
    if l: l.data.energy = 0
def fx(n, p, s, a=1., h=0., r=(0, 0, 0)): FXB[n].append((tuple(p), s, a, h, tuple(r)))
def fx_flush():
    for n in FXN:
        o = D.objects.get(n)
        if not o: continue
        me = o.data; pts = FXB[n]; k = len(pts)
        me.clear_geometry(); me.vertices.add(k)
        for a in ("scale", "alpha", "heat"):
            if a not in me.attributes: me.attributes.new(a, "FLOAT", "POINT")
        if "rot" not in me.attributes: me.attributes.new("rot", "FLOAT_VECTOR", "POINT")
        if k:
            me.vertices.foreach_set("co", [c for q in pts for c in q[0]])
            me.attributes["scale"].data.foreach_set("value", [q[1] for q in pts])
            me.attributes["alpha"].data.foreach_set("value", [q[2] for q in pts])
            me.attributes["heat"].data.foreach_set("value", [q[3] for q in pts])
            me.attributes["rot"].data.foreach_set("vector", [c for q in pts for c in q[4]])
        me.update()
        o.hide_render = o.hide_viewport = (k == 0)

def fuse_smoke(tip_at, f, f0, f1, life=26, seed=0, wind=V((.05, .02, 0)), thin=1.):
    """puffs emitted every frame from tip_at(e) for e in [f0, f1]; each rises, grows and fades"""
    rng = np.random.default_rng(seed)
    jit = rng.normal(0, 1, (4000, 3))
    for e in range(math.floor(max(f0, f - life)), math.floor(min(f, f1)) + 1):     # floor, not int(): int() rounds negatives up
        age = (f - e)
        if age < 0 or age > life: fx("FX_SMOKE", tip_at(e), 0., 0.); continue      # keep the instance count stable inside a blur shutter
        u = age / life; p0 = tip_at(e)
        j = V(jit[e % 4000]) * .004 * (1 + age * .3)
        p = p0 + V((0, 0, .045)) * age / 30 * 3 + wind * age / 30 + j
        fx("FX_SMOKE", p, (.006 + .05 * u ** .7) * thin, .55 * (1 - u) ** 1.5 * min(1, age / 2 + .3))

def burst(o, f0, f, n_deb=60, n_dust=14, power=1., seed=1, up=1., spread=1., dust_r=.35, life=40, floor=None, deb_s=1.):
    t = (f - f0) / 30.
    if math.floor(f) < f0 or math.floor(f) > f0 + life * 1.6: return     # frame-floor bounds: same particle count for every blur sub-step
    rng = np.random.default_rng(seed); g = 9.81
    fl = FLOOR if floor is None else floor
    for i in range(n_deb):
        a = rng.uniform(0, 2 * math.pi); el = rng.uniform(.35, 1.35) * up
        v = power * rng.uniform(.8, 3.2)
        vel = V((math.cos(a) * spread, math.sin(a) * spread, el)).normalized() * v
        p = V(o) + vel * t + V((0, 0, -g * t * t / 2))
        if p.z < fl: p.z = fl + .005
        sc = rng.uniform(.003, .014) * deb_s
        fx("FX_DEBRIS", p, sc, 1, 0, (i, i * .7, t * 9 * (i % 5)))
    for i in range(n_dust):
        a = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(.0, .3)
        u = clamp(t * 30 / life)
        d = V((math.cos(a), math.sin(a), 0)) * (r0 + .6 * power * eo(u, 3)) * spread
        p = V(o) + d + V((0, 0, .08 + .5 * power * eo(u, 2) * rng.uniform(.3, 1)))
        fx("FX_DUST", p, dust_r * (.4 + 1.2 * eo(u, 2)) * rng.uniform(.6, 1.2), .75 * (1 - u) ** 1.3)

# ------------------------------------------------------------------ poses
P = lc.P
SIT = P(LeftUpLeg=[("X", -75), ("Y", -10)], RightUpLeg=[("X", -75), ("Y", 10)], LeftLeg=[("X", 100)], RightLeg=[("X", 100)],
        LeftFoot=[("X", -25)], RightFoot=[("X", -25)], Spine=[("X", 10)], Spine1=[("X", 8)], Neck=[("X", -5)], Head=[("X", -8)],
        LeftArm=[("Y", 65), ("X", -40)], RightArm=[("Y", -65), ("X", -40)], LeftForeArm=[("Z", -60)], RightForeArm=[("Z", 60)])
SIT_H = V((0, 0, -185))
CROUCH = P(LeftUpLeg=[("X", -95), ("Y", -14)], RightUpLeg=[("X", -60), ("Y", 12)], LeftLeg=[("X", 125)], RightLeg=[("X", 110)],
           LeftFoot=[("X", -30)], RightFoot=[("X", -45)], Spine=[("X", 22)], Spine1=[("X", 10)], Neck=[("X", -15)], Head=[("X", -12)],
           LeftArm=[("Y", 60), ("X", -55)], RightArm=[("Y", -60), ("X", -35)], LeftForeArm=[("Z", -50)], RightForeArm=[("Z", 70)])
CROUCH_H = V((0, 0, -150))
DIVE = P(LeftUpLeg=[("X", 10)], RightUpLeg=[("X", 25)], LeftLeg=[("X", 25)], RightLeg=[("X", 60)], Spine=[("X", -8)], Neck=[("X", -25)], Head=[("X", -30)],
         LeftArm=[("Y", -10), ("X", -80)], RightArm=[("Y", 10), ("X", -80)], LeftForeArm=[("Z", -15)], RightForeArm=[("Z", 15)])
PRONE = P(LeftUpLeg=[("Y", -8)], RightUpLeg=[("Y", 10), ("X", -20)], RightLeg=[("X", 35)], Spine=[("X", -4)], Neck=[("X", -38)], Head=[("X", -25), ("Z", 30)],
          LeftArm=[("Y", -30), ("X", -55)], RightArm=[("Y", 40), ("X", -50)], LeftForeArm=[("Z", -70)], RightForeArm=[("Z", 60)])

def head_turn(pose, yaw, pitch=0):
    return lc.add(pose, P(Neck=[("Z", yaw * .4), ("X", pitch * .4)], Head=[("Z", yaw * .6), ("X", pitch * .6)]))
def breathe(pose, f, amt=1.):
    s = math.sin(f * .21) * amt
    return lc.add(pose, P(Spine1=[("X", 1.2 * s)], Spine2=[("X", 1.0 * s)], LeftShoulder=[("Y", -.8 * s)], RightShoulder=[("Y", .8 * s)]))

YOU_SIT = P(LeftUpLeg=[("X", -82), ("Y", -12)], RightUpLeg=[("X", -78), ("Y", 14)], LeftLeg=[("X", 22)], RightLeg=[("X", 35)],
            LeftFoot=[("X", 10)], RightFoot=[("X", 5)], Spine=[("X", 5)])
YOU_H = V((0, 0, -200))
# ------------------------------------------------------------------ cast positions (Iwo)
YOU_X, JACK_X, M2_X, M3_X = -1.15, 1.45, 0.55, 2.45
def iwo_cast(f, jack=None, you=True, scatter=0.):
    """jack: (loc, yaw, pose, hips, pitch, roll) override; others sit."""
    s = breathe(SIT, f)
    lc.set_char(ob("YOU_ROOT"), (YOU_X - .1, .02, FLOOR), 90, breathe(YOU_SIT, f), YOU_H, visible=you)
    if you:
        for o in ob("YOU_ROOT").children_recursive:
            if o.type == "MESH" and not any(k in o.name for k in ("trousers", "boots")): o.hide_render = o.hide_viewport = True
    m2p = head_turn(breathe(SIT, f + 13), 30 * sm(f, 36, 44), 20 * sm(f, 36, 44))
    if scatter <= 0:
        lc.set_char(ob("M2_ROOT"), (M2_X, -.22, FLOOR), -80, m2p, SIT_H)
        lc.set_char(ob("M3_ROOT"), (M3_X, .05, FLOOR), -100, breathe(SIT, f + 27), SIT_H)
    else:                                                  # scramble back and cower (crouch, head down)
        for rn, p0, y0, hold, ofs, sp in (("M2_ROOT", V((M2_X, -.22, FLOOR)), -80, V((1.30, .02, FLOOR)), 0, m2p),
                                         ("M3_ROOT", V((M3_X, .05, FLOOR)), -100, V((2.25, -.06, FLOOR)), 30, breathe(SIT, f + 27))):
            pc, hc = lc.mixamo("Crouching_Idle", 1 + (f + ofs) % 75); pc = head_turn(pc, 0, 25)
            k = ss(scatter)
            lc.set_char(ob(rn), p0.lerp(hold, k), lerp(y0, -95, k), lc.mix(sp, pc, k), SIT_H.lerp(hc, k))
    if jack:
        loc, yaw, pose, hips, pitch, roll = jack
        lc.set_char(ob("JACK_ROOT"), loc, yaw, pose, hips, pitch_deg=pitch, roll_deg=roll)

# ------------------------------------------------------------------ shots
SHOTS = []
def shot(a, b, st="iwo"):
    def d(fn): SHOTS.append((a, b, fn, st)); return fn
    return d
SET_OBJS = {}
def sets(active):
    if not SET_OBJS:
        SET_OBJS["iwo"] = [o.name for o in D.collections["01_Terrain"].all_objects]
        SET_OBJS["dz"] = [o.name for c in ("DZ", "C130") for o in D.collections[c].all_objects
                          if o.name not in ("DOOR_CUT", "TMP_CAM1", "TMP_CAM2") and not o.name.startswith("Object_5")]
        SET_OBJS["lawn"] = [o.name for o in D.collections["LAWN"].all_objects] if D.collections.get("LAWN") else []
    for k, names in SET_OBJS.items():
        v = (k == active) or (k == "iwo" and active == "iwo+dz") or (k == "dz" and active == "iwo+dz")
        for n in names:
            o = D.objects.get(n)
            if o and o.hide_render == v: o.hide_render = o.hide_viewport = not v
def cloud(fade):
    c = D.objects.get("CLOUD_CARD")
    if not c: return
    c["fade"] = fade; v = fade > .001
    if c.hide_render == v: c.hide_render = c.hide_viewport = not v

GS = 1.35
def grenades(f, smoke_a=(-30, 9999), smoke_b=(-30, 9999), puffs=True):
    pa, ra, pb, rb = grenade_state(f)
    place("GRENADE_A", pa, ra, GS)
    if pb is not None: place("GRENADE_B", pb, rb, GS)
    tipa = lambda e: grenade_state(e)[0] + V((0, 0, .045))
    fuse_smoke(tipa, f, smoke_a[0], smoke_a[1], seed=3, thin=.7)
    tipb = lambda e: grenade_state(e)[2] + V((0, 0, .045))
    fuse_smoke(tipb, f, smoke_b[0], smoke_b[1], seed=5, thin=.7)
    if puffs:
        burst(grenade_state(31)[0], 31, f, n_deb=14, n_dust=6, power=.35, seed=11, dust_r=.10, life=30)
        burst(grenade_state(41)[2], 41, f, n_deb=10, n_dust=5, power=.3, seed=12, dust_r=.09, life=30)
    return pa, ra, pb, rb

# lighting pass 2026-12-18: 3/4 key (KEY_SUN rot 30/0/-58 in lucas.blend) +25 %, rim 2.6x so soldiers separate from the trench walls
KEY_E, RIM_E = 5.25, 2.35

def reset():
    xray(False); LOUT["k"] = 0.
    if D.objects.get("XRAY_SCAN"): hide("XRAY_SCAN")
    ob("KEY_SUN").data.energy = KEY_E; ob("RIM_SUN").data.energy = RIM_E
    for n in ("GRENADE_A", "GRENADE_B", "MEDAL", "CHUTE_MAIN", "CHUTE_RES", "GARAND", "CHUTE_LINES", "PACK_MAIN", "PACK_RES"): hide(n)
    cloud(0.)
    if D.objects.get("TRUMAN_ROOT"): place("TRUMAN_ROOT", (0, 0, -500), vis=False)

@shot(1, 48)
def s01(f):
    pa, ra, pb, rb = grenades(f)
    iwo_cast(f, ((JACK_X, -.05, FLOOR), -95, breathe(CROUCH, f), CROUCH_H, 0, 0))
    eye = V((YOU_X + .08, .02, FLOOR + .86))
    t = sm(f, 14, 33)
    look_dn = V((YOU_X + .55, -.07, FLOOR + .04))
    tgt = vl(pa + V((0.02, 0, .02)), look_dn, sm(f, 26, 40))     # ride the grenade all the way down
    kick = math.exp(-max(0, f - 31) * .35) * (f >= 31) * 1.6
    push = sm(f, 31, 48)
    loc = eye + V((.16 * push, -.02 * push, -.20 * push - .03 * kick))           # duck in toward the two grenades at your boots
    tgt = vl((pa + pb) / 2 + V((0, 0, .01)), tgt, ss(lin(f, 1, 16)))           # frame 1: aim between the two grenades
    lens = lerp(lerp(52, 24, ss(lin(f, 1, 24))), 46, push)                       # frame 1 tight on both, widen to your feet, push in
    cam(loc, tgt, lens, roll=-4 + 3 * t, shake=.6 + kick * 2, f=f)

@shot(49, 109)
def s02(f):
    pa, ra, pb, rb = grenades(f)
    snap = eo(lin(f, 58, 64))                            # Jack's head snaps to the grenades ...
    up_ = ss(lin(f, 70, 80)) * (1 - ss(lin(f, 98, 106)))  # ... looks up straight at us on "seventeen-year-old" ...
    jp = head_turn(breathe(CROUCH, f), lerp(-25 * snap, -6, up_), lerp(28 * snap, -12, up_))   # ... then back down to the grenades and dives
    jp = lc.add(jp, P(Spine=[("X", 8 * snap)]))
    iwo_cast(f, ((JACK_X, -.05, FLOOR), -95, jp, CROUCH_H, 0, 0))
    loc, tgt, lens, roll = s02_cam(f)
    cam(loc, tgt, lens, roll=roll, shake=.5, f=f)

def s02_cam(f):
    eye = V((YOU_X + .08, .02, FLOOR + .86))
    w = ss(lin(f, 48, 58))                               # whip from the grenades to Jack
    face = V((JACK_X, -.05, FLOOR + .74))
    tgt = vl(V((YOU_X + .55, -.07, FLOOR + .04)), face, w)
    push = sm(f, 57, 109)
    e0 = eye + V((.16, -.02, -.20))                    # = S01's last camera
    loc = vl(e0, eye + (face - eye) * .42 + V((0, .24, .02)), push)       # push toward him at his eye line, past M2's shoulder (face under the helmet must read on "seventeen")
    lens = 46 - 16 * ss(lin(f, 48, 57)) + 15 * push
    return loc, tgt, lens, -1 - 2 * w * (1 - push)

@shot(110, 145)
def s03(f):
    """Dive over M2 onto the grenades, camera low at the grenades' end, he flies toward the lens."""
    pa, ra, pb, rb = grenades(f)
    take, land = 113, 128
    g = V((-0.60, -.06, FLOOR))
    if f < take:
        t = lin(f, 106, take)
        pose = lc.mix(head_turn(CROUCH, -25, 28), lc.add(CROUCH, P(Spine=[("X", 25)], LeftLeg=[("X", 15)], RightLeg=[("X", 15)])), t)
        jack = ((JACK_X, -.05, FLOOR), -95, pose, CROUCH_H + V((0, 0, -15 * t)), 0, 0)
    elif f < land:
        t = lin(f, take, land)
        p = ballistic(V((JACK_X, -.05, FLOOR + .1)), g + V((1.25, 0, .14)), t, .75)   # root (feet) path, world
        pitch = lerp(35, 88, eo(t, 2))
        pose = lc.mix(DIVE, PRONE, ei(t, 3))
        jack = ((p.x, p.y, p.z), -95, pose, V((0, 0, 0)), pitch, 0)
    else:
        t = eo(lin(f, land, land + 5)); bounce = .03 * math.sin(math.pi * lin(f, land, land + 6))
        jack = ((g.x + 1.25, -.05, FLOOR + .14 + bounce), -95, lc.mix(DIVE, PRONE, 1), V(), 88 + 2 * t, 0)
    iwo_cast(f, jack, you=False, scatter=lin(f, 124, 140))
    # camera: low behind the grenades looking back up the trench at him
    kick = math.exp(-max(0, f - land) * .4) * (f >= land) * 2.2
    loc = V((-2.45 - .2 * sm(f, 110, 128), .08, FLOOR + .45))
    tgt = V((lerp(1.0, .1, sm(f, 110, 128)), -.05, FLOOR + lerp(.75, .25, sm(f, 112, 128))))
    lens = lerp(42, 30, sm(f, 112, 126))
    l2, t2, n2, r2 = s02_cam(109)                        # whip-dolly from the push on Jack down to the low spot past the grenades
    k = ss(lin(f, 109, 120))
    loc = vl(l2, loc, k); tgt = vl(t2, tgt, ss(lin(f, 109, 116))); lens = lerp(n2, lens, k)
    cam(loc, tgt, lens, roll=lerp(r2, 2, k), shake=.5 + kick * 2.5, f=f)


def ty(x): t = (x / 4.2) % 1.0; return .35 * (abs(t - .5) * 4 - 1)     # trench centreline (b2_iwo)
G_A = V((-0.66, 0.01, FLOOR + .03)); G_B = V((-0.54, -0.14, FLOOR + .03))     # resting spots (grenade_state end)
JR = V((-0.60 + 1.25, -.05, FLOOR + .14))                                     # Jack's root after the dive
UNDER = V((-0.62, -.03, FLOOR + .04))                                        # under his chest

def garand_between(butt, hand, along=.30, roll=0.):
    """rifle with its butt plate on `butt`, stock passing through `hand` (grip `along` m from the butt)"""
    d = (V(hand) - V(butt)).normalized()
    q = d.to_track_quat("Y", "Z")
    if roll: q = Q(d, roll) @ q
    o = ob("GARAND"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
    o.location = V(butt) + d * .553
    for x in [o] + list(o.children_recursive): x.hide_render = x.hide_viewport = False

def jack_pitch4(f):
    return 90 - 7 * eo(lin(f, 146, 154), 2) + 7 * ei(lin(f, 240, 249), 2) - 1.5 * math.sin(math.pi * lin(f, 249, 254))

JW = {}; LOUT = {"k": 0.}
def jwp(bone, y=0.):                                         # world point on Jack's last posed bone (y = along the bone, armature units)
    return JW["m"] @ JW["P"][bone] @ V((0, y, 0))
SLUMP = P(Neck=[("X", 40)], Head=[("X", 18), ("Z", -75)], LeftHand=[("X", 10)])
def face_frame():
    """(mouth point, face direction) of Jack's last pose"""
    rig = lc.rig_of(ob("JACK_ROOT")); Rm = (JW["P"]["Head"] @ rig.data.bones["Head"].matrix_local.inverted()).to_3x3()
    fd = (JW["m"].to_3x3() @ Rm @ V((0, -1, 0))).normalized()
    return jwp("Head", 4) + fd * .085, fd
def face_cam():
    m, fd = face_frame(); h = V((fd.x, fd.y, 0)).normalized()
    c = m + h * .27 + V((-.04, 0, .31)); return c, m
HEAD_UP = V((-.92, .07, .39))
def jack_s04(f, lift=V(), extra=None, fe=None):
    """fe: frame for everything but the fx. returns (pose, pitch, A position, B position, right hand, left hand, rifle butt or None)"""
    root = ob("JACK_ROOT"); pit = jack_pitch4(f)
    base = lc.add(PRONE, P(Neck=[("X", -10)], Head=[("Z", -12)]))
    pa = G_A.copy(); pb = G_B.copy()
    # right arm: rifle ram keys (solved once at pitch 83)
    up = lc.reach(root, base, "Right", G_A + V((.02, .24, .46)), JR, -95, 83, key="r_up")
    dn = lc.reach(root, base, "Right", G_A + V((.04, .17, .30)), JR, -95, 83, key="r_dn")
    rest_r = lc.reach(root, base, "Right", G_A + V((.10, .26, .14)), JR, -95, 89, key="r_rest")
    # strokes: lift f148-157, slam 158-161, lift 164-172, slam 175-178, press until 238, let go 238-246
    def stroke(f):
        if f < 148: return 0.
        if f < 158: return ss(lin(f, 148, 157)) * .9
        if f < 162: return .9 * (1 - ei(lin(f, 158, 161), 2))
        if f < 175: return ss(lin(f, 163, 172)) * .65
        if f < 179: return .65 * (1 - ei(lin(f, 175, 178), 2))
        return 0.
    k = stroke(f)
    pr = lc.mix(dn, up, k)
    sink = .045 * eo(lin(f, 158, 162)) + .03 * eo(lin(f, 175, 179))
    pa.z -= sink
    if f >= 238: pr = lc.mix(pr, rest_r, ss(lin(f, 238, 246)))
    # left arm: reach f200-219, grab f219, pull under the chest f221-244
    lrest = lc.reach(root, base, "Left", G_B + V((.12, -.20, .02)), JR, -95, 83, key="l_rest")
    lgrab = lc.reach(root, base, "Left", G_B + V((0, -.03, .05)), JR, -95, 83, key="l_grab")
    lpull = lc.reach(root, base, "Left", UNDER + V((.02, -.05, .05)), JR, -95, 86, key="l_pull")
    pl = lc.mix(lrest, lgrab, ss(lin(f, 200, 219)))
    if f >= 221: pl = lc.mix(lgrab, lpull, ss(lin(f, 221, 244)))
    if LOUT["k"] > 0:
        lout = lc.reach(root, base, "Left", UNDER + V((.13, -.12, .03)), JR, -95, 89, key="l_out")
        pl = lc.mix(pl, lout, LOUT["k"])
    pose = dict(base)
    for kk in ("RightArm", "RightForeArm"): pose[kk] = pr[kk]
    for kk in ("LeftArm", "LeftForeArm"): pose[kk] = pl[kk]
    # fingers curl around the grip / grenade
    curl = P(**{f"{sd}Hand{n}{i}": [("Y", (-1 if sd == "Right" else 1) * 55)] for sd in ("Right", "Left") for n in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2)})
    pose = lc.add(pose, {k: v for k, v in curl.items() if k.startswith("Right") or f >= 214})
    if extra: pose = lc.add(pose, extra)
    jr = JR + V(lift)
    Pm = lc.set_char(root, jr, -95, pose, V(), pitch_deg=pit)
    JW["m"] = lc.root_mat(jr, -95, pit) @ lc.rel(root); JW["P"] = Pm
    rh = lc.hand_world(root, Pm, "Right", jr, -95, pit); lh = lc.hand_world(root, Pm, "Left", jr, -95, pit)
    if f >= 219: pb = lh + V((0, 0, -.015 + .045 * LOUT["k"]))
    butt = pa + V((0, 0, .035 * GS)) + V((0, 0, .17)) * k
    return pit, pa, pb, rh, lh, butt

@shot(146, 252)
def s04(f):
    iwo_cast(f, None, you=False, scatter=1)
    pit, pa, pb, rh, lh, butt = jack_s04(f)
    place("GRENADE_A", pa, (31 * .21 + 1.57, 4.0, 1.5), GS)
    rb = (41 * .3 + 1.57, 4.1, .4)
    if f >= 219: rb = (41 * .3 + 1.57 + .8 * lin(f, 219, 244), 4.1, .4 + 1.2 * lin(f, 219, 244))
    place("GRENADE_B", pb, rb, GS)
    if f < 246: garand_between(butt, rh)
    else:                                                     # rifle falls aside when he drops
        t = ei(lin(f, 246, 252), 2)
        b2 = vl(butt, G_A + V((.15, .30, .02)), t); h2 = vl(rh, G_A + V((.55, .38, .03)), t)
        garand_between(b2, h2)
    # fuse smoke: both fuses burn the whole shot; B's smoke curls through his fingers after the grab
    fuse_smoke(lambda e: pa + V((0, 0, .06)), f, 120, 286, seed=3, thin=.9)
    fuse_smoke(lambda e: (pb if e >= f - 1 else pb) + V((0, 0, .06)), f, 120, 398, seed=5, thin=.9)
    burst(G_A, 160, f, n_deb=26, n_dust=8, power=.5, seed=21, dust_r=.08, life=30)
    burst(G_A, 177, f, n_deb=18, n_dust=6, power=.4, seed=22, dust_r=.07, life=28)
    burst(UNDER + V((-.25, 0, 0)), 249, f, n_deb=6, n_dust=12, power=.45, seed=23, dust_r=.12, life=34)
    # camera: dolly in from the S03 spot to an ash-level macro on the rifle (front-right), rack to the left hand, end low
    c0 = V((-2.65, .08, FLOOR + .45)); t0 = V((.1, -.05, FLOOR + .25))
    c1 = V((-1.62, ty(-1.62) + .14, FLOOR + .30)); t1 = G_A + V((.06, .10, .20))
    c2 = V((-1.36, ty(-1.36) - .11, FLOOR + .10)); t2 = G_B + V((.02, -.02, .05))
    c3 = V((-1.30, ty(-1.30) - .08, FLOOR + .08)); t3 = UNDER + V((.05, 0, .08))
    a = sm(f, 146, 162); b = sm(f, 192, 214); c = sm(f, 226, 250)
    loc = vl(vl(vl(c0, c1, a), c2, b), c3, c); tgt = vl(vl(vl(t0, t1, a), t2, b), t3, c)
    loc = loc + V((.08, 0, 0)) * sm(f, 162, 190)            # creep in during the ram
    kick = sum(math.exp(-max(0, f - k0) * .45) * (f >= k0) for k0 in (159, 176, 249)) * 1.4
    lens = lerp(30, 35, a) + 5 * b
    cam(loc, tgt, lens, roll=1.5, shake=.45 + kick * 1.5, f=f, dof=(tgt - loc).length, fstop=2.8)

# friends: M2 / M3 cower, then run off up the trench (+X)
M2_HOLD, M3_HOLD = V((1.30, .02, FLOOR)), V((2.25, -.06, FLOOR))
def run_char(rn, f, hold, f_up, f_run, speed=3.3, cower_ofs=0):
    root = ob(rn)
    pc, hc = lc.mixamo("Crouching_Idle", 1 + (f + cower_ofs) % 75)
    pc = head_turn(pc, 0, 25)
    if f < f_up:
        lc.set_char(root, hold, -95, pc, hc); return
    pr, hr = lc.mixamo("Running", 1 + (f - f_run) * 1.0)
    hr = V((0, 0, hr.z))
    t = ss(lin(f, f_up, f_run))
    x = hold.x + (speed * max(0, f - f_run) / 30) * min(1, max(0, f - f_run) / 12 + .3)
    y = ty(x) * .8 + (hold.y - ty(hold.x) * .8)
    yaw = lerp(-95, 90 + math.degrees(math.atan(.33 * .8)) * (1 if ((x / 4.2) % 1) > .5 else -1), t)
    pose = lc.mix(pc, pr, t); hips = hc.lerp(hr, t)
    lc.set_char(root, (x, y, FLOOR), yaw, pose, hips)

def blast_fx(f, fb=287):
    c = UNDER + V((0, 0, .03))
    if fb - 1 <= f <= fb + 12:
        l = ob("FX_FLASH"); l.location = c + V((0, 0, .05)); l.data.energy = 3500 * math.exp(-max(0, f - fb) * .55) * (f >= fb)
        l.data.color = (1, .62, .3); l.data.shadow_soft_size = .2
        l.hide_render = l.hide_viewport = False
    t = f - fb
    if 0 <= t < 8:                                       # fire tongues escaping from under his body, sideways (alpha 0 past t=7)
        rng = np.random.default_rng(31)
        for i in range(70):
            a = rng.uniform(0, 2 * math.pi); v = rng.uniform(.8, 2.6)
            d = V((math.cos(a) * .7, math.sin(a), rng.uniform(.05, .5))).normalized()
            p = c + d * v * (t + .5) / 30 * 2.2
            k7 = max(0., 1 - t / 7); fx("FX_FIRE", p, rng.uniform(.04, .09) * (1 + t * .25) * (k7 > 0), k7 ** 1.5, k7)
    burst(c, fb, f, n_deb=140, n_dust=36, power=1.7, seed=33, up=1.6, spread=1.2, dust_r=.30, life=110, deb_s=.5)
    burst(c + V((.3, .1, 0)), fb + 2, f, n_deb=0, n_dust=16, power=1.1, seed=34, up=1., spread=1.6, dust_r=.42, life=130)
    if f >= fb + 8:                                      # ash rain drifting down
        rng = np.random.default_rng(35)
        for i in range(160):
            p0 = c + V((rng.uniform(-1.5, 1.8), rng.uniform(-.6, .6), rng.uniform(.4, 2.6)))
            fall = (f - fb - 8) / 30 * rng.uniform(.15, .45)
            p = p0 - V((0, 0, fall)) + V((math.sin(f * .07 + i) * .03, 0, 0))
            sz = rng.uniform(.006, .016); fx("FX_DUST", p, sz * (p.z > FLOOR), .8 * clamp((f - fb - 8) / 10))

@shot(253, 350)
def s05(f):
    iwo_cast(f, None, you=False, scatter=1)
    run_char("M2_ROOT", f, M2_HOLD, 316, 326, 3.4)
    run_char("M3_ROOT", f, M3_HOLD, 310, 320, 3.6, 30)
    fb = 287; t = f - fb
    lift = .20 * math.sin(math.pi * clamp(t / 7)) if 0 <= t <= 7 else 0
    lift += .03 * math.sin(math.pi * clamp((t - 7) / 4)) if 7 < t <= 11 else 0
    flail = P(LeftForeArm=[("Z", -25 * math.sin(math.pi * clamp(t / 9)))], RightForeArm=[("Z", 30 * math.sin(math.pi * clamp(t / 9)))],
              Neck=[("X", 18 * math.sin(math.pi * clamp(t / 8)))], LeftLeg=[("X", 25 * math.sin(math.pi * clamp((t - 1) / 9)))]) if t >= 0 else None
    if t >= 0: flail = lc.add(lc.mix({}, SLUMP, ss(lin(f, fb + 3, fb + 14))), flail)
    LOUT["k"] = eo(lin(f, fb + 1, fb + 6), 2)
    pit, pa, pb, rh, lh, butt = jack_s04(252, V((0, 0, lift)), flail)
    if f < fb: place("GRENADE_B", pb, (41 * .3 + 2.37, 4.1, 1.6), GS)      # A is under him and gone after the blast
    b2 = G_A + V((.15, .30, .02)) + V((0, .05, .1 * math.sin(math.pi * clamp(t / 10)))) * (t >= 0); h2 = G_A + V((.55, .38, .03))
    garand_between(b2, h2)
    if f < fb: fuse_smoke(lambda e: UNDER + V((-.05, .32, .02)), f, 230, fb, seed=7, thin=.8)   # smoke leaking out from under him
    blast_fx(f, fb)
    # camera: creep low (hold breath), hit, then crane up and back over the trench
    c3 = V((-1.30, ty(-1.30) - .08, FLOOR + .08)); t3 = UNDER + V((.05, 0, .08))
    c4 = V((-2.10, ty(-2.10) + .04, FLOOR + .24)); t4 = V((-.25, -.02, FLOOR + .16))
    c5 = V((-2.55, ty(-2.55) + .05, FLOOR + 2.35)); t5 = V((1.2, 0, FLOOR + .1))
    creep = sm(f, 253, 283); up = sm(f, 296, 345)
    loc = vl(vl(c3, c4, creep), c5, up); tgt = vl(vl(t3, t4, creep), t5, up)
    hit = math.exp(-max(0, t) * .16) * (t >= 0)
    lens = lerp(lerp(40, 30, creep), 26, up)
    cam(loc, tgt, lens, roll=1.5 * (1 - up) - 2 * up, shake=.4 + hit * 9, f=f, dof=(tgt - loc).length if f < fb else None, fstop=4, up=V((0, 0, 1)))

def jack_down(f):
    """Jack lying in the ash after the blast (S06/S07), small breath"""
    br = P(Spine1=[("X", 1.5 * math.sin(f * .19))], Spine2=[("X", 1.2 * math.sin(f * .19))]) if f >= 432 else {}
    LOUT["k"] = 1.
    return jack_s04(252, V(), lc.add(SLUMP, br))

@shot(351, 456)
def s06(f):
    iwo_cast(f, None, you=False, scatter=1)
    for rn in ("M2_ROOT", "M3_ROOT"): place(rn, (0, 0, -500), vis=False)     # they've gone
    pit, pa, pb, rh, lh, butt = jack_down(f)
    place("GRENADE_B", pb, (41 * .3 + 2.37, 4.1, 1.6), GS)
    garand_between(G_A + V((.15, .35, .02)), G_A + V((.55, .40, .03)))
    # B's fuse: thick, thinner, last curl, dies on f399
    thin = lerp(.9, .35, lin(f, 351, 399))
    fuse_smoke(lambda e: pb + V((0, 0, .06)), f, 330, 399, seed=5, thin=thin, life=30)
    # ash hanging in the light, slowly settling
    rng = np.random.default_rng(41)
    for i in range(90):
        p0 = V((rng.uniform(-1.6, .6), rng.uniform(-.4, .4), rng.uniform(.05, 1.2)))
        p = V((p0.x + .02 * math.sin(f * .05 + i), p0.y, p0.z - (f - 351) / 30 * .06)) + V((0, 0, FLOOR))
        sz = rng.uniform(.004, .01); fx("FX_DUST", p, sz * (p.z > FLOOR), .7)
    cfc, mouth = face_cam()
    if f >= 434:                                          # breath stirs the ash by his lips
        rng = np.random.default_rng(43); tt = (f - 434) / 30
        for i in range(22):
            d = V((rng.uniform(-1, -.2), rng.uniform(-.6, .6), rng.uniform(.1, .6))).normalized()
            p = mouth + d * (.03 + .10 * eo(clamp(tt / .8), 2)) * rng.uniform(.5, 1.2)
            p.z = max(p.z, FLOOR + .004)
            fx("FX_DUST", p, rng.uniform(.002, .005), (1 - clamp(tt / 1.0)) * .9)
    # camera: swoop down from the crane to a steep top view of the hand + grenade, then slide to his face
    c5 = V((-2.55, ty(-2.55) + .05, FLOOR + 2.35)); t5 = V((1.2, 0, FLOOR + .1))
    ch = pb + V((-.06, .02, .0)); ch.z = FLOOR + .88; th = pb + V((-.04, .02, .03))     # straight above the flung-out hand, head at the top of frame
    tf = mouth + V((.0, 0, .02))
    a = ss(lin(f, 350, 376)); b = sm(f, 404, 430)
    loc = vl(vl(c5, ch, a), cfc, b) + V((0, 0, .30)) * math.sin(math.pi * a) * (1 - b) + V((0, 0, -.06)) * sm(f, 374, 404); tgt = vl(vl(t5, th, a), tf, b)
    lens = lerp(26, 50, a) - 8 * b
    ph = math.pi * a                                      # the image turns by yawing the heading through +Y, never through the view axis
    upv = (V((0, 0, 1)) * (1 - a) + V((math.cos(ph), math.sin(ph), .3)) * a).normalized()
    cam(loc, tgt, lens, shake=.3 + .8 * (1 - a), f=f, dof=(tgt - loc).length, fstop=2.8, up=upv)

CF_FACE = V((-1.25, 0.0, FLOOR + .22))
FRAG_N = 200
def frag_points():
    """200 fragment spots spread along his limbs/torso (bone segments + radial offsets), deterministic"""
    rng = np.random.default_rng(51)
    segs = [("LeftUpLeg", .07, 22), ("RightUpLeg", .07, 22), ("LeftLeg", .05, 14), ("RightLeg", .05, 14),
            ("LeftArm", .045, 20), ("RightArm", .045, 20), ("LeftForeArm", .04, 16), ("RightForeArm", .04, 16),
            ("Spine", .12, 16), ("Spine1", .12, 14), ("Spine2", .12, 14), ("Hips", .11, 8), ("Neck", .04, 2), ("Head", .07, 2)]
    out = []
    rig = lc.rig_of(ob("JACK_ROOT"))
    for bn, r, n in segs:
        L = rig.data.bones[bn].length
        for i in range(n):
            u = rng.uniform(.05, .95); a = rng.uniform(0, 2 * math.pi); rr = r * rng.uniform(.2, .8) / .0043
            out.append((bn, V((math.cos(a) * rr, L * u, math.sin(a) * rr))))
    order = rng.permutation(len(out))
    return [out[i] for i in order][:FRAG_N]
_FR = []
def frag_count(f): return int(round(FRAG_N * ei(lin(f, 478, 499), 1.5)))

def xray(on):
    m = D.materials.get("M_XRAY")
    for o in ob("JACK_ROOT").children_recursive:
        if o.type != "MESH": continue
        for sl in o.material_slots:
            if on: sl.link = "OBJECT"; sl.material = m
            else: sl.link = "DATA"

@shot(457, 566)
def s07(f):
    iwo_cast(f, None, you=False, scatter=1)
    for rn in ("M2_ROOT", "M3_ROOT"): place(rn, (0, 0, -500), vis=False)
    pit, pa, pb, rh, lh, butt = jack_down(f)
    place("GRENADE_B", pb, (41 * .3 + 2.37, 4.1, 1.6), GS)
    garand_between(G_A + V((.15, .35, .02)), G_A + V((.55, .40, .03)))
    scan = lin(f, 470, 482)                                # blue scan line sweeps head -> feet, then the body is X-ray
    if 470 <= f <= 483:
        sx = lerp(-1.05, .75, scan)
        place("XRAY_SCAN", (sx, -.04, FLOOR + .15), (0, 0, 0), None, vis=True)
    xray(f >= 476)
    if not _FR: _FR.extend(frag_points())
    n = frag_count(math.floor(f))                        # whole-frame count: stable through the blur shutter
    for i, (bn, ofs) in enumerate(_FR[:n]):
        p = jwp(bn) if False else JW["m"] @ JW["P"][bn] @ ofs
        born = 478 + 21 * ((i + 1) / FRAG_N) ** (1 / 1.5)
        pop = clamp((f - born) / 3)
        fx("FX_FRAG", p, (.006 + .006 * math.exp(-max(0, f - born) * .3)) * (.6 + .8 * ((i * 7919) % 13) / 13), 1, .7 + .3 * pop, (i, i * 1.3, i * .7))
    # world dims while he is X-ray
    dim = sm(f, 470, 480)
    ob("KEY_SUN").data.energy = KEY_E * (1 - .65 * dim); ob("RIM_SUN").data.energy = RIM_E * (1 - .4 * dim)
    # camera: from his face, rise to a top-down view of the whole body (head at the top of frame)
    cfc, tf = face_cam(); cfc = cfc + V((0, 0, -.06)); tf = tf + V((0, 0, .02))
    top = V((-.12, .02, FLOOR + 2.05)); tt = V((-.10, .02, FLOOR))
    a = sm(f, 457, 500)
    loc = vl(cfc, top, a) + V((0, 0, .25)) * sm(f, 500, 566); tgt = vl(tf, tt, a)
    upv = vl(V((-1, 0, .3)), V((-1, -.08, 0)), sm(f, 462, 498)).normalized()
    cam(loc, tgt, lerp(42, 35, a), shake=.25, f=f, up=upv)

# ================================================================== 1961: plane, fall, landing (set "dz")
OX, ALT = 6000., 380.     # was 30000: float precision at 30 km (2026-12-18)
LZ = V((OX - 3., -120., 0.))
def PY(f): return -25. - 2. * (f - 640)                     # plane flies -Y at 60 m/s
def PL(f): return V((OX, PY(f), ALT))
def place_plane(f):
    o = ob("C130_SRC"); o.location = PL(f); o.rotation_euler = (0, .0, 0)
DOOR_SILL = V((-1.95, 6.05, 2.55))                          # plane-local, floor level at the door
def jset(loc, yaw, pose, hips=V(), pitch=0, roll=0, visible=True):
    root = ob("JACK_ROOT")
    Pm = lc.set_char(root, loc, yaw, pose, hips, visible=visible, pitch_deg=pitch, roll_deg=roll)
    JW["m"] = lc.root_mat(loc, yaw, pitch, roll) @ lc.rel(root); JW["P"] = Pm
    return Pm
def body_frame(bone):
    rig = lc.rig_of(ob("JACK_ROOT")); Rm = (JW["P"][bone] @ rig.data.bones[bone].matrix_local.inverted()).to_3x3()
    W = JW["m"].to_quaternion().to_matrix() @ Rm
    return (W @ V((-1, 0, 0))).normalized(), (W @ V((0, -1, 0))).normalized(), (W @ V((0, 0, 1))).normalized()   # right, fwd, up
def attach(n, p, right, depth, up):
    o = ob(n); o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = M((right, depth, up)).transposed().to_quaternion(); o.location = p
    for x in [o] + list(o.children_recursive): x.hide_render = x.hide_viewport = False
def packs(res_open=0.):
    r, fw, u = body_frame("Spine1")
    attach("PACK_MAIN", jwp("Spine1", 10) - fw * .17, r, -fw, u)
    if res_open < .5: attach("PACK_RES", jwp("Spine", 5) + fw * .15, r, fw, u)

_rest = {}
def rest_np(n):
    if n not in _rest: _rest[n] = np.array(ob(n)["rest"], dtype=np.float64).reshape(-1, 3)
    return _rest[n]
def chute_main(f, base, dirv, unfurl=1., flap=1., drape=None):
    """streamer: fabric tube from `base` along `dirv`, unfurled 0..1, flapping. drape=(ground_z, lay_dir, k) collapses it onto the ground"""
    R = rest_np("CHUTE_MAIN").copy(); t = R[:, 2] / 7.5
    a = (.04 + .55 * t ** 2) * flap
    ang = np.arctan2(R[:, 1], R[:, 0])
    rs = 1 + (.45 * np.sin(1.9 * f - 11 * t + 2 * ang) + .25 * np.sin(3.1 * f - 17 * t + 3 * ang)) * (.3 + t) * flap
    R[:, 0] = R[:, 0] * rs * (.45 + .2 * np.sin(1.3 * f - 7 * t)) + a * np.sin(.95 * f - 6 * t) + .12 * t * np.sin(2.3 * f - 13 * t)
    R[:, 1] = R[:, 1] * rs * 1.25 + a * .7 * np.cos(.8 * f - 5 * t + 1)
    R[:, 2] = R[:, 2] * unfurl
    o = ob("CHUTE_MAIN"); o.rotation_mode = "QUATERNION"; q = V(dirv).normalized().to_track_quat("Z", "Y")
    if drape is not None:                                    # world-space collapse onto the ground
        gz, ld, k = drape
        Wp = np.array([tuple(V(base) + q @ V(v)) for v in R])
        lay = np.array([tuple(V(base) + V(ld).normalized() * (z * .9) + V((0, 0, gz - base[2] + .05))) for z in rest_np("CHUTE_MAIN")[:, 2]]) + (R - R * [1, 1, 0]) * 0
        kk = np.clip(k * 1.6 - t * .6, 0, 1)[:, None]
        Wp = Wp * (1 - kk) + (lay + np.c_[R[:, 0] * .6, R[:, 1] * .6, np.zeros(len(R))]) * kk
        o.rotation_quaternion = Q(); o.location = (0, 0, 0)
        ob_set_verts(o, Wp)
    else:
        o.rotation_quaternion = q; o.location = base; ob_set_verts(o, R)
    o.hide_render = o.hide_viewport = False
    return q
def ob_set_verts(o, arr):
    o.data.vertices.foreach_set("co", arr.astype(np.float32).ravel()); o.data.update()
def chute_res(f, p, dirv, k):
    R = rest_np("CHUTE_RES").copy(); t = np.clip(R[:, 2] / 1.6, 0, 1)
    R *= max(k, .001)
    ang = np.arctan2(R[:, 1], R[:, 0])
    w = 1 + .35 * t * np.sin(5 * ang + 1.7 * f) + .2 * np.sin(3 * ang - 2.3 * f + 4 * t)
    R[:, 0] *= w; R[:, 1] *= w; R[:, 2] *= 1 + .25 * np.sin(4 * ang + 1.1 * f)
    R[:, 0] += .25 * k * t * np.sin(1.3 * f - 4 * t); R[:, 1] += .2 * k * t * np.cos(1.1 * f - 3 * t)
    o = ob("CHUTE_RES"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = V(dirv).normalized().to_track_quat("Z", "Y"); o.location = p
    ob_set_verts(o, R); o.hide_render = o.hide_viewport = False
def lines(pairs):
    o = ob("CHUTE_LINES"); co = []
    for a, b in pairs:
        a, b = V(a), V(b); d = (b - a).normalized(); x = d.orthogonal().normalized(); y = d.cross(x)
        for end in (a, b):
            for i in range(6):
                c = math.cos(2 * math.pi * i / 6) * .004; s_ = math.sin(2 * math.pi * i / 6) * .004
                co.append(tuple(end + x * c + y * s_))
    # vertex order in the mesh: per line ring0 then ring1
    ob_set_verts(o, np.array(co)); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
    o.hide_render = o.hide_viewport = False
def rig_chute(f, unfurl, dirv, res_k=0., drape=None):
    sh_l = jwp("LeftShoulder", 20); sh_r = jwp("RightShoulder", 20)
    _, _, up = body_frame("Spine2")
    base = (sh_l + sh_r) / 2 + V(dirv).normalized() * (.4 + 1.4 * unfurl)
    q = chute_main(f, base, dirv, unfurl, drape=drape)
    if drape is None:
        rx = q @ V((.09, 0, 0)); ry = q @ V((0, .09, 0))
        lines([(sh_l, base + rx), (sh_l, base + ry), (sh_r, base - rx), (sh_r, base - ry)])
    if res_k > 0:
        chute_res(f, vl(jwp("Spine", 5), base + V(dirv).normalized() * 1.6, ss(res_k)), dirv, min(1, res_k * 1.4))
    return base

def jack_traj(f):
    """world position of Jack's root (feet) after the exit (f >= 640)"""
    t = max(0., (f - 640) / 30.)
    d = PL(640) + DOOR_SILL
    x = d.x - 1.25 * (1 - math.exp(-t / .5))
    y = d.y - 120. * (1 - math.exp(-t / 2.))
    if f <= 679: z = d.z - 4.9 * t * t
    else:
        z679 = d.z - 4.9 * 1.3 ** 2; B = z679 - .8 * 72
        z = .8 * (751 - f) + B * ((751 - f) / 72) ** 3
    p = V((x, y, z))
    if f > 690:                                               # steer the end onto the landing zone
        t1 = 111 / 30.; e = V((d.x - 1.25 * (1 - math.exp(-t1 / .5)), d.y - 120. * (1 - math.exp(-t1 / 2.)), 0))
        k = ss(lin(f, 690, 751)); p.x += (LZ.x - e.x) * k; p.y += (LZ.y - e.y) * k
    return p

STAND_IDLE = None
def door_pose(f):
    base, hb = lc.mixamo("Breathing_Idle", 1 + f % 298)
    root = ob("JACK_ROOT"); loc = PL(600) + DOOR_SILL + V((.45, 0, 0))
    hl = lc.reach(root, base, "Left", PL(600) + V((-1.98, 5.62, 3.85)), loc, -90, key="door_l")
    hr = lc.reach(root, base, "Right", PL(600) + V((-1.98, 6.48, 3.85)), loc, -90, key="door_r")
    pose = dict(base)
    for k in ("LeftArm", "LeftForeArm"): pose[k] = hl[k]
    for k in ("RightArm", "RightForeArm"): pose[k] = hr[k]
    return pose, hb

@shot(567, 583)
def s08a(f):
    """whip up out of the trench into a cloud (X-ray body below, then sky)"""
    iwo_cast(f, None, you=False, scatter=1)
    for rn in ("M2_ROOT", "M3_ROOT"): place(rn, (0, 0, -500), vis=False)
    jack_down(f); xray(True)
    for i, (bn, ofs) in enumerate(_FR or frag_points()):
        if not _FR: _FR.extend(frag_points())
        fx("FX_FRAG", JW["m"] @ JW["P"][bn] @ ofs, .007, 1, .9, (i, i, i))
    ob("KEY_SUN").data.energy = KEY_E * .35; ob("RIM_SUN").data.energy = RIM_E * .6
    top = V((-.12, .02, FLOOR + 2.30)); u = ei(lin(f, 567, 583), 2.2)
    loc = top + V((0, 0, 45 * u))
    pitch = lerp(-89.5, 60, eo(lin(f, 569, 581), 2))           # tilt from straight down to up at the sky
    d = V((math.cos(math.radians(pitch)) * -1, 0, math.sin(math.radians(pitch))))
    upv = vl(V((-1, -.08, 0)), V((0, 0, 1)), ss(lin(f, 569, 581)))
    if abs(d.dot(upv.normalized())) > .98: upv = V((0, 0, 1)) if abs(d.z) < .9 else V((-1, 0, 0))
    cam(loc, loc + d, lerp(35, 24, u), f=f, up=upv)
    cloud(ss(lin(f, 576, 583)))

@shot(584, 678, "dz")
def s08(f):
    place_plane(f); P0 = PL(f)
    # Jack in the door until the jump
    if f < 640:
        pose, hb = door_pose(f)
        crouch = ss(lin(f, 632, 639))
        pose = lc.add(pose, P(Spine=[("X", 18 * crouch)], LeftUpLeg=[("X", -35 * crouch)], RightUpLeg=[("X", -35 * crouch)], LeftLeg=[("X", 50 * crouch)], RightLeg=[("X", 50 * crouch)]))
        hb = hb + V((0, 0, -40 * crouch))
        loc = P0 + DOOR_SILL + V((.45 - .22 * sm(f, 604, 616) - .12 * crouch, 0, 0))
        jset(loc, -90, pose, hb); packs()
    else:
        t = lin(f, 640, 660)
        pj, hj = lc.mixamo("Jumping_Up", 6 + 14 * t, False)
        pf, hf = lc.mixamo("Falling_Idle", 1 + (f - 640) * .9)
        pose = lc.mix(pj, pf, ss(lin(f, 644, 656))); hips = hj.lerp(hf, ss(lin(f, 644, 656)))
        p = jack_traj(f)
        jset(p, -90 + 40 * ss(lin(f, 640, 670)), pose, hips, pitch=-25 * ss(lin(f, 642, 652)) + 20 * ss(lin(f, 655, 675)))
        packs()
        unf = ss(lin(f, 647, 672))
        if unf > 0: rig_chute(f, unf, V((.15, .6, 1)))
    # camera
    door = P0 + DOOR_SILL
    a = eo(lin(f, 584, 600), 2)
    c0 = P0 + V((-26, -18, 9)); t0 = P0 + V((0, 2, 2))
    c1 = P0 + V((-7.5, 10.5, 4.6)); t1 = door + V((0, 0, 1.2))
    c2 = P0 + V((-3.6, 7.9, 4.3)); t2 = door + V((.3, 0, 1.45))
    b = sm(f, 600, 607)
    loc = vl(vl(c0, c1, a), c2, b); tgt = vl(vl(t0, t1, a), t2, b); lens = lerp(lerp(22, 30, a), 32, b)
    if f >= 606:                                               # vertigo: above the door, looking down past his boots
        k = sm(f, 606, 614); z = sm(f, 612, 638)
        u = V((-1.0, -.45, .62)).normalized(); dd = lerp(1.5, 3.4, z)
        boots = door + V((-.05, 0, .1))
        cv = boots + u * dd; tv = boots + V((-.55, .05, -1.05))
        loc = vl(loc, cv, k); tgt = vl(tgt, tv, k); lens = lerp(lens, 15 * dd / 1.5, k)
    if f >= 640:                                               # he drops out of frame; look straight down after him
        k = sm(f, 640, 650); jp = jack_traj(f)
        tgt = vl(tgt, jp, k); lens = lerp(lens, 28, k)
    if f >= 664:                                               # camera dives out after him, landing exactly on the fall camera at f679
        k = ei(lin(f, 664, 679), 2.2); la, ta, na = air_cam(f)
        loc = vl(loc, la, k); tgt = vl(tgt, ta, k); lens = lerp(lens, na, k)
    upk = sm(f, 640, 660) * (1 - ss(lin(f, 664, 679)))
    cam(loc, tgt, lens, shake=.6 + 1.2 * sm(f, 606, 640) + 1.0 * sm(f, 664, 679), f=f, up=V((0, 0, 1)) if f < 640 else vl(V((0, 0, 1)), V((0, -1, 0)), upk))
    cloud(1 - ss(lin(f, 584, 592)))

@shot(679, 728, "dz")
def s09(f):
    place_plane(f)
    pf, hf = lc.mixamo("Falling_Idle", 1 + (f - 640) * .9)
    p = jack_traj(f)
    spin = (f - 679) * 1.1
    jset(p, -50 + spin * .3, pf, hf, pitch=20 - 12 * sm(f, 679, 700))
    packs(res_open=lin(f, 698, 704))
    dirv = V((.15, .6, 1))
    rig_chute(f, 1., dirv, res_k=lin(f, 699, 715))
    loc, tgt, lens = air_cam(f)
    cam(loc, tgt, lens, shake=1.6, f=f, up=V((0, 0, 1)))

AIR_T0, AIR_TAU, AIR_DROP = 722., 12., 40.
def air_cam(f):
    "one continuous camera from the dive out of the door to the impact: falls with Jack, swings to show the streamer, then brakes ~10 m up so he drops away into the ground"
    dirv = V((.15, .6, 1))
    spin = (f - 679) * 1.1 if f < AIR_T0 else (AIR_T0 - 679) * 1.1 + 1.1 * (f - AIR_T0) * (1 - ss(lin(f, AIR_T0, 751))) + 128 * ss(lin(f, AIR_T0, 751))   # orbit away from the streamer's side
    ang = math.radians(25 + spin)
    k = sm(f, 694, 712)                                     # swing from above (ground rushing) to the side (streamer + reserve)
    el = math.radians(lerp(52, 8, k)); dist = lerp(3.2, 5.0, k)
    off = V((math.cos(ang) * math.cos(el), math.sin(ang) * math.cos(el), math.sin(el))) * dist
    p = jack_traj(min(f, 751)); jp = p + V((0, 0, .9))
    tgt = vl(jp + V((0, 0, -.6)), jp + dirv.normalized() * 2.4, k)
    if f > AIR_T0: off = off * lerp(1, 1.4, ss(lin(f, AIR_T0, 751)))
    loc = jp + off; lens = lerp(24, 20, k)
    if f > AIR_T0:                                          # brake: the camera's fall decays, he keeps falling
        z0 = jack_traj(AIR_T0).z + .9 + off.z
        loc = V((loc.x, loc.y, z0 - AIR_DROP * (1 - math.exp(-(f - AIR_T0) / AIR_TAU))))
        b = ss(lin(f, AIR_T0, 742))
        tgt = vl(tgt, jp + V((0, 0, -.3)), b); lens = lerp(lens, 34, b)
    return loc, tgt, lens

LAY = None
@shot(729, 822, "dz")
def s10(f):
    place_plane(f)
    sit = ss(lin(f, 782, 800))
    if f < 751:
        pf, hf = lc.mixamo("Falling_Idle", 1 + (f - 640) * .9)
        p = jack_traj(f)
        pose = lc.mix(pf, P(LeftUpLeg=[("X", -15)], RightUpLeg=[("X", -15)], LeftLeg=[("X", 25)], RightLeg=[("X", 25)]), ss(lin(f, 740, 750)))
        jset(p, -50 + (f - 679) * .33, pose, hf.lerp(V(), ss(lin(f, 740, 750))), pitch=8 * (1 - ss(lin(f, 735, 750))))
        dirv = V((.15, .6, 1))
        rig_chute(f, 1., dirv, res_k=1.)
        packs(res_open=1)
    else:
        # impact: knees buckle, body slams back and rolls, lies still, then sits up
        pl_, hl_ = lc.mixamo("Laying_Idle", 10)
        lie = lc.add(pl_, P(Head=[("Z", 25)], LeftArm=[("Y", 20)], RightLeg=[("X", 20)]))
        hl_ = hl_ + V((0, 0, -205))
        k = eo(lin(f, 751, 760), 2)
        crouch = P(LeftUpLeg=[("X", -70)], RightUpLeg=[("X", -70)], LeftLeg=[("X", 100)], RightLeg=[("X", 100)], Spine=[("X", 25)])
        pose = lc.mix(crouch, lie, k); hips = V((0, 0, -120)).lerp(hl_, k)
        if f >= 782:
            sp = lc.add(SIT, P(Spine=[("X", 6)], Head=[("X", -10), ("Z", 15)], Neck=[("X", -6)]))
            pose = lc.mix(pose, sp, sit); hips = hips.lerp(SIT_H, sit)
        roll = 20 * math.sin(math.pi * lin(f, 751, 766)) * (1 - sit)
        jset(LZ + V((0, .25 * k, 0)), -60, pose, hips, roll=roll)
        packs(res_open=1)
        # the canopy falls and drapes on the grass behind him
        kd = ss(lin(f, 751, 778))
        rig_chute(f, 1., V((.15, .6, 1)), res_k=1., drape=(LZ.z, V((.3, 1, 0)), kd))
        burst(LZ + V((0, .2, 0)), 751, f, n_deb=40, n_dust=22, power=.9, seed=61, dust_r=.30, life=60, floor=LZ.z)
    # camera: low in the grass, sun behind us; tilt down with him to the impact, then creep in as he sits up
    # camera: the braked fall camera watches him hit from ~10 m up, then cranes down into the grass, sun behind us, as he sits up
    c = LZ + V((-5.2, -2.6, .32)); c2 = LZ + V((-2.6, -1.5, .58))
    tg = LZ + V((0, .3, .35 + .4 * sit))
    k = sm(f, 760, 822)
    hit = math.exp(-max(0, f - 751) * .25) * (f >= 751)
    w = ei(lin(f, 812, 822), 2.2)
    tg = tg + V((0, 3, 7)) * w
    loc, lens = vl(c, c2, k), lerp(24, 35, k)
    la, ta, na = air_cam(min(f, 762))
    d = ss(lin(f, 757, 790))                                # crane down after the dust burst
    loc = vl(la, loc, d); lens = lerp(na, lens, d); tg = vl(ta if f < 751 else vl(ta, tg, ss(lin(f, 751, 770))), tg, d)
    cam(loc, tg, lens, shake=.4 + hit * 8 + 2 * w + 1.2 * (1 - sm(f, 735, 760)), f=f, up=V((0, 0, 1)))
    cloud(ss(lin(f, 815, 822)))

# ================================================================== 1945 South Lawn (set "lawn")
LX = -1500.            # was -30000: 30 km from the origin float precision speckled the faces (2026-12-18)
JL = V((LX, 0, 0)); TL = V((LX, -.60, 0))
TW = {}
def tset(loc, yaw, pose, hips=V()):
    root = ob("TRUMAN_ROOT")
    Pm = lc.set_char(root, loc, yaw, pose, hips)
    TW["m"] = lc.root_mat(loc, yaw) @ lc.rel(root); TW["P"] = Pm
    return Pm
def twp(bone, y=0.): return TW["m"] @ TW["P"][bone] @ V((0, y, 0))
def dress_jack(ceremony):
    for o in ob("JACK_ROOT").children_recursive:
        if o.type == "MESH" and any(k in o.name for k in ("bandolier", "pouches", "strap")):
            o.hide_render = o.hide_viewport = ceremony or o.hide_render
def medal_at(p, up, face, ribbon_len=None):
    o = ob("MEDAL"); o.rotation_mode = "QUATERNION"
    rb = ob("MEDAL_RIBBON"); rb.scale = (1, 1, (ribbon_len or .2) / .2)
    z = V(up).normalized(); y = -V(face).normalized(); y = (y - z * y.dot(z)).normalized(); x = y.cross(z)
    o.rotation_quaternion = M((x, y, z)).transposed().to_quaternion(); o.location = p
    for c in [o] + list(o.children_recursive): c.hide_render = c.hide_viewport = False

def ceremony(f):
    """poses both men and the medal; returns (jack throat, jack face, medal pos)"""
    pj, hj = lc.mixamo("Breathing_Idle", 40 + (f - 823) * .5)
    att = P(LeftArm=[("Y", 4)], RightArm=[("Y", -4)])
    jpose = lc.add(pj, att)
    # S12: Jack lifts the medal toward the President on "swap"
    sw = ss(lin(f, 1022, 1040)) * (1 - ss(lin(f, 1056, 1062)))
    root = ob("JACK_ROOT")
    if sw > 0:
        rr = lc.reach(root, pj, "Right", JL + V((.05, -.34, 1.28)), JL, 0, key="swap_r")
        jpose = dict(jpose); jpose["RightArm"] = Q().slerp(rr["RightArm"], 1) if sw >= 1 else pj.get("RightArm", Q()).slerp(rr["RightArm"], sw)
        jpose["RightForeArm"] = pj.get("RightForeArm", Q()).slerp(rr["RightForeArm"], sw)
    jpose = lc.add(jpose, P(Head=[("X", -4 + 6 * sw), ("Z", 4 * math.sin(f * .05))]))
    jset(JL, 0, jpose, hj); dress_jack(True)
    r, fw, u = body_frame("Neck")
    throat = jwp("Neck", 4) + fw * .075 - u * .05
    face = jwp("Head", 14) + fw * .09
    # President: hands hold the ribbon in front of Jack's chest, lift it over his head (f856-880), fasten (f880-920), step back
    pt, ht = lc.mixamo("Breathing_Idle", 120 + (f - 823) * .5)
    troot = ob("TRUMAN_ROOT")
    hold_l = lc.reach(troot, pt, "Left", JL + V((.10, -.30, 1.22)), TL, 180, key="t_hold_l")
    hold_r = lc.reach(troot, pt, "Right", JL + V((-.10, -.30, 1.22)), TL, 180, key="t_hold_r")
    up_l = lc.reach(troot, pt, "Left", JL + V((.11, -.12, 1.62)), TL, 180, key="t_up_l")
    up_r = lc.reach(troot, pt, "Right", JL + V((-.11, -.12, 1.62)), TL, 180, key="t_up_r")
    fas_l = lc.reach(troot, pt, "Left", JL + V((.07, -.02, 1.47)), TL, 180, key="t_fas_l")
    fas_r = lc.reach(troot, pt, "Right", JL + V((-.07, -.02, 1.47)), TL, 180, key="t_fas_r")
    a = ss(lin(f, 856, 880)); b = ss(lin(f, 880, 900)); c = ss(lin(f, 922, 944))
    tp = dict(pt)
    for side, H, U, F in (("Left", hold_l, up_l, fas_l), ("Right", hold_r, up_r, fas_r)):
        for k in (side + "Arm", side + "ForeArm"):
            q = H[k].slerp(U[k], a).slerp(F[k], b)
            tp[k] = q.slerp(pt.get(k, Q()), c)
    laugh = math.sin(math.pi * lin(f, 1040, 1062)) if f >= 1040 else 0
    tp = lc.add(tp, P(Head=[("X", -14 * laugh)], Neck=[("X", -6 * laugh)], Spine2=[("X", -5 * laugh)]))
    tset(TL + V((0, -.12 * c, 0)), 180, tp, ht)
    hands = (twp("LeftHand", 9) + twp("RightHand", 9)) / 2
    on = ss(lin(f, 880, 902))
    mp = vl(hands + V((0, 0, -.17)), throat, on)
    anchor = vl(hands, throat + V((0, .03, .09)), on)
    if sw > 0:
        hnd = jwp("RightHand", 9)                          # offered on "swap": the medal hangs from his fingers, ribbon short (a long strip read as a blade)
        mp = vl(mp, hnd + V((0, -.03, -.11)), sw); anchor = vl(anchor, hnd + V((0, -.03, .01)), sw)
    d = anchor - mp
    facing = vl(V((-.75, -.65, 0)), V((0, -1, 0)), ss(lin(f, 846, 858)))
    medal_at(mp, d if d.length > .01 else V((0, 0, 1)), facing, max(.03, d.length - .03))
    return throat, face, mp

@shot(823, 987, "lawn")
def s11(f):
    throat, face, mp = ceremony(f)
    # macro on the medal -> rack up to Jack's face (name f849) -> pull back over the President's shoulder
    c0 = mp + V((-.27, -.22, -.07)); t0 = mp + V((0, 0, .01))
    c1 = JL + V((-.26, -.95, 1.52)); t1 = face
    c2 = JL + V((-.95, -2.35, 1.58)); t2 = (face + twp("Head", 8)) / 2 + V((0, 0, -.12))
    a = sm(f, 841, 857); b = sm(f, 884, 975)
    loc = vl(vl(c0, c1, a), c2, b) + V((.06, -.12, .20)) * math.sin(math.pi * a); tgt = vl(vl(t0, t1, a), t2, b)   # arc up over the President's hands on the rack
    lens = lerp(lerp(85, 60, a), 35, b)
    focus = (tgt - loc).length
    cam(loc, tgt, lens, shake=.25, f=f, dof=focus, fstop=lerp(1.8, 4, b), up=V((0, 0, 1)))
    cloud(1 - ss(lin(f, 823, 831)))

@shot(988, 1062, lambda f: "lawn" if f < 1056 else "iwo")
def s12(f):
    if f < 1056:
        throat, face, mp = ceremony(f)
        c2 = JL + V((-.95, -2.35, 1.58)); t2 = (face + twp("Head", 8)) / 2 + V((0, 0, -.12))
        c3 = JL + V((-.70, -1.75, 1.45)); t3 = face * .72 + mp * .28
        k = sm(f, 988, 1035)
        loc = vl(c2, c3, k); tgt = vl(t2, t3, k)
        w = ei(lin(f, 1046, 1056), 2.2)                        # whip up into the sky
        tgt = tgt + V((0, 4, 9)) * w; loc = loc + V((0, 0, 1.5)) * w
        cam(loc, tgt, lerp(35, 28, w), shake=.3 + 2 * w, f=f, dof=(t3 - loc).length if w < .2 else None, fstop=4, up=V((0, 0, 1)))
        cloud(ss(lin(f, 1050, 1056)))
    else:
        s01(1 + (f - 1062) * 0)                                # land exactly on frame 1's picture
        cloud(1 - ss(lin(f, 1056, 1062)))

def go(f):
    reset(); fx_clear()
    for a, b, fn, st in SHOTS:
        if a <= f < b + 1:
            sn = st(f) if callable(st) else st; sets(sn)
            if "iwo" not in sn:
                for rn in ("M2_ROOT", "M3_ROOT", "YOU_ROOT"): place(rn, (0, 0, -500), vis=False)
            fn(f); break
    fx_flush()
