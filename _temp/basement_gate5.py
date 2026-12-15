"""Gate 5 (headless): water clip fix, continuous camera S01-S21, build-on events, graphic overlays.
Always run on a fresh copy of _temp/basement_pre_gate5.blend (idempotent by construction). Saves basement.blend."""
import bpy, bmesh, math, random, json
from mathutils import Vector, Matrix
from bpy_extras import anim_utils
exec(bpy.data.texts["bsmt_helpers.py"].as_string())
sc = bpy.context.scene
random.seed(5)
def log(*a): print("G5|", *a, flush=True)
OB = bpy.data.objects
def principled(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)

# ====================================================================== keyframe engine
_IP = []   # (id, path, index, frame, interp, easing)
def _set(idb, path, value, idx):
    if "." in path and not path.startswith("["):
        owner_path, attr = path.rsplit(".", 1)
        owner = idb.path_resolve(owner_path)
    else:
        owner, attr = idb, path
    if idx >= 0:
        getattr(owner, attr)[idx] = value
    else:
        setattr(owner, attr, value)
def K(idb, path, frame, value, idx=-1, ip="BEZIER", ease="AUTO"):
    _set(idb, path, value, idx)
    idb.keyframe_insert(data_path=path, index=idx, frame=frame)
    n = len(value) if (idx < 0 and hasattr(value, "__len__")) else 1
    for i in (range(n) if idx < 0 and n > 1 else [max(idx, 0) if idx >= 0 else 0]):
        _IP.append((idb, path, (i if (idx < 0 and n > 1) else (idx if idx >= 0 else 0)), frame, ip, ease))
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, "layers") and len(act.layers):
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []
    return list(getattr(act, "fcurves", []))
def apply_interp():
    by = {}
    for idb, path, i, f, ip, ease in _IP: by[(id(idb), path, i, round(f))] = (ip, ease)
    ids = {id(x[0]): x[0] for x in _IP}
    for idb in ids.values():
        for fc in fcurves(idb):
            for kp in fc.keyframe_points:
                r = by.get((id(idb), fc.data_path, fc.array_index, round(kp.co.x)))
                if r:
                    kp.interpolation = r[0]
                    if r[1] != "AUTO": kp.easing = r[1]
                    if r[0] == "BEZIER": kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
def fc_of(idb, path, i):
    return next((f for f in fcurves(idb) if f.data_path == path and f.array_index == i), None)
def set_origin(o, p):
    bpy.context.view_layer.update()
    p = Vector(p); mw = o.matrix_world.copy(); local = mw.inverted() @ p
    o.data.transform(Matrix.Translation(-local)); o.matrix_world = mw @ Matrix.Translation(local)
def appear_scale(o, f0, f1, full=None, ip="BACK", ease="EASE_OUT", axis=None):
    full = tuple(full or o.scale)
    zero = tuple((0.0 if (axis is None or a in axis) else full[a]) for a in range(3))
    K(o, "scale", f0 - 1, zero, ip="CONSTANT"); K(o, "scale", f0, zero, ip=ip, ease=ease); K(o, "scale", f1, full)
def vanish_scale(o, f0, f1, ip="QUAD", ease="EASE_IN"):
    K(o, "scale", f0, tuple(o.scale), ip=ip, ease=ease); K(o, "scale", f1, (0, 0, 0))
def empty(name, loc, coll_name):
    e = OB.get(name) or bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"; e.empty_display_size = 0.3; e.location = loc; link(e, coll(coll_name))
    return e
def parent_keep(child, par):
    bpy.context.view_layer.update()
    mw = child.matrix_world.copy(); child.parent = par; child.matrix_parent_inverse = par.matrix_world.inverted(); child.matrix_world = mw
def curve_draw(o, f0, f1, ip="QUART", ease="EASE_OUT"):
    cu = o.data; cu.bevel_factor_mapping_end = "SPLINE"
    K(cu, "bevel_factor_end", f0 - 1, 0.0, ip="CONSTANT"); K(cu, "bevel_factor_end", f0, 0.0, ip=ip, ease=ease); K(cu, "bevel_factor_end", f1, 1.0)
ANIMATED = set()

# ====================================================================== 0. LookDev: water clipped to footing edge (L-shape)
for n, s in (("Water_Band_R", 1), ("Water_Band_L", -1)):
    pts = [(3.27, -1.9), (6.5, -1.9), (6.5, -2.96), (3.475, -2.96), (3.475, -2.6), (3.27, -2.6)]
    me = bpy.data.meshes.new(n); bm = bmesh.new()
    vs = [bm.verts.new((s * x, -0.008, z)) for x, z in pts]
    f = bm.faces.new(vs if s < 0 else vs[::-1]); bm.normal_update()
    if f.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=[f])
    bm.to_mesh(me); bm.free()
    o = fresh(n, me); finish(o, coll("P_Water_Drain", "03_Props"), bpy.data.materials["Mat_Water"], smooth=False); o.visible_shadow = False
    ANIMATED.add(n)
log("water clipped to footing edge")

# ====================================================================== 1. CAMERA
rig, tgt, cam = OB["CAM_RIG_MASTER"], OB["CAM_TARGET"], OB["Camera_Main"]
for o in (rig, tgt): o.animation_data_clear()
cam.data.animation_data_clear()
cam.data.dof.aperture_fstop = 9.0
AR = 1080 / 1920
def aim(c, s, lens, sx, sy):
    c, s = Vector(c), Vector(s); d = s - c
    vf = 2 * math.atan(18 / lens); hf = 2 * math.atan(18 * AR / lens)
    yaw = math.atan2(d.x, d.y); pitch = math.atan2(d.z, math.hypot(d.x, d.y))
    yaw -= math.atan((sx - 0.5) * 2 * math.tan(hf / 2)); pitch -= math.atan((0.5 - sy) * 2 * math.tan(vf / 2))
    return tuple(c + d.length * Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch))))
