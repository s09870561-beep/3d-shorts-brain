exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, bmesh, math, random
from mathutils import Vector, Euler
random.seed(3)
PP = clear_coll("People")


def capsule(name, length, radius, mat_, parent, offset=(0, 0, 0), axis_down=True, c=PP):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=1)
    for v in bm.verts:
        v.co.x *= radius; v.co.y *= radius
        v.co.z = v.co.z * (length / 2) - (length / 2 if axis_down else -length / 2)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); c.objects.link(o); me.materials.append(mat_)
    o.parent = parent; o.location = offset
    return o


def joint(name, parent, loc, c=PP):
    e = bpy.data.objects.new(name, None); c.objects.link(e); e.empty_display_size = 0.05
    e.parent = parent; e.location = loc; e.rotation_mode = 'XYZ'
    return e


SKIN = mat("Skin", (0.75, 0.55, 0.42), 0.55)


def person(name, top=(0.45, 0.12, 0.08), pants=(0.12, 0.12, 0.14), cap=None, scale=1.0, uniform=False):
    """Mannequin facing +X. Returns dict of joints. Root = pelvis."""
    mt = mat(name + "_Top", top, 0.8); mp = mat(name + "_Pants", pants, 0.85)
    J = {}
    root = bpy.data.objects.new(name, None); PP.objects.link(root); root.empty_display_size = 0.2; root.rotation_mode = 'XYZ'
    root.scale = (scale,) * 3
    J['root'] = root
    J['spine'] = joint(name + "_spine", root, (0, 0, 0.0))
    capsule(name + "_torso", 0.62, 0.17, mt, J['spine'], (0, 0, 0.0), axis_down=False).scale = (0.85, 1.25, 1)
    J['head'] = joint(name + "_neck", J['spine'], (0, 0, 0.66))
    h = capsule(name + "_head", 0.24, 0.11, SKIN, J['head'], (0, 0, 0.0), axis_down=False)
    if cap:
        cm = mat(name + "_Cap", cap, 0.7)
        capsule(name + "_cap", 0.08, 0.125, cm, J['head'], (0.02, 0, 0.21), axis_down=False)
        if uniform:
            capsule(name + "_visor", 0.02, 0.09, cm, J['head'], (0.1, 0, 0.2), axis_down=False)
    for side, sy in (("L", 0.23), ("R", -0.23)):
        sh = joint(f"{name}_shoulder{side}", J['spine'], (0, sy, 0.55)); J['sh' + side] = sh
        capsule(f"{name}_uarm{side}", 0.3, 0.06, mt, sh)
        el = joint(f"{name}_elbow{side}", sh, (0, 0, -0.3)); J['el' + side] = el
        capsule(f"{name}_farm{side}", 0.28, 0.05, mt, el)
        capsule(f"{name}_hand{side}", 0.08, 0.045, SKIN, el, (0, 0, -0.28))
        hp = joint(f"{name}_hip{side}", root, (0, sy * 0.45, -0.02)); J['hp' + side] = hp
        capsule(f"{name}_thigh{side}", 0.45, 0.085, mp, hp)
        kn = joint(f"{name}_knee{side}", hp, (0, 0, -0.45)); J['kn' + side] = kn
        capsule(f"{name}_shin{side}", 0.43, 0.07, mp, kn)
        capsule(f"{name}_foot{side}", 0.08, 0.06, mat("Boot", (0.06, 0.05, 0.05), 0.6), kn, (0.06, 0, -0.45)).scale = (1.8, 1, 1)
    return J


def pose(J, f, **rot):
    """rot: joint -> pitch degrees (rotation about local Y: + bends forward for legs/arms)."""
    for k, deg in rot.items():
        if isinstance(deg, tuple):
            for i, d in enumerate(deg):
                J[k].rotation_euler[i] = math.radians(d)
        else:
            J[k].rotation_euler[1] = math.radians(deg)
        J[k].keyframe_insert("rotation_euler", frame=f)