P = lambda f, lens, c, s, sx=0.5, sy=0.42, start=None, dur=36, ip="EXPO", ease="EASE_OUT": dict(f=f, lens=lens, c=c, s=s, sx=sx, sy=sy, start=start, dur=dur, ip=ip, ease=ease)
POSES = [
 P(-20, 35, (0.6, -15.6, 2.05), (0.55, 2.0, 0.75), sy=0.5, start=-20, dur=1),                         # pre-roll (frame 1 mid-creep)
 P(24, 35, (0.3, -10.5, 2.9), (0.0, 2.6, -1.2), sy=0.38),                                            # S01 hole
 P(45, 35, (0.0, -10.9, 3.1), (0.0, 2.6, -1.4), sx=0.62, sy=0.64),                                    # tornadoes
 P(83, 35, (0.1, -10.0, 2.9), (0.0, 2.6, -1.4), sy=0.40),                                             # pit
 P(108, 65, (0.0, -26.5, -0.3), (0.0, 0.0, -1.45), sy=0.38, start=97, dur=34),                        # S02 tele
 P(161, 65, (0.0, -26.5, -0.45), (0.0, 0.0, -1.75), sy=0.38),                                         # mud
 P(206, 65, (0.0, -26.5, -0.15), (0.0, 0.0, -1.2), sy=0.38),                                          # S03 walls
 P(270, 70, (1.3, -24.5, -0.6), (1.7, 0.0, -1.6), sy=0.40),                                           # sink
 P(371, 75, (2.0, -21.5, -1.7), (3.1, 0.0, -2.75), sx=0.62, sy=0.66),                                 # S04 feet
 P(409, 75, (2.1, -20.4, -1.75), (3.1, 0.0, -2.75), sx=0.60, sy=0.66),                                # footing
 P(436, 35, (2.3, -6.6, -0.5), (3.1, 0.0, -1.3), sy=0.42, start=425, dur=26),                         # S05 crane push
 P(494, 35, (2.3, -6.85, -0.45), (3.1, 0.0, -1.3), sy=0.42, start=491, dur=3, ip="SINE", ease="EASE_IN_OUT"),  # anticipation
 P(501, 35, (2.35, -5.7, -0.6), (3.1, 0.0, -1.3), sy=0.42, start=494, dur=16),                        # punch-in "tons"
 P(545, 75, (2.6, -15.5, -0.9), (3.1, 0.0, -1.3), sy=0.38, start=533, dur=30),                        # S06 rebar
 P(653, 75, (3.5, -15.5, -0.9), (3.35, 0.0, -1.3), sx=0.45, sy=0.38, start=625, dur=34),              # tar
 P(690, 75, (3.7, -16.0, -2.0), (3.9, 0.0, -2.55), sy=0.65, start=676, dur=30),                       # S07
 P(742, 75, (3.7, -16.0, -1.92), (3.9, 0.0, -2.48), sy=0.65, start=735, dur=30),                      # bottom
 P(796, 75, (3.6, -14.6, -2.05), (3.71, 0.0, -2.7), sy=0.64),                                         # S08 pipe
 P(826, 75, (3.6, -14.0, -2.05), (3.71, 0.0, -2.7), sy=0.64),                                         # gravel
 P(861, 75, (3.6, -13.2, -2.05), (3.71, 0.0, -2.7), sy=0.64),                                         # French
 P(923, 75, (2.9, -14.2, -2.15), (2.8, 0.0, -2.75), sy=0.64),                                         # go
 P(965, 50, (2.45, -5.8, -2.15), (2.45, 0.1, -2.85), sy=0.38, start=940, dur=34),                     # S09 pit
 P(992, 50, (2.45, -5.55, -2.15), (2.45, 0.1, -2.85), sy=0.38),                                       # pump
 P(1024, 50, (2.75, -5.8, -1.85), (2.55, 0.0, -2.7), sy=0.36, start=1012, dur=30),                    # sump
 P(1076, 50, (2.6, -5.3, -2.05), (2.45, 0.1, -2.8), sy=0.38),                                         # S10 power
 P(1103, 50, (2.6, -5.75, -2.05), (2.45, 0.1, -2.8), sy=0.38),                                        # fills
 P(1171, 50, (2.0, -5.3, -1.95), (2.05, 0.2, -2.5), sy=0.40, start=1150, dur=30),                     # S11 battery
 P(1207, 50, (2.0, -5.3, -2.05), (2.05, 0.2, -2.55), sy=0.40, start=1203, dur=4, ip="SINE", ease="EASE_IN_OUT"),  # dip
 P(1211, 35, (0.45, -15.2, 1.4), (0.3, 2.6, 1.6), sy=0.33, start=1207, dur=30),                       # S12 house
 P(1255, 75, (3.1, -14.5, 1.0), (3.5, 1.0, 1.6), sy=0.38, start=1240, dur=34),                        # S13 pipe
 P(1337, 70, (0.5, -17.0, -0.9), (0.3, 2.5, -1.15), sy=0.40, start=1309, dur=34),                     # S14 dark
 P(1375, 70, (0.5, -16.4, -0.9), (0.3, 2.5, -1.15), sy=0.40),                                         # noon
 P(1417, 50, (-0.35, -7.0, -0.5), (-0.4, 2.2, -0.75), sy=0.30, start=1389, dur=34),                   # S15 lamp
 P(1442, 50, (-0.45, -7.0, -0.75), (-1.1, 4.5, -1.3), sy=0.40),                                       # stairs
 P(1481, 75, (3.3, -14.5, -0.1), (3.45, 1.0, 0.45), sy=0.40, start=1461, dur=40),                     # S16 truck (stays y<0)
 P(1515, 75, (3.3, -14.0, -0.05), (3.45, 1.0, 0.45), sy=0.40),                                        # mistake
 P(1560, 75, (0.8, -15.5, -1.3), (1.0, 1.5, -2.35), sy=0.64, start=1532, dur=34),                     # S17 gas
 P(1627, 75, (1.8, -15.0, -1.25), (1.3, 1.5, -1.9), sy=0.44, start=1600, dur=40),                     # radon (drift)
 P(1690, 75, (2.6, -14.7, -1.2), (1.6, 1.5, -1.9), sy=0.44, start=1660, dur=38, ip="SINE", ease="EASE_IN_OUT"),  # drift/orbit
 P(1721, 75, (3.2, -14.2, 0.8), (3.5, 1.0, 1.6), sy=0.40, start=1700, dur=30),                        # S18 fan
 P(1790, 75, (3.2, -14.2, 4.2), (3.5, 1.0, 4.9), sy=0.36, start=1752, dur=46, ip="SINE", ease="EASE_IN_OUT"),   # fly-up
 P(1832, 75, (3.2, -13.4, 3.4), (3.5, 1.0, 3.6), sy=0.40, start=1820, dur=28),                        # vent
 P(1861, 35, (0.5, -15.8, 2.5), (0.3, 2.6, 2.2), sy=0.36, start=1847, dur=30),                        # S19 tornado
 P(1915, 35, (0.45, -14.4, 1.3), (0.3, 2.6, 0.1), sy=0.44, start=1898, dur=36, ip="SINE", ease="EASE_IN_OUT"),
 P(1968, 50, (-0.2, -12.5, -0.85), (-0.4, 2.4, -1.85), sy=0.34, start=1947, dur=30),                  # S20 couch (medium)
 P(2009, 50, (0.5, -12.5, -0.85), (0.7, 2.8, -1.75), sy=0.34, start=1995, dur=30),                    # jars
 P(2040, 50, (0.3, -12.0, -0.9), (0.3, 2.2, -1.95), sy=0.36, start=2028, dur=30),                     # cat (medium: couch+shelf+cat)
]
CREEP = 0.03
vals = [(Vector(p["c"]), Vector(aim(p["c"], p["s"], p["lens"], p["sx"], p["sy"])), p["lens"]) for p in POSES]
starts = [p["start"] if p["start"] is not None else p["f"] - 10 for p in POSES]
def keycam(f, c, t, lens, ip, ease):
    K(rig, "location", f, tuple(c), ip=ip, ease=ease); K(tgt, "location", f, tuple(t), ip=ip, ease=ease)
    K(cam.data, "lens", f, lens, ip=ip, ease=ease)
prev = None
for i, p in enumerate(POSES):
    c, t, L = vals[i]; s = starts[i]
    nxt = starts[i + 1] if i + 1 < len(POSES) else 2101
    e = max(s + 3, min(s + p["dur"], nxt - 3))
    if prev is not None:
        pc, pt, pL = prev
        keycam(s, pc, pt, pL, p["ip"], p["ease"])         # move starts from the crept hold
    keycam(e, c, t, L, "LINEAR", "AUTO")                   # arrival -> linear micro-creep
    if i + 1 < len(POSES):
        nc, nt, nL = vals[i + 1]
        hold = max(0, starts[i + 1] - e)                        # creep must stay visible on long holds
        push = (t - c).normalized() * min(0.0035 * hold, 0.35)  # slow push-in along the view axis
        prev = (c + CREEP * (nc - c) + push, t + CREEP * (nt - t) + push, L + CREEP * (nL - L))
apply_interp()
# loop lock: frame 2200 == frame 1; B23 pull-back arrives ~2150 then eases into it
F1 = (Vector([fc_of(rig, "location", k).evaluate(1) for k in range(3)]),
      Vector([fc_of(tgt, "location", k).evaluate(1) for k in range(3)]), fc_of(cam.data, "lens", 0).evaluate(1))
lc, lt_, lL = vals[-1]
pc, pt, pL = lc + 0.04 * (F1[0] - lc), lt_ + 0.04 * (F1[1] - lt_), lL + 0.04 * (F1[2] - lL)
keycam(2101, pc, pt, pL, "QUART", "EASE_OUT")
keycam(2150, F1[0] + Vector((0, 0.35, -0.03)), F1[1], F1[2], "SINE", "EASE_OUT")
keycam(2200, F1[0], F1[1], F1[2], "LINEAR", "AUTO")
apply_interp()
for idb in (rig, tgt, cam.data):
    for fc in fcurves(idb): fc.extrapolation = "CONSTANT"
def noise(idb, path, idxs, f0, f1, scale, strength, blend_in=2, blend_out=10, phase=0):
    for k in idxs:
        fc = fc_of(idb, path, k); m = fc.modifiers.new("NOISE")
        m.scale, m.strength, m.phase, m.blend_type = scale, strength, phase + k * 13, "ADD"
        m.use_restricted_range = True; m.frame_start, m.frame_end = f0, f1; m.blend_in, m.blend_out = blend_in, blend_out
for f0, f1, st in ((20, 36, 0.25), (499, 517, 0.35), (1211, 1229, 0.30), (1861, 1881, 0.25)):       # scheduled impacts only
    noise(tgt, "location", (0, 2), f0, f1, 1.5, st, phase=f0)
for f0, f1 in ((940, 1190), (1389, 1460), (1947, 2100)):                                               # 50 mm breathing
    noise(rig, "location", (0, 2), f0, f1, 10.0, 0.015, blend_in=8, blend_out=8, phase=f0)
log("camera keyed", len(POSES), "poses | F1 cam", tuple(round(v, 2) for v in F1[0]), "lens", round(F1[2], 1))

# ====================================================================== 2. BUILD-ON EVENTS
# --- B01 pit carve (cutter grows down from above grade)
cut = OB["Cutter_Pit"]; set_origin(cut, (0.0, 2.95, 0.3))
K(cut, "scale", 1, (1, 1, 0.001), ip="CONSTANT"); K(cut, "scale", 14, (1, 1, 0.001), ip="EXPO", ease="EASE_OUT"); K(cut, "scale", 40, (1, 1, 1))
sc_ = OB["Cutter_SumpPit"]; set_origin(sc_, (2.45, 0.0, -2.45))
K(sc_, "scale", 1, (1, 1, 0.001), ip="CONSTANT"); K(sc_, "scale", 957, (1, 1, 0.001), ip="EXPO", ease="EASE_OUT"); K(sc_, "scale", 972, (1, 1, 1))
# --- B02 rain + mud slumps
FX = coll("05_FX")
me = bpy.data.meshes.new("FX_Rain"); bm = bmesh.new()
for _ in range(420):
    x, y, z = random.uniform(-7.5, 7.5), random.uniform(-1.5, 5.5), random.uniform(-4, 14)
    a = bm.verts.new((x - 0.004, y, z)); b = bm.verts.new((x + 0.004, y, z)); c = bm.verts.new((x + 0.004, y, z + 0.45)); d = bm.verts.new((x - 0.004, y, z + 0.45))
    bm.faces.new((a, b, c, d))
bm.to_mesh(me); bm.free()
rain = fresh("FX_Rain", me); link(rain, FX); rain.visible_shadow = False
rain.data.materials.append(mat("Mat_Rain", (0.75, 0.8, 0.85), 0.3, alpha=0.35))
K(rain, "location", 0, (0, 0, 0), ip="LINEAR"); K(rain, "location", 18, (0, 0, -9.0), ip="LINEAR")
for fc in fcurves(rain):
    if fc.data_path == "location": fc.modifiers.new("CYCLES")
appear_scale(rain, 118, 126, (1, 1, 1), ip="SINE", ease="EASE_OUT"); vanish_scale(rain, 198, 210, ip="SINE", ease="EASE_IN")
for n, s in (("Mud_Slump_R", 1), ("Mud_Slump_L", -1)):
    o = OB[n]; o.hide_render = False; o.hide_viewport = False; set_origin(o, (s * 3.99, 2.95, -1.9))
    K(o, "scale", 1, (0.001, 1, 1), ip="CONSTANT"); K(o, "scale", 150, (0.001, 1, 1), ip="EXPO", ease="EASE_OUT")
    K(o, "scale", 168, (1, 1, 1), ip="QUAD", ease="EASE_IN_OUT"); K(o, "scale", 186, (1, 1, 1), ip="QUAD", ease="EASE_IN"); K(o, "scale", 200, (0.001, 1, 1))
    ANIMATED.add(n)