def cycle(J, kind, f0, f1, period=18, step=3):
    for f in range(f0, f1 + 1, step):
        p = 2 * math.pi * (f - f0) / period
        s, c2 = math.sin(p), math.cos(p)
        if kind == "walk":
            pose(J, f, hpL=-25 * s, hpR=25 * s, knL=max(0, 35 * c2), knR=max(0, -35 * c2), shL=22 * s, shR=-22 * s,
                 elL=-15, elR=-15, spine=4, head=0)
        elif kind == "run":
            pose(J, f, hpL=-45 * s, hpR=45 * s, knL=max(0, 70 * c2), knR=max(0, -70 * c2), shL=45 * s, shR=-45 * s,
                 elL=-80, elR=-80, spine=14, head=-8)
        elif kind == "dig":   # shovel: bend + arms down/up
            pose(J, f, spine=25 + 20 * s, shL=-60 - 30 * s, shR=-50 - 30 * s, elL=-30, elR=-40,
                 hpL=-20 - 10 * s, hpR=10, knL=30 + 10 * s, knR=15, head=-10)
        elif kind == "crawl":  # prone commando crawl (root pitched 90deg)
            pose(J, f, shL=-150 + 35 * s, shR=-150 - 35 * s, elL=40 + 30 * max(0, -s), elR=40 + 30 * max(0, s),
                 hpL=-10 - 25 * max(0, s), hpR=-10 - 25 * max(0, -s), knL=30 + 50 * max(0, s), knR=30 + 50 * max(0, -s),
                 head=-60, spine=0)
        elif kind == "climb":
            pose(J, f, shL=-160 + 25 * s, shR=-160 - 25 * s, elL=40 * max(0, s), elR=40 * max(0, -s),
                 hpL=-50 * max(0, s), hpR=-50 * max(0, -s), knL=80 * max(0, s), knR=80 * max(0, -s), spine=0, head=-15)
        elif kind == "idle":
            pose(J, f, spine=2 * s, head=3 * c2, shL=-4, shR=4, elL=-10, elR=-10, hpL=0, hpR=0, knL=0, knR=0)
        elif kind == "hammer":
            pose(J, f, spine=8, shR=-150 + 60 * max(0, s), elR=-70 + 50 * max(0, s), shL=-60, elL=-40, hpL=0, hpR=0, knL=5, knR=5, head=-10)
        elif kind == "wave":
            pose(J, f, shL=-160, elL=-30 + 25 * s, shR=0, elR=-10, spine=0, head=0)


def path(J, pts, interp='LINEAR'):
    """pts: [(frame, (x,y,z), (rx,ry,rz deg) or None)]"""
    r = J['root']
    for f, loc, rot in pts:
        r.location = loc; r.keyframe_insert("location", frame=f)
        if rot is not None:
            r.rotation_euler = [math.radians(a) for a in rot]; r.keyframe_insert("rotation_euler", frame=f)
    set_interp(r, interp)