# --- B03-B05 walls pour (sitting on pit floor), sink + tilt, footings slide under, walls lift level
walls = [OB["Wall_L"], OB["Wall_R"], OB["Wall_Back"]]
for w in walls:
    set_origin(w, (w.location.x, w.location.y, -2.6))
    K(w, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(w, "scale", 198 - 1, (0, 0, 0), ip="CONSTANT"); K(w, "scale", 198, (1, 1, 0.002), ip="EXPO", ease="EASE_OUT"); K(w, "scale", 214, (1, 1, 1))
    z0 = w.location.z
    K(w, "location", 1, (w.location.x, w.location.y, z0 - 0.30), idx=-1, ip="CONSTANT")
    K(w, "location", 262, (w.location.x, w.location.y, z0 - 0.30), ip="QUART", ease="EASE_OUT")
    K(w, "location", 278, (w.location.x, w.location.y, z0 - 0.40), ip="CONSTANT")
    K(w, "location", 369, (w.location.x, w.location.y, z0 - 0.40), ip="BACK", ease="EASE_OUT")
    K(w, "location", 383, (w.location.x, w.location.y, z0))
    tilt = {"Wall_L": (0, -0.035, 0), "Wall_R": (0, 0.035, 0), "Wall_Back": (-0.035, 0, 0)}[w.name]
    K(w, "rotation_euler", 262, (0, 0, 0), ip="QUART", ease="EASE_OUT"); K(w, "rotation_euler", 278, tilt, ip="CONSTANT")
    K(w, "rotation_euler", 369, tilt, ip="BACK", ease="EASE_OUT"); K(w, "rotation_euler", 383, (0, 0, 0))
    ANIMATED.add(w.name)
for n, off in (("Footing_R", (1.3, 0.03, 0)), ("Footing_L", (-1.3, 0.03, 0)), ("Footing_Back", (0, 1.6, 0))):
    o = OB[n]; L0 = Vector(o.location); hid = L0 + Vector(off)
    K(o, "location", 1, tuple(hid), ip="CONSTANT"); K(o, "location", 361, tuple(hid), ip="EXPO", ease="EASE_OUT")
    K(o, "location", 373, tuple(L0 + Vector((0, off[1], 0))), ip="CONSTANT"); K(o, "location", 374, tuple(L0))
    ANIMATED.add(n)
for n, f0, f1 in (("SubSlab_Gravel", 380, 390), ("Floor_Slab", 388, 402)):
    o = OB[n]; set_origin(o, (o.location.x, o.location.y, -2.9 if n == "SubSlab_Gravel" else -2.6))
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", f0 - 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", f0, (1, 1, 0.002), ip="QUART", ease="EASE_OUT"); K(o, "scale", f1, (1, 1, 1)); ANIMATED.add(n)
# --- B06 wet soil, invisible swap to bowed wall, bow + crack + dust
for mn in ("Mat_Soil_Strata", "Mat_Mud_Wet"):
    m = bpy.data.materials[mn]; N = m.node_tree.nodes; Lk = m.node_tree.links
    aom = next(n for n in N if n.type == "MIX" and n.blend_type == "MULTIPLY" and n.inputs[7].links and n.inputs[7].links[0].from_node.type == "AMBIENT_OCCLUSION")
    src = aom.inputs[6].links[0].from_socket
    geo = next(n for n in N if n.type == "NEW_GEOMETRY"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Position"], sep.inputs[0])
    wv = N.new("ShaderNodeValue"); wv.name = wv.label = "SOIL_WET"; wv.outputs[0].default_value = 0.0
    msk = N.new("ShaderNodeMapRange"); msk.inputs[1].default_value, msk.inputs[2].default_value = 3.3, 3.9; Lk.new(sep.outputs["X"], msk.inputs[0])
    mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; Lk.new(wv.outputs[0], mm.inputs[0]); Lk.new(msk.outputs[0], mm.inputs[1])
    dk = N.new("ShaderNodeMapRange"); dk.inputs[3].default_value, dk.inputs[4].default_value = 1.0, 0.6; Lk.new(mm.outputs[0], dk.inputs[0])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.blend_type = "MULTIPLY"; cm.inputs[0].default_value = 1.0
    Lk.new(src, cm.inputs[6]); Lk.new(dk.outputs[0], cm.inputs[7]); Lk.new(cm.outputs[2], aom.inputs[6])
    nt = m.node_tree; path = 'nodes["SOIL_WET"].outputs[0].default_value'
    K(nt, path, 1, 0.0, ip="CONSTANT"); K(nt, path, 485, 0.0, ip="SINE", ease="EASE_IN_OUT"); K(nt, path, 500, 1.0, ip="CONSTANT")
    K(nt, path, 870, 1.0, ip="SINE", ease="EASE_IN_OUT"); K(nt, path, 920, 0.35)
wb = OB["Wall_R_Bowed"]; wb.hide_render = False; wb.hide_viewport = False
if not wb.data.shape_keys:
    wb.shape_key_add(name="Basis"); kb = wb.shape_key_add(name="Bow")
    for v, kv in zip(wb.data.shape_keys.key_blocks["Basis"].data, wb.data.vertices):
        zz = (kv.co.z + 1.45) / 2.9; v.co.x = kv.co.x + 0.14 * math.sin(math.pi * zz)
    for v in wb.data.vertices:
        v.co = wb.data.shape_keys.key_blocks["Basis"].data[v.index].co
b = wb.modifiers.new("Bevel", "BEVEL"); b.width = 0.012; b.segments = 2; b.limit_method = "ANGLE"; b.harden_normals = True
wr = OB["Wall_R"]
K(wr, "scale", 479, (1, 1, 1), ip="CONSTANT"); K(wr, "scale", 480, (0, 0, 0), ip="CONSTANT")           # identical-geometry swap
K(wb, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(wb, "scale", 480, (1, 1, 1), ip="CONSTANT")
key = wb.data.shape_keys; kp = 'key_blocks["Bow"].value'
K(key, kp, 1, 0.0, ip="CONSTANT"); K(key, kp, 489, 0.0, ip="QUART", ease="EASE_OUT"); K(key, kp, 501, 1.0, ip="CONSTANT")
K(key, kp, 556, 1.0, ip="BACK", ease="EASE_OUT"); K(key, kp, 574, 0.0)
ANIMATED |= {"Wall_R_Bowed"}
for n in ("Crack_Wall_R_Face", "Crack_Wall_R_Inner"):
    o = OB[n]; o.hide_render = False; o.hide_viewport = False
    pts = [o.matrix_world @ v.co for v in o.data.vertices]; cz = min(p.z for p in pts)
    set_origin(o, (sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), cz))
    ax = (2,) if n.endswith("Face") else (1,)
    full = (1, 1, 1)
    K(o, "scale", 1, tuple(0.0 if a in ax else 1.0 for a in range(3)), ip="CONSTANT")
    K(o, "scale", 497, tuple(0.0 if a in ax else 1.0 for a in range(3)), ip="EXPO", ease="EASE_OUT"); K(o, "scale", 505, full, ip="CONSTANT")
    K(o, "scale", 560, full, ip="QUAD", ease="EASE_IN"); K(o, "scale", 572, (0, 0, 0))
    ANIMATED.add(n)
def volume_ball(name, loc, r, color, dens, coll_name="05_FX"):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r); bm.to_mesh(me); bm.free()
    o = fresh(name, me); link(o, coll(coll_name)); o.location = loc
    m = bpy.data.materials.new("Mat_" + name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL": N.remove(n)
    pv = N.new("ShaderNodeVolumePrincipled"); pv.name = "VOL"; pv.inputs["Color"].default_value = (*color, 1); pv.inputs["Density"].default_value = dens
    m.node_tree.links.new(pv.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Volume"])
    o.data.materials.append(m); return o, m
dust, dm = volume_ball("FX_Dust_Burst", (3.05, -0.25, -1.15), 0.45, (0.55, 0.45, 0.35), 0.0)
K(dust, "scale", 1, (0.15, 0.15, 0.15), ip="CONSTANT"); K(dust, "scale", 499, (0.15, 0.15, 0.15), ip="EXPO", ease="EASE_OUT"); K(dust, "scale", 514, (1.7, 1.2, 1.7))
dp = 'nodes["VOL"].inputs[2].default_value'
K(dm.node_tree, dp, 498, 0.0, ip="CONSTANT"); K(dm.node_tree, dp, 499, 0.9, ip="QUAD", ease="EASE_OUT"); K(dm.node_tree, dp, 528, 0.0)
# --- B07 X-ray walls + rebar drops in + tar sweeps down
xm = bpy.data.materials["Mat_Concrete_PH"].copy(); xm.name = "Mat_Concrete_Walls"
N = xm.node_tree.nodes; pr = principled(xm); xv = N.new("ShaderNodeValue"); xv.name = xv.label = "XRAY"; xv.outputs[0].default_value = 1.0
xm.node_tree.links.new(xv.outputs[0], pr.inputs["Alpha"])
try: xm.surface_render_method = "DITHERED"
except Exception: pass
for n in ("Wall_L", "Wall_R", "Wall_Back", "Wall_R_Bowed"): OB[n].data.materials[0] = xm
xp = 'nodes["XRAY"].outputs[0].default_value'
K(xm.node_tree, xp, 1, 1.0, ip="CONSTANT"); K(xm.node_tree, xp, 550, 1.0, ip="SINE", ease="EASE_IN_OUT"); K(xm.node_tree, xp, 558, 0.22, ip="CONSTANT")
K(xm.node_tree, xp, 586, 0.22, ip="SINE", ease="EASE_IN_OUT"); K(xm.node_tree, xp, 600, 1.0)
for n in ("Rebar_Grid_R", "Rebar_Grid_L", "Rebar_Grid_Back"):
    o = OB[n]; L0 = Vector(o.location)
    K(o, "location", 1, tuple(L0 + Vector((0, 0, 5.0))), ip="CONSTANT"); K(o, "location", 551, tuple(L0 + Vector((0, 0, 5.0))), ip="EXPO", ease="EASE_IN")
    K(o, "location", 561, tuple(L0 - Vector((0, 0, 0.03))), ip="SINE", ease="EASE_OUT"); K(o, "location", 565, tuple(L0))
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 550, (1, 1, 1), ip="CONSTANT")
    ANIMATED.add(n)
for n in ("Tar_Coat_R", "Tar_Coat_L", "Tar_Coat_Back"):
    o = OB[n]; set_origin(o, (o.location.x, o.location.y, 0.02))
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 645 - 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 645, (1, 1, 0.002), ip="QUART", ease="EASE_OUT"); K(o, "scale", 661, (1, 1, 1)); ANIMATED.add(n)
# --- B08-B10 groundwater (shader), gravel + drain, backfill
wm = bpy.data.materials["Mat_Water"].node_tree; wp = 'nodes["WATER_TOP_Z"].outputs[0].default_value'
for f, v, ip in ((1, -3.4, "CONSTANT"), (690, -3.4, "SINE"), (742, -2.2, "CONSTANT"), (868, -2.2, "SINE"), (905, -2.78, "CONSTANT"),
                 (912, -2.78, "SINE"), (930, -2.55, "CONSTANT"), (1005, -2.55, "SINE"), (1030, -2.85, "CONSTANT")):
    K(wm, wp, f, v, ip=ip, ease="EASE_IN_OUT")
for n in ("Gravel_Trench_R", "Gravel_Trench_L", "Gravel_Trench_Back"):
    o = OB[n]; set_origin(o, (o.location.x, o.location.y, -2.9))
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 814 - 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 814, (1, 1, 0.002), ip="QUART", ease="EASE_OUT"); K(o, "scale", 830, (1, 1, 1)); ANIMATED.add(n)
curve_draw(OB["French_Drain_Pipe"], 786, 808); ANIMATED.add("French_Drain_Pipe")
for n in ("Backfill_R", "Backfill_L", "Backfill_Back", "Lawn_Backfill_R", "Lawn_Backfill_L", "Lawn_Backfill_Back"):
    o = OB[n]; set_origin(o, (o.location.x, o.location.y, -2.35 if n.startswith("Backfill") else 0.0))
    f0 = 838 if n.startswith("Backfill") else 848
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", f0 - 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", f0, (1, 1, 0.002), ip="QUART", ease="EASE_OUT"); K(o, "scale", f0 + 12, (1, 1, 1)); ANIMATED.add(n)
for o in bpy.data.collections["T_Vegetation"].objects:      # grass clumps that sit on the backfill strips grow with it
    if o.name.startswith("Grass_Clump") and abs(o.location.x) < 4.0 and o.location.y < 6.0:
        appear_scale(o, 852, 862); ANIMATED.add(o.name)