STAND = 0.98   # pelvis height standing
PRONE = 0.22   # pelvis height lying in tunnel (above tunnel floor)
FLOOR_T = -9.68
# ============== HERO DIGGER ("you") =============
H = person("Digger", top=(0.55, 0.18, 0.06), pants=(0.10, 0.12, 0.18), cap=(0.15, 0.13, 0.11))
fA = C("west"); fB = C("breakin", -0.3); fC = C("straight", -0.15)
path(H, [
    (1, (-20, 2.2, STAND - 0.18), (0, 0, 180)),
    (fA, (-20, 2.2, STAND - 0.18), (0, 0, 180)),            # waiting on the West street
    (fB, (-31.9, 2.2, STAND - 0.18), (0, 0, 180)),           # runs to the bakery door
    (fB + 8, (-31.9, 3.0, STAND - 0.18), (0, 0, 90)),        # into the bakery
    (fB + 9, (-29.4, 3.0, -3.38 + STAND), (0, 0, 180)),      # (cut) down in the basement
    (fC, (-29.6, 0.55, -3.38 + STAND), (0, 0, 180)),
    (C("sand", -0.9), (-30.1, 0.55, -6.2 + STAND), (0, 0, 180)),   # digs down with the shaft
    (C("caves", -0.25), (-28.4, 0.55, -6.2 + STAND), (0, 0, 0)),  # into the stub
    (C("caves", 0.15), (-30.7, 0.55, -6.2 + STAND), (0, 0, 180)), # jumps back from collapse
    (C("deeper", -0.2), (-30.7, 0.55, -6.2 + STAND), (0, 0, 0)),
    (C("nine", 0.45), (-30.7, 0.55, FLOOR_T + STAND), (0, 0, 0)),
    (C("crawl", -0.6), (-30.4, 0.55, FLOOR_T + STAND), (0, 0, 0)),
    (C("crawl", -0.3), (-30.0, 0.55, FLOOR_T + PRONE), (0, 90, 0)),   # drops prone
    (C("months", -0.2), (-31.0 + 6.5 - 1.2, 0.55, FLOOR_T + PRONE), (0, 90, 0)),
    (C("east", -0.9), (34.6, 0.55, FLOOR_T + PRONE), (0, 90, 0)),     # time-lapse: rides the tunnel face
    (C("until", 0.1), (35.9, 0.55, FLOOR_T + STAND), (0, 0, 0)),     # stands at exit shaft
    (C("east", 0.05), (36.2, 0.55, -0.0 + STAND - 1.2), (0, 0, 0)),  # climbs up
    (C("outhouse1", 0.2), (36.2, 0.55, STAND - 1.2), (0, 0, 0)),
    (C("outhouse1", 0.4), (36.2, 0.55, -40), (0, 0, 0)),             # hide (exits story)
])
cycle(H, "run", fA, fB, 14)
cycle(H, "idle", fB + 9, fC)
cycle(H, "dig", fC, C("caves", -0.3), 16)
cycle(H, "run", C("caves", -0.25), C("caves", 0.15), 10)
cycle(H, "hammer", C("caves", 0.5), C("deeper", -0.3), 12)
cycle(H, "climb", C("deeper", -0.2), C("nine", 0.45), 14)
cycle(H, "dig", C("nine", 0.45), C("crawl", -0.6), 16)
cycle(H, "crawl", C("crawl", -0.3), C("east", -0.9), 20)
cycle(H, "climb", C("until", 0.1), C("east", 0.05), 12)
# hand props: spade follows the digger's right hand, lantern hangs from left hand / sits at the tunnel face
sp = bpy.data.objects["rusted_spade_01"]; sp.parent = H['elR']; sp.location = (0, 0, -0.3); sp.rotation_euler = (math.radians(90), 0, 0)
lan = bpy.data.objects["Lantern_01"]; lan.parent = H['root']; lan.location = (0.55, -0.35, -0.3)
# bucket dragged back along the rope (repeated trips)
bk = bpy.data.objects["wooden_bucket_01"]; bk.parent = None
fb0, fb1 = C("bucket", -0.2), C("months", -0.3)
bk.location = (-40, 0.55, -9.65); bk.keyframe_insert("location", frame=1); bk.keyframe_insert("location", frame=fb0 - 1)
for i, f in enumerate(range(fb0, fb1, 22)):
    bk.location = (-27.2, 0.55, -9.64); bk.keyframe_insert("location", frame=f)
    bk.location = (-30.6, 0.55, -9.64); bk.keyframe_insert("location", frame=f + 18)
bk.location = (-40, 0.55, -9.65); bk.keyframe_insert("location", frame=fb1 + 2)
set_interp(bk, 'LINEAR')

# ============== FAMILY in the East window (silhouettes) =============
for i, (dx, sc_, col) in enumerate(((-0.45, 1.0, (0.3, 0.3, 0.45)), (0.05, 0.92, (0.5, 0.2, 0.25)), (0.5, 0.62, (0.6, 0.5, 0.2)))):
    F_ = person(f"Family{i}", top=col, scale=sc_)
    F_['root'].location = (47.8 + dx, 9.35, 6.4 + STAND * sc_); F_['root'].rotation_euler = (0, 0, math.radians(-90))
    cycle(F_, "idle", 1, C("west"), 30 + i * 4, 6)
    cycle(F_, "wave", C("thats") - 30, C("tunnel") + 60, 20) if i == 2 else None

# ============== GUARDS (patrol above the tunnel) =============
GUARD_TOP = (0.22, 0.27, 0.18); GUARD_P = (0.18, 0.2, 0.14)
g1 = person("Guard1", GUARD_TOP, GUARD_P, cap=(0.2, 0.24, 0.16), uniform=True)
path(g1, [(1, (3.5, 1.6, STAND), (0, 0, 0)), (C("guards", -1.0), (3.5, 1.6, STAND), (0, 0, 0)),
          (C("crawl"), (8.0, 1.6, STAND), (0, 0, 0)), (C("death", -0.5), (8.0, 1.6, STAND), (0, 0, 0)),
          (C("east", -0.5), (16.0, 1.6, STAND), (0, 0, 0)), (C("second", -0.3), (16.0, 1.6, STAND), (0, 0, 0)),
          (C("too", -0.1), (32.0, 1.6, STAND), (0, 0, 0))])