# --- B11 sump: liner, pump drop + overshoot, float, discharge, check valve, lid, pit water, outlet jet
ln = OB["Sump_Pit_Liner"]; set_origin(ln, (2.45, 0.0, -2.5))
K(ln, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(ln, "scale", 960 - 1, (0, 0, 0), ip="CONSTANT"); K(ln, "scale", 960, (1, 1, 0.002), ip="QUART", ease="EASE_OUT"); K(ln, "scale", 973, (1, 1, 1)); ANIMATED.add(ln.name)
pe = empty("PUMP_DROP", (2.45, 0.17, -3.14), "P_Sump_Battery")
for n in ("Sump_Pump_Body", "Sump_Pump_Motor", "Sump_Pump_Float", "Sump_Float_Rod"): parent_keep(OB[n], pe); ANIMATED.add(n)
K(pe, "location", 1, (2.45, 0.17, 0.45), ip="CONSTANT"); K(pe, "location", 982, (2.45, 0.17, 0.45), ip="QUAD", ease="EASE_IN")
K(pe, "location", 992, (2.45, 0.17, -3.175), ip="SINE", ease="EASE_OUT"); K(pe, "location", 994, (2.45, 0.17, -3.125), ip="SINE", ease="EASE_IN_OUT"); K(pe, "location", 997, (2.45, 0.17, -3.14))
K(pe, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(pe, "scale", 981, (1, 1, 1), ip="CONSTANT")        # off-screen above, inside basement air
fl = OB["Sump_Pump_Float"]; fl0 = Vector(fl.location)
K(fl, "location", 1000, tuple(fl0), ip="BACK", ease="EASE_OUT"); K(fl, "location", 1008, tuple(fl0 + Vector((0, 0, 0.06))))
curve_draw(OB["Sump_Discharge_Pipe"], 1004, 1020, ip="SINE", ease="EASE_IN_OUT"); ANIMATED.add("Sump_Discharge_Pipe")
appear_scale(OB["Sump_Check_Valve"], 1010, 1016); ANIMATED.add("Sump_Check_Valve")
lid = OB["Sump_Lid"]; l0 = Vector(lid.location)
K(lid, "location", 1, tuple(l0 + Vector((0, 0, 1.8))), ip="CONSTANT"); K(lid, "location", 1036, tuple(l0 + Vector((0, 0, 1.8))), ip="EXPO", ease="EASE_OUT"); K(lid, "location", 1046, tuple(l0))
K(lid, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(lid, "scale", 1035, (1, 1, 1), ip="CONSTANT"); ANIMATED.add("Sump_Lid")
wmat = mat("Mat_Pit_Water", (0.12, 0.25, 0.36), 0.1, alpha=0.7)
pw = cyl("FX_Sump_Water", coll("P_Sump_Battery", "03_Props"), 0.292, -3.15, -2.52, (2.45, 0.0), wmat, seg=32, half=True)
set_origin(pw, (2.45, 0.0, -3.15)); pw.visible_shadow = False
K(pw, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(pw, "scale", 967, (0, 0, 0), ip="CONSTANT")
for f, v, ip in ((968, 0.002, "SINE"), (990, 0.35, "CONSTANT"), (1010, 0.35, "SINE"), (1024, 0.08, "CONSTANT"),
                 (1076, 0.08, "SINE"), (1103, 0.85, "CONSTANT"), (1174, 0.85, "SINE"), (1196, 0.12, "CONSTANT")):
    K(pw, "scale", f, (1, 1, v), ip=ip, ease="EASE_IN_OUT")
jet = cyl("FX_Outlet_Jet", FX, 0.045, 0.0, 0.5, (0, 0), wmat, seg=16, r_top=0.14)
jet.location = (6.22, 0.0, 0.14); jet.rotation_euler = (0, math.radians(80), 0); jet.visible_shadow = False
set_origin(jet, (6.22, 0.0, 0.14))
K(jet, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(jet, "scale", 1019, (0, 0, 0), ip="BACK", ease="EASE_OUT"); K(jet, "scale", 1026, (1, 1, 1), ip="CONSTANT")
K(jet, "scale", 1052, (1, 1, 1), ip="QUAD", ease="EASE_IN"); K(jet, "scale", 1062, (0, 0, 0))
# --- B12 lightning + power loss (pump key light dies), B13 battery slides in, wire draws, LED blinks
ld = bpy.data.lights.get("LGT_Lightning") or bpy.data.lights.new("LGT_Lightning", "SUN")
ld.use_temperature = True; ld.temperature = 9500; ld.angle = math.radians(2)
lo = OB.get("LGT_Lightning") or bpy.data.objects.new("LGT_Lightning", ld); link(lo, coll("06_Lighting")); lo.rotation_euler = (math.radians(25), math.radians(15), 0)
for f, v in ((1, 0), (1073, 0), (1075, 16), (1077, 3), (1079, 11), (1083, 0)): K(ld, "energy", f, v, ip="LINEAR")
sk = bpy.data.lights["LGT_Sump_Key"]; skv = sk.energy
for f, v, ip in ((1, 0, "CONSTANT"), (955, 0, "SINE"), (966, skv, "CONSTANT"), (1076, skv, "LINEAR"), (1079, skv * 0.12, "CONSTANT"),
                 (1172, skv * 0.12, "LINEAR"), (1176, skv, "CONSTANT"), (1325, skv, "SINE"), (1340, skv * 0.25, "CONSTANT")):
    K(sk, "energy", f, v, ip=ip, ease="EASE_IN_OUT")
be = empty("BATTERY_SLIDE", (1.71, 0.29, -2.5), "P_Sump_Battery")
for n in ("Battery_Box", "Battery_Lid", "Battery_LED", "Battery_Terminal_Pos", "Battery_Terminal_Neg"): parent_keep(OB[n], be); ANIMATED.add(n)
K(be, "location", 1, (0.2, 0.29, -2.5), ip="CONSTANT"); K(be, "location", 1161, (0.2, 0.29, -2.5), ip="BACK", ease="EASE_OUT"); K(be, "location", 1172, (1.71, 0.29, -2.5))
K(be, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(be, "scale", 1158, (0, 0, 0), ip="QUAD", ease="EASE_OUT"); K(be, "scale", 1164, (1, 1, 1))
curve_draw(OB["Battery_Wire"], 1172, 1186); ANIMATED.add("Battery_Wire")
ledm = bpy.data.materials["Mat_LED_Green"].node_tree; lp = 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value'
pn = principled(bpy.data.materials["Mat_LED_Green"]); lp = f'nodes["{pn.name}"].inputs["Emission Strength"].default_value'
for f, v in ((1, 0), (1172, 8), (1176, 0), (1180, 8), (1184, 0), (1188, 8), (1192, 0), (1196, 8)): K(ledm, lp, f, v, ip="CONSTANT")
# --- B14 house drop + settle + ceiling dust
he = empty("HOUSE_DROP", (0.0, 2.6, 0.3), "P_House")
house_objs = [o for c in ("P_House", "P_House_Shingles_Detach") for o in bpy.data.collections[c].objects if o.parent is None and o != he]
for o in house_objs: parent_keep(o, he); ANIMATED.add(o.name)
for n in ("Cutter_StairOpening", "Cutter_Door", "Cutter_Win_L", "Cutter_Win_R", "Cutter_DoorPanel_1", "Cutter_DoorPanel_2", "Cutter_DoorPanel_3", "Cutter_DoorPanel_4"):
    if OB.get(n): parent_keep(OB[n], he)
K(he, "location", 1, (0, 2.6, 16.3), ip="CONSTANT"); K(he, "location", 1199, (0, 2.6, 16.3), ip="QUAD", ease="EASE_IN")
K(he, "location", 1211, (0, 2.6, 0.26), ip="SINE", ease="EASE_OUT"); K(he, "location", 1214, (0, 2.6, 0.32), ip="SINE", ease="EASE_IN_OUT")
K(he, "location", 1218, (0, 2.6, 0.29), ip="SINE", ease="EASE_IN_OUT"); K(he, "location", 1222, (0, 2.6, 0.3))
K(he, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(he, "scale", 1198, (1, 1, 1), ip="CONSTANT")
me = bpy.data.meshes.new("FX_Ceiling_Dust"); bm = bmesh.new()
for _ in range(140):
    m4 = Matrix.Translation((random.uniform(-2.8, 2.8), random.uniform(0.2, 4.8), random.uniform(0.12, 0.28)))
    bmesh.ops.create_cube(bm, size=random.uniform(0.008, 0.018), matrix=m4)
bm.to_mesh(me); bm.free()
du = fresh("FX_Ceiling_Dust", me); link(du, FX); du.data.materials.append(mat("Mat_Dust", (0.55, 0.47, 0.38), 0.95))
K(du, "location", 1, (0, 0, 0), ip="CONSTANT"); K(du, "location", 1212, (0, 0, 0), ip="QUAD", ease="EASE_IN"); K(du, "location", 1252, (0, 0, -2.6))
K(du, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(du, "scale", 1211, (0, 0, 0), ip="LINEAR"); K(du, "scale", 1213, (1, 1, 1), ip="CONSTANT")
K(du, "scale", 1246, (1, 1, 1), ip="LINEAR"); K(du, "scale", 1252, (0, 0, 0))
# --- B15 radon PVC grows, fan + straps + cap pop on
curve_draw(OB["Radon_Pipe_Interior"], 1240, 1250, ip="SINE", ease="EASE_IN_OUT"); curve_draw(OB["Radon_Pipe_Exterior"], 1248, 1262, ip="SINE", ease="EASE_IN_OUT")
for o in bpy.data.collections["P_Radon"].objects:
    ANIMATED.add(o.name)
    if o.type == "MESH": appear_scale(o, 1258, 1266)
rot = cyl("Radon_Fan_Rotor_Band", coll("P_Radon", "03_Props"), 0.146, 1.56, 1.64, (3.5, 1.0), mat("Mat_Fan_Band", (0.12, 0.12, 0.13), 0.5), seg=6)
appear_scale(rot, 1262, 1268, (1, 1, 1))
K(rot, "rotation_euler", 1721, (0, 0, 0), ip="QUAD", ease="EASE_IN"); K(rot, "rotation_euler", 1760, (0, 0, math.radians(1440)), ip="LINEAR")
K(rot, "rotation_euler", 1790, (0, 0, math.radians(3240)), ip="LINEAR")
for fc in fcurves(rot):
    if fc.data_path == "rotation_euler": fc.extrapolation = "LINEAR"
# --- B16 pitch black (world + sun down, faint cool rim stays), B17 lamp swing + flicker, stairs build
wnt = sc.world.node_tree; bgn = next(n for n in wnt.nodes if n.type == "BACKGROUND"); wv = bgn.inputs["Strength"].default_value
wpth = f'nodes["{bgn.name}"].inputs[1].default_value'
sun = bpy.data.lights["LGT_Sun_Overcast"]; sv = sun.energy
for f, a, ip in ((1, 1.0, "CONSTANT"), (1328, 1.0, "SINE"), (1340, 0.3, "CONSTANT"), (1418, 0.3, "SINE"), (1445, 1.0, "CONSTANT")):
    K(wnt, wpth, f, wv * a, ip=ip, ease="EASE_IN_OUT"); K(sun, "energy", f, sv * a, ip=ip, ease="EASE_IN_OUT")
lx, ly = -0.4, 2.2
le = empty("LAMP_SWING", (lx, ly, 0.3), "P_Interior")
for n in ("ShopLamp_Cord", "ShopLamp_Shade", "ShopLamp_Bulb", "LGT_ShopLamp"): parent_keep(OB[n], le); ANIMATED.add(n)
K(le, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(le, "scale", 1405, (0, 0, 0), ip="SINE", ease="EASE_OUT"); K(le, "scale", 1411, (1, 1, 1))
for f, a in ((1405, 55), (1417, -9), (1425, 5), (1432, -2), (1440, 0)):
    K(le, "rotation_euler", f, (math.radians(a), 0, 0), ip="SINE", ease="EASE_IN_OUT")
lamp = bpy.data.lights["LGT_ShopLamp"]; lv = lamp.energy; bnc = bpy.data.lights["LGT_Basement_Bounce_Warm"]; bv = bnc.energy
bulb = bpy.data.materials["Mat_Lamp_Bulb"]; bpn = principled(bulb); bpth = f'nodes["{bpn.name}"].inputs["Emission Strength"].default_value'; bev = bpn.inputs["Emission Strength"].default_value
for f, a in ((1, 0), (1416, 0), (1417, 1.0), (1419, 0.2), (1421, 0.9), (1423, 0.35), (1426, 1.0), (1429, 0.7), (1432, 1.0)):
    K(lamp, "energy", f, lv * a, ip="CONSTANT"); K(bulb.node_tree, bpth, f, bev * a, ip="CONSTANT")
K(bnc, "energy", 1, 0, ip="CONSTANT"); K(bnc, "energy", 1417, 0, ip="SINE", ease="EASE_OUT"); K(bnc, "energy", 1436, bv)
for n in ("Stair_Stringer_Front", "Stair_Stringer_Back", "Stair_Header"): appear_scale(OB[n], 1430, 1440); ANIMATED.add(n)
for i in range(14):
    for kind in ("Tread", "Riser"):
        o = OB[f"Stair_{kind}_{i+1:02d}"]; f0 = 1432 + 2 * i
        L0 = Vector(o.location)
        K(o, "location", 1, tuple(L0 + Vector((0, 0, 0.35))), ip="CONSTANT"); K(o, "location", f0, tuple(L0 + Vector((0, 0, 0.35))), ip="BACK", ease="EASE_OUT"); K(o, "location", f0 + 8, tuple(L0))
        appear_scale(o, f0, f0 + 5, ip="SINE", ease="EASE_OUT"); ANIMATED.add(o.name)
# --- B19 radon haze seeps through slab cracks; B20 fan sucks it out, puff above roof
me = bpy.data.meshes.new("FX_Slab_Cracks"); bm = bmesh.new()
for (x0, y0) in ((-1.6, 1.2), (0.4, 2.8), (1.6, 1.6), (-0.6, 3.6)):
    p = Vector((x0, y0, -2.497)); ang = random.uniform(0, 3.14)
    for k in range(6):
        q = p + Vector((math.cos(ang) * 0.18, math.sin(ang) * 0.18, 0)); ang += random.uniform(-0.8, 0.8)
        d = (q - p).normalized(); nrm = Vector((-d.y, d.x, 0)) * 0.006
        bm.faces.new((bm.verts.new(p - nrm), bm.verts.new(q - nrm), bm.verts.new(q + nrm), bm.verts.new(p + nrm))); p = q
bm.to_mesh(me); bm.free()
cr = fresh("FX_Slab_Cracks", me); link(cr, FX); cr.data.materials.append(bpy.data.materials["Mat_Crack"])
set_origin(cr, (0.0, 2.4, -2.497)); appear_scale(cr, 1548, 1558, (1, 1, 1), ip="EXPO", ease="EASE_OUT")
hz = box("FX_Radon_Haze", FX, -2.9, 2.9, 0.15, 4.85, -2.5, -0.25, None, 0.0)
hm = bpy.data.materials.new("Mat_Radon_Haze"); hm.use_nodes = True; N = hm.node_tree.nodes
for n in list(N):
    if n.type != "OUTPUT_MATERIAL": N.remove(n)
pv = N.new("ShaderNodeVolumePrincipled"); pv.name = "VOL"; pv.inputs["Color"].default_value = (0.42, 0.78, 0.38, 1); pv.inputs["Density"].default_value = 0.0
pv.inputs["Anisotropy"].default_value = 0.3
hm.node_tree.links.new(pv.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Volume"]); hz.data.materials.append(hm)
set_origin(hz, (0.0, 2.5, -2.5))
hd = 'nodes["VOL"].inputs[2].default_value'
for f, v, ip in ((1, 0.0, "CONSTANT"), (1556, 0.0, "SINE"), (1600, 0.28, "CONSTANT"), (1735, 0.28, "SINE"), (1790, 0.0, "CONSTANT")):
    K(hm.node_tree, hd, f, v, ip=ip, ease="EASE_IN_OUT")
for f, v, ip in ((1, 0.05, "CONSTANT"), (1560, 0.05, "SINE"), (1627, 1.0, "CONSTANT"), (1735, 1.0, "SINE"), (1790, 0.05, "CONSTANT")):
    K(hz, "scale", f, (1, 1, v), ip=ip, ease="EASE_IN_OUT")
puff, pm = volume_ball("FX_Radon_Puff", (3.5, 1.0, 5.45), 0.6, (0.55, 0.66, 0.52), 0.0)
K(puff, "scale", 1, (0.1, 0.1, 0.1), ip="CONSTANT"); K(puff, "scale", 1784, (0.1, 0.1, 0.1), ip="EXPO", ease="EASE_OUT"); K(puff, "scale", 1806, (1.6, 1.6, 2.0))
K(pm.node_tree, dp, 1783, 0.0, ip="CONSTANT"); K(pm.node_tree, dp, 1784, 0.5, ip="SINE", ease="EASE_IN"); K(pm.node_tree, dp, 1830, 0.0)
# --- B21 tornado drift behind house, shingles tear off
fu, fm = OB["FX_Tornado_Funnel"], OB["FX_Tornado_Mist"]
for o in (fu, fm):
    L0 = Vector(o.location); dx = L0.x - (-26.0)
    for f, x, z, ip in ((1, -26, -4, "CONSTANT"), (110, -26, -4, "SINE"), (150, -26, -70, "CONSTANT"), (1812, -40, -70, "CONSTANT"),
                        (1813, -40, -70, "SINE"), (1846, -40, 2.0, "LINEAR"), (2200, -18, 3.0, "LINEAR")):
        K(o, "location", f, (x + dx, L0.y, z + (L0.z - (-4.0))), ip=ip, ease="EASE_IN_OUT")
for o in bpy.data.collections["P_House_Shingles_Detach"].objects:
    fs = 1861 + random.randint(0, 14); L0 = Vector(o.location); R0 = Vector(o.rotation_euler)
    fly = L0 + Vector((random.uniform(6, 13), random.uniform(4, 10), random.uniform(4, 9)))
    K(o, "location", fs, tuple(L0), ip="SINE", ease="EASE_IN"); K(o, "location", fs + 4, tuple(L0 + Vector((0.05, 0.05, 0.12))), ip="QUAD", ease="EASE_IN")
    K(o, "location", fs + 26, tuple(fly))
    K(o, "rotation_euler", fs + 2, tuple(R0), ip="QUAD", ease="EASE_IN")
    K(o, "rotation_euler", fs + 26, tuple(R0 + Vector((random.uniform(4, 9), random.uniform(-6, 6), random.uniform(-6, 6)))))
    K(o, "scale", fs + 22, (1, 1, 1), ip="QUAD", ease="EASE_IN"); K(o, "scale", fs + 27, (0, 0, 0))
# --- B22 couch drop + squish, shelf grows, jars pop, cat lands + breathing
ac = OB["ANCHOR_Couch"]; c0 = Vector(ac.location)
K(ac, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(ac, "scale", 1957, (1, 1, 1), ip="CONSTANT")
K(ac, "location", 1, tuple(c0 + Vector((0, 0, 1.3))), ip="CONSTANT"); K(ac, "location", 1958, tuple(c0 + Vector((0, 0, 1.3))), ip="QUAD", ease="EASE_IN"); K(ac, "location", 1968, tuple(c0))
for f, s in ((1968, (1, 1, 1)), (1970, (1.04, 1.04, 0.9)), (1973, (0.99, 0.99, 1.03)), (1976, (1, 1, 1))):
    K(ac, "scale", f, s, ip="SINE", ease="EASE_IN_OUT")
ash = OB["ANCHOR_Shelf"]; appear_scale(ash, 1994, 2003, (1, 1, 1), ip="BACK", ease="EASE_OUT")
jars = sorted([o for o in OB if o.name.startswith("PROP_JamJar_") and o.name != "PROP_JamJar_Master"], key=lambda o: o.name)
for i, j in enumerate(jars):
    f0 = 2002 + 2 * i; s = tuple(j.scale)
    K(j, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(j, "scale", f0, (0, 0, 0), ip="BACK", ease="EASE_OUT"); K(j, "scale", f0 + 7, s); ANIMATED.add(j.name)
acat = OB["ANCHOR_Cat"]; k0 = Vector(acat.location)
K(acat, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(acat, "scale", 2029, (1, 1, 1), ip="CONSTANT")
K(acat, "location", 1, tuple(k0 + Vector((0, 0, 0.9))), ip="CONSTANT"); K(acat, "location", 2030, tuple(k0 + Vector((0, 0, 0.9))), ip="QUAD", ease="EASE_IN")
K(acat, "location", 2040, tuple(k0))
for f, s in ((2040, (1.06, 1.06, 0.86)), (2043, (0.98, 0.98, 1.05)), (2047, (1, 1, 1))): K(acat, "scale", f, s, ip="SINE", ease="EASE_IN_OUT")
for o in bpy.data.objects:
    if o.name.startswith(("CHAR_Cat", "PROP_Couch", "PROP_Shelf")): ANIMATED.add(o.name)
br = [o for o in OB if o.name.startswith("CHAR_Cat")]
for o in br:
    K(o, "scale", 2048, (1, 1, 1), ip="SINE", ease="EASE_IN_OUT"); K(o, "scale", 2070, (1.012, 1.012, 1.035), ip="SINE", ease="EASE_IN_OUT"); K(o, "scale", 2092, (1, 1, 1), ip="SINE", ease="EASE_IN_OUT")
    for fc in fcurves(o):
        if fc.data_path == "scale":
            m = fc.modifiers.new("CYCLES"); m.use_restricted_range = True; m.frame_start, m.frame_end = 2048, 2300

# ====================================================================== 3. GRAPHIC OVERLAYS
GR = coll("05_FX_Graphics", "05_FX")
peach = bpy.data.materials.get("Mat_Highlight_Peach") or mat("Mat_Highlight_Peach", (0.80, 0.40, 0.20), 0.4, emit=(0.96, 0.45, 0.20), estr=1.6)
def outline(name, plane_y, x0, x1, z0, z1, f, r=0.06):
    pts = []
    for (cx, cz, a0) in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180), (x1 - r, z0 + r, 270)):
        for k in range(5):
            a = math.radians(a0 + k * 22.5); pts.append((cx + r * math.cos(a), plane_y, cz + r * math.sin(a)))
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.02; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for p_, q in zip(sp.points, pts): p_.co = (*q, 1)
    o = fresh(name, cu); link(o, GR); cu.materials.append(peach); o.visible_shadow = False
    cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = "SPLINE"
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", f - 3, (1, 1, 1), ip="CONSTANT"); K(o, "scale", f + 50, (0, 0, 0), ip="CONSTANT")
    K(cu, "bevel_factor_end", 1, 0.0, ip="CONSTANT"); K(cu, "bevel_factor_end", f - 2, 0.0, ip="QUART", ease="EASE_OUT"); K(cu, "bevel_factor_end", f + 12, 1.0)
    K(cu, "bevel_factor_start", 1, 0.0, ip="CONSTANT"); K(cu, "bevel_factor_start", f + 38, 0.0, ip="QUART", ease="EASE_IN"); K(cu, "bevel_factor_start", f + 48, 1.0)
outline("OUT_Footing", -0.04, 2.70, 3.55, -2.96, -2.54, 409)
outline("OUT_FrenchDrain", -0.04, 3.43, 4.00, -2.96, -2.29, 861)
outline("OUT_SumpPump", -0.04, 2.08, 2.82, -3.22, -2.42, 1024)
outline("OUT_RadonVent", 0.80, 3.30, 3.70, 0.30, 5.30, 1832, r=0.1)
# stat pop (camera-parented, 16-24 % from top, during S05 35 mm)
fontp = "C:/Windows/Fonts/ariblk.ttf"
fnt = bpy.data.fonts.load(fontp, check_existing=True)
spop = empty("STAT_POP", (0, 0, 0), "05_FX_Graphics"); spop.parent = cam
d = 4.0; vh = d * math.tan(math.atan(18 / 35)); y_loc = (0.5 - 0.20) * 2 * vh
spop.location = (0, y_loc, -d); spop.rotation_euler = (0, 0, 0)
def text(name, body, m, z_off, offset=0.0):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.font = fnt; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.size = 0.42; cu.extrude = 0.02; cu.bevel_depth = 0.006; cu.offset = offset
    o = fresh(name, cu); link(o, GR); o.parent = spop; o.location = (0, 0, z_off); cu.materials.append(m); o.visible_shadow = False
    return o
yel = mat("Mat_Stat_Yellow", (0.8, 0.62, 0.06), 0.35, emit=(1.0, 0.78, 0.1), estr=2.2)
dark = mat("Mat_Stat_Outline", (0.03, 0.025, 0.02), 0.6)
t1 = text("STAT_40TONS", "40 TONS", yel, 0.0); t2 = text("STAT_40TONS_Outline", "40 TONS", dark, -0.03, offset=0.025)
bpy.context.view_layer.update()
w_target = 2 * d * math.tan(math.atan(18 * AR / 35)) * 0.62
sfac = w_target / max(t2.dimensions.x, 1e-3)
K(spop, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(spop, "scale", 491, (0, 0, 0), ip="BACK", ease="EASE_OUT"); K(spop, "scale", 499, (sfac,) * 3, ip="CONSTANT")
K(spop, "scale", 522, (sfac,) * 3, ip="BACK", ease="EASE_IN"); K(spop, "scale", 528, (0, 0, 0))
# arrows
def arrow(name, mt, L=0.42, w=0.07, hl=0.2, hw=0.2, t=0.05):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, L / 2)) @ Matrix.Diagonal((w, t, L, 1)))
    v = [bm.verts.new(p) for p in ((-hw / 2, -t / 2, L), (hw / 2, -t / 2, L), (0, -t / 2, L + hl), (-hw / 2, t / 2, L), (hw / 2, t / 2, L), (0, t / 2, L + hl))]
    for f in ((v[0], v[1], v[2]), (v[5], v[4], v[3]), (v[0], v[3], v[4], v[1]), (v[1], v[4], v[5], v[2]), (v[2], v[5], v[3], v[0])): bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.translate(bm, vec=(0, 0, -(L + hl) / 2), verts=bm.verts)
    bm.to_mesh(me); bm.free()
    o = fresh(name, me); link(o, GR); o.data.materials.append(mt); o.visible_shadow = False
    bv = o.modifiers.new("Bevel", "BEVEL"); bv.width = 0.008; bv.segments = 2
    return o
white = mat("Mat_Arrow_White", (0.8, 0.8, 0.8), 0.45, emit=(1, 1, 1), estr=0.6)
blue = mat("Mat_Arrow_PaleBlue", (0.35, 0.65, 0.8), 0.45, emit=(0.35, 0.69, 1.0), estr=0.9)
def arrow_run(name, mt, rot, p0, p1, f_in, f_out, cycles=1, s=1.0):
    a = arrow(name, mt); a.rotation_euler = rot
    K(a, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(a, "scale", f_in, (0, 0, 0), ip="BACK", ease="EASE_OUT"); K(a, "scale", f_in + 6, (s,) * 3, ip="CONSTANT")
    K(a, "scale", f_out - 6, (s,) * 3, ip="QUAD", ease="EASE_IN"); K(a, "scale", f_out, (0, 0, 0))
    span = (f_out - f_in) / cycles
    for c in range(cycles):
        fa = f_in + c * span; fb = fa + span - 1
        K(a, "location", round(fa), p0, ip="EXPO" if cycles == 1 else "SINE", ease="EASE_OUT" if cycles == 1 else "EASE_IN_OUT"); K(a, "location", round(fb), p1, ip="CONSTANT")
for i, z in enumerate((-0.75, -1.2, -1.65)):          # B06 pressure arrows (soil -> wall)
    arrow_run(f"ARW_Pressure_{i+1}", white, (0, math.radians(-90), 0), (5.3, -0.09, z), (4.15, -0.09, z), 486 + 2 * i, 528, s=1.2)
for i, x in enumerate((4.45, 5.15, 5.85)):            # B08 seepage (pale blue, down)
    arrow_run(f"ARW_Seep_{i+1}", blue, (math.radians(180), 0, 0), (x, -0.09, -0.55), (x, -0.09, -1.85), 696 + 4 * i, 762, cycles=2)
for i in range(2):                                     # B11 discharge (white, up the riser)
    arrow_run(f"ARW_Discharge_{i+1}", white, (0, 0, 0), (2.5, -0.06, -2.35), (2.5, -0.06, -1.0), 1010 + 8 * i, 1046, cycles=1, s=0.8)
for i in range(3):                                     # B20 radon suction (white, up the stack)
    arrow_run(f"ARW_Radon_{i+1}", white, (0, 0, 0), (3.5, 0.78, 0.9), (3.5, 0.78, 4.6), 1726 + 10 * i, 1798, cycles=1)
apply_interp()

# ====================================================================== sanity: every build object starts hidden
missing = []
for cn in ("P_Foundation", "P_Water_Drain", "P_Sump_Battery", "P_House", "P_House_Shingles_Detach", "P_Radon", "P_Interior", "P_Charm_Props", "04_Characters"):
    for o in bpy.data.collections[cn].all_objects:
        if o.type in ("EMPTY",) or o.name == "PROP_JamJar_Master": continue
        par_anim = o.parent and o.parent.animation_data
        if not (o.animation_data or (o.type == "CURVE" and o.data.animation_data) or par_anim or o.name in ANIMATED):
            missing.append(o.name)
log("objects without a build animation:", missing[:20], len(missing))
# production settings (saved)
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
sc.eevee.taa_render_samples = 64; sc.eevee.use_raytracing = True; sc.eevee.ray_tracing_options.resolution_scale = "2"
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "IMAGE"
r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"
sc.camera = cam; sc.frame_set(1)
bpy.ops.wm.save_mainfile(); log("SAVED", bpy.data.filepath)