cycle(g1, "walk", C("guards", -1.0), C("crawl"), 26)
cycle(g1, "idle", C("crawl"), C("death", -0.5), 40, 6)
cycle(g1, "walk", C("death", -0.5), C("east", -0.5), 26)
cycle(g1, "run", C("second", -0.3), C("too", -0.1), 12)
g2 = person("Guard2", GUARD_TOP, GUARD_P, cap=(0.2, 0.24, 0.16), uniform=True)   # in the watchtower
g2['root'].location = (12.6, 5.0, 9.0 + STAND); g2['root'].rotation_euler = (0, 0, math.radians(-90))
cycle(g2, "idle", 1, F(54), 50, 6)
for i in range(3):   # soldiers storming the yard on the second night
    s_ = person(f"Soldier{i}", GUARD_TOP, GUARD_P, cap=(0.2, 0.24, 0.16), uniform=True)
    path(s_, [(1, (22.5 - i * 1.2, 2.0 + i * 0.6, -30), (0, 0, 0)), (C("second", -0.4), (22.5 - i * 1.2, 2.0 + i * 0.6, -30), (0, 0, 0)),
              (C("second", -0.35), (22.5 - i * 1.2, 2.0 + i * 0.6, STAND), (0, 0, 0)),
              (C("too", -0.1), (33.2 - i * 1.1, 2.0 + i * 0.6, STAND), (0, 0, 0))])
    cycle(s_, "run", C("second", -0.35), C("too", -0.1), 11 + i)

# ============== ESCAPEES (the 57) =============
N = 9
for i in range(N):
    cols = [(0.6, 0.15, 0.1), (0.2, 0.3, 0.55), (0.55, 0.5, 0.2), (0.3, 0.45, 0.3), (0.5, 0.3, 0.5), (0.7, 0.6, 0.5)]
    E_ = person(f"Escapee{i}", top=cols[i % len(cols)], pants=(0.1, 0.1, 0.12), scale=random.uniform(0.82, 1.02))
    d = i * 9   # spacing in frames
    fs, fd, fc, fe = C("step", -0.4) + d // 2, C("climb", -0.2) + d // 3, C("climb", 0.6) + d // 3, C("f57", 0.2) + d // 4
    path(E_, [
        (1, (30.0, 2.2, -40), (0, 0, 0)),
        (fs - 30, (30.0, 2.2, -40), (0, 0, 0)),
        (fs - 29, (28.5 - i * 0.9, 2.2, STAND), (0, 0, 0)),          # appear in the yard
        (fs, (35.4, 2.2, STAND), (0, 0, 0)),                          # walk into the outhouse
        (fd, (36.25, 0.6, STAND), (0, 0, 0)),
        (fc, (36.25, 0.6, FLOOR_T + STAND), (0, 0, 0)),               # climb down the shaft
        (fc + 3, (35.6, 0.55, FLOOR_T + PRONE), (0, 90, 180)),        # prone, facing west
        (fe, (-29.6 + i * 0.0, 0.55, FLOOR_T + PRONE), (0, 90, 180)), # crawl to freedom
        (fe + 6, (-30.7, 0.55, FLOOR_T + STAND), (0, 0, 180)),
        (fe + 30, (-30.7, 0.55, -3.38 + STAND), (0, 0, 180)),          # up the ladder into the West
        (fe + 40, (-33.5 + (i % 5) * 1.3, 2.0 + (i // 5) * 1.5, -3.38 + STAND), (0, 0, 180)),
    ])
    cycle(E_, "walk", fs - 29, fd, 20)
    cycle(E_, "climb", fd, fc, 12)
    cycle(E_, "crawl", fc + 3, fe, 14)
    cycle(E_, "climb", fe + 6, fe + 30, 12)
    cycle(E_, "idle", fe + 40, F(54), 30, 6)
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_mainfile()
print("people ok", len(PP.objects))
