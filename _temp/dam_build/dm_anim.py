"""Gate 4: the 8-beat story timeline baked as keyframes on dam.blend (1..1560 @ 30 fps, synced to dam_vo.wav).
blender -b dam.blend --python dm_anim.py   (re-runnable: every animated channel is rewritten from scratch)
Beat frames come from _temp/dam_timestamps.json; every move is keyed to a word."""
import bpy, bmesh, math, random, json, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_layout as L, dm_keys as K, dm_village as V
from dm_hero import POLES

sc = bpy.context.scene; OB = bpy.data.objects
TS = json.load(open(os.path.join(HERE, "..", "dam_timestamps.json")))
N = int(TS["N"])
BEAT = {b["id"]: (b["frame_start"], b["frame_end"]) for b in TS["beats"]}
T = 2 * math.pi


def ob(n): return OB[n]
def obs(prefix): return sorted([o for o in OB if o.name.startswith(prefix) and not o.name.endswith("_src")], key=lambda o: o.name)


def set_origin(o, pivot):
    """move the object origin to pivot without moving the geometry (objects are built with identity transforms)."""
    pivot = Vector(pivot)
    mw = o.matrix_basis.copy() if o.parent is None else o.matrix_world.copy()   # g4fix: matrix_world can be stale after load
    if o.data is not None and hasattr(o.data, "transform"):
        o.data.transform(Matrix.Translation(-(mw.inverted() @ pivot)))
    o.location = pivot


def clear_anim(o):
    if o.animation_data: o.animation_data_clear()
    if getattr(o, "data", None) is not None and getattr(o.data, "shape_keys", None) is not None and o.data.shape_keys.animation_data:
        o.data.shape_keys.animation_data_clear()


def shape_key(o, name, delta_fn):
    me = o.data
    if me.shape_keys is None: o.shape_key_add(name="Basis", from_mix=False)
    kb = me.shape_keys.key_blocks.get(name) or o.shape_key_add(name=name, from_mix=False)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    kb.data.foreach_set("co", (co + delta_fn(co)).astype(np.float32).ravel())
    return kb


def point_attr(o, name, vals):
    me = o.data; a = me.attributes.get(name) or me.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", np.asarray(vals, np.float32))


def split_region(o, name, test):
    """move faces whose verts all pass test(co) into a new object (same materials, identity transform)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    sel = [f for f in bm.faces if all(test(v.co) for v in f.verts)]
    nb = bmesh.new()
    if sel:
        tmp = o.data.copy(); b2 = bmesh.new(); b2.from_mesh(tmp)
        keep = {f.index for f in sel}
        bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in keep], context="FACES")
        me2 = bpy.data.meshes.get(name) or bpy.data.meshes.new(name); b2.to_mesh(me2); b2.free(); bpy.data.meshes.remove(tmp)
        bmesh.ops.delete(bm, geom=sel, context="FACES"); bm.to_mesh(o.data)
        for m in o.data.materials:
            if m.name not in [x.name for x in me2.materials if x]: pass
        me2.materials.clear()
        for m in o.data.materials: me2.materials.append(m)
        old = OB.get(name)
        if old: bpy.data.objects.remove(old, do_unlink=True)
        n = bpy.data.objects.new(name, me2)
        for c in o.users_collection: c.objects.link(n)
        bm.free(); nb.free()
        return n
    bm.free(); nb.free(); return None


def level_clamp(o, level0):
    """GN modifier: section top verts follow 'Level' (clamped to each column's bottom 'zt')."""
    ng = bpy.data.node_groups.get("GN_LevelClamp")
    if ng is None:
        ng = bpy.data.node_groups.new("GN_LevelClamp", "GeometryNodeTree")
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Level", in_out="INPUT", socket_type="NodeSocketFloat")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        Nn, Lk = ng.nodes, ng.links.new
        gi = Nn.new("NodeGroupInput"); go = Nn.new("NodeGroupOutput")
        pos = Nn.new("GeometryNodeInputPosition"); sp = Nn.new("ShaderNodeSeparateXYZ"); Lk(pos.outputs[0], sp.inputs[0])
        zt = Nn.new("GeometryNodeInputNamedAttribute"); zt.data_type = "FLOAT"; zt.inputs["Name"].default_value = "zt"
        mn = Nn.new("ShaderNodeMath"); mn.operation = "MINIMUM"; Lk(sp.outputs[2], mn.inputs[0]); Lk(gi.outputs[1], mn.inputs[1])
        mx = Nn.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; Lk(mn.outputs[0], mx.inputs[0]); Lk(zt.outputs[0], mx.inputs[1])
        cb = Nn.new("ShaderNodeCombineXYZ"); Lk(sp.outputs[0], cb.inputs[0]); Lk(sp.outputs[1], cb.inputs[1]); Lk(mx.outputs[0], cb.inputs[2])
        st = Nn.new("GeometryNodeSetPosition"); Lk(gi.outputs[0], st.inputs["Geometry"]); Lk(cb.outputs[0], st.inputs["Position"])
        Lk(st.outputs[0], go.inputs[0])
    md = o.modifiers.get("LevelClamp") or o.modifiers.new("LevelClamp", "NODES"); md.node_group = ng
    sock = next(i.identifier for i in ng.interface.items_tree if getattr(i, "name", "") == "Level" and i.in_out == "INPUT")
    try:
        getattr(md.properties.inputs, sock).value = float(level0)          # Blender 5.2+ modifier interface
        return f'modifiers["LevelClamp"].properties.inputs.{sock}.value'
    except AttributeError:
        md[sock] = float(level0)
        return f'modifiers["LevelClamp"]["{sock}"]'


def S(f): return float(f)


# =============================================================================== reset
bpy.context.view_layer.update()          # g4fix: matrix_world is stale after load -> set_origin used identity (wheel bug)
import dm_camrig as CR_
sc.frame_start, sc.frame_end = 1, N; sc.render.fps = 30; sc.render.fps_base = 1.0
for o in list(OB):
    clear_anim(o)
    if o.type == "LIGHT" and o.data.animation_data: o.data.animation_data_clear()
if sc.animation_data: sc.animation_data_clear()

# =============================================================================== B1: boulders slam in (f12-f90)
_CX = np.arange(-0.5, 6.01, 0.1); _CY = np.arange(0.0, 4.01, 0.1)
_CC = np.array([_CY[int(np.argmin([float(L.h_at(x, y)) for y in _CY]))] for x in _CX])
_CC = np.convolve(np.pad(_CC, 3, mode="edge"), np.ones(7) / 7, mode="valid")
def chan_y(x): return float(np.interp(x, _CX, _CC))            # river channel centre-line (lowest bed) at x
ORDER = [5, 0, 7, 1, 2, 6, 3, 4]
IMPACT = {k: 13 + 11 * i for i, k in enumerate(ORDER)}            # f13 ... f90
rnd = random.Random(21)
for k, f0 in IMPACT.items():
    e = ob(f"HERO_Boulder_{k}"); rest = e.location.copy(); rr = e.rotation_euler.copy()
    ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3))).normalized(); spin = rnd.uniform(0.5, 0.9)
    fr, lx, ly, lz, rx, ry, rz = [], [], [], [], [], [], []
    def push(f, p, r): fr.append(f); lx.append(p.x); ly.append(p.y); lz.append(p.z); rx.append(r.x); ry.append(r.y); rz.append(r.z)
    H0 = 1.9
    if k == ORDER[0]:                                                   # boulder #1: already plunging on frame 1 (loop pose)
        P0 = CR_.screen_point(CR_.PV_POSE, 0.40, 0.62, 5.0)
    for f in range(1 if k == ORDER[0] else f0 - 10, f0 + 7):
        if f <= f0 and k == ORDER[0]:
            t = (f - 1) / float(f0 - 1); hz = t                                    # sweeps over the bend, then plunges
            p_ = P0.lerp(rest, hz); z = P0.z + (rest.z - P0.z) * t * t
            q = rr.to_quaternion() @ __import__("mathutils").Quaternion(ax, 2.5 * (1 - t))
            push(f, Vector((p_.x, p_.y, z)), q.to_euler("XYZ", rr)); continue
        if f <= f0:
            t = (f - (f0 - 10)) / 10.0; z = rest.z + H0 * (1 - t * t)                 # accelerating fall
            a = spin * (1 - t)
        else:
            u = f - f0; z = rest.z - 0.05 * math.exp(-0.6 * u) * math.cos(1.3 * u) * (1 if u < 7 else 0); a = 0.0   # bed thump + settle
        q = rr.to_quaternion() @ __import__("mathutils").Quaternion(ax, a)
        push(f, Vector((rest.x, rest.y, z)), q.to_euler("XYZ", rr))
    # B3 washout: tumble downstream and get buried (f444 + stagger)
    w0 = 444 + 3 * ORDER.index(k); dx = rnd.uniform(1.6, 3.4); turns = rnd.uniform(1.2, 2.2) * (1 if rnd.random() < 0.5 else -1)
    lane = rnd.uniform(-0.35, 0.35)
    push(w0 - 1, rest, rr)
    for f in range(w0, 513):
        t = min(1.0, (f - w0) / 44.0); e_ = 1 - (1 - t) ** 2.2
        x = rest.x + dx * e_                                                    # tumble DOWN the channel (it bends to +y)
        y = rest.y + (chan_y(x) + lane - rest.y) * L.smooth(0.0, 0.5, e_) + 0.12 * math.sin(e_ * 3 + k)
        zb = float(L.h_at(x, y)); bury = 0.9 * L.smooth(0.55, 1.0, t)
        z = zb + (rest.z - float(L.h_at(rest.x, rest.y))) + 0.08 * abs(math.sin(e_ * 9)) * (1 - t) - bury
        push(f, Vector((x, y, z)), Euler((rr.x, rr.y + turns * T * e_, rr.z + 0.6 * e_), "XYZ"))
    for i, p in enumerate(("x", "y", "z")):
        K.bake(e, "location", fr, [lx, ly, lz][i], index=i); K.bake(e, "rotation_euler", fr, [rx, ry, rz][i], index=i)
    K.vis(e, [(1 if k == ORDER[0] else f0 - 10, 512)])
    sp = OB.get(f"SPLASH_{k}")
    if sp:                                                              # geometry is pre-clamped at full spread: scale UP only
        K.vis(sp, [(f0, f0 + 18)])
        K.vec(sp, "scale", [(f0, (0.19, 0.19, 1.7)), (f0 + 5, (0.62, 0.62, 1.0)), (f0 + 18, (1.0, 1.0, 0.04))])
    ring = OB.get(f"FOAM_Ring_{k}")
    if ring: K.vis(ring, [(f0 + 2, 443)])

# river swell f90-135 (water backs up against the line), section follows
bx = 0.25
def swell_dz(co):
    X = co[:, 0]
    dz = 0.20 * (1 - L.smooth(bx - 0.1, bx + 0.5, X)) * L.smooth(bx - 8.0, bx - 0.2, X)
    return np.stack([0 * X, 0 * X, dz], 1)
rv = ob("WATER_RiverFree"); kb = shape_key(rv, "Swell", swell_dz)
K.keys(rv.data.shape_keys, 'key_blocks["Swell"].value', [(90, 0.0), (135, 1.0), (240, 1.0), (300, 0.3), (444, 0.3), (500, 0.0)])
sec = ob("WATER_SecRiverFree")
zt_a = np.zeros(len(sec.data.vertices), np.float32)
if "zt" in sec.data.attributes: sec.data.attributes["zt"].data.foreach_get("value", zt_a)
def sec_dz(co):
    d = swell_dz(co); top = co[:, 2] > zt_a + 1e-4; d[:, 2] *= top; return d
shape_key(sec, "Swell", sec_dz)
K.keys(sec.data.shape_keys, 'key_blocks["Swell"].value', [(90, 0.0), (135, 1.0), (240, 1.0), (300, 0.3), (444, 0.3), (500, 0.0)])
for n in ("WATER_RiverFree", "WATER_SecRiverFree"): K.vis(ob(n), [(1, 513)])
K.vis(ob("FOL_GrassResZone"), [(1, 600)])

# red high-velocity jets through the gaps: first punch on "It doesn't" (f135), all blasting f148-214, shut by clay
PLUG = {k: 238 + 9 * k for k in range(6)}                          # clay plug k lands (f238 ... f283), "wet clay" f244
for o in obs("LEAK_"):
    g, s = map(int, o.name.split("_")[1:3])
    on = 135 if (g == 1 and s == 1) else 148 + 4 * g + 2 * s
    off = PLUG[g + 1] + 2
    K.keys(o, '["leak"]', [(on - 1, 0.0), (on + 2, 1.5), (on + 6, 1.0), (off, 1.0), (off + 5, 0.0)])
    K.vis(o, [(on - 1, off + 5)])

# =============================================================================== B2: clay plugs, lake rises to the rim
for k in range(6):
    o = ob(f"HERO_ClayFill_{k}"); co = np.array([v.co[:] for v in o.data.vertices])
    set_origin(o, (co[:, 0].mean(), co[:, 1].mean(), co[:, 2].min()))
    f0 = PLUG[k]
    K.vec(o, "scale", [(f0 - 6, (0.25, 0.6, 0.15)), (f0, (1.12, 1.05, 0.86)), (f0 + 3, (0.97, 0.99, 1.05)), (f0 + 6, (1, 1, 1)),
                       (420 + 4 * k, (1, 1, 1)), (468 + 2 * k, (0.55, 0.8, 0.22))])
    base = o.location.copy()
    K.vec(o, "location", [(f0 - 6, base + Vector((-0.10, 0, 0.45))), (f0, base), (420 + 4 * k, base), (468 + 2 * k, base + Vector((0.5, 0, -0.25)))])
    K.vis(o, [(f0 - 6, 472 + 2 * k)])

RIM = float(sc.get("clay_rim", L.CLAY_RIM - 0.03))
LAKE = [(236, -0.16), (300, 0.12), (332, 0.27), (345, 0.31), (374, 0.355), (407, 0.37), (444, 0.31), (500, -0.22)]
lk = ob("WATER_Lake"); K.vis(lk, [(236, 500)])
K.keys(lk, "location", [(f, v - RIM) for f, v in LAKE], index=2)
sl = ob("WATER_SecLake"); p = level_clamp(sl, LAKE[0][1]); K.vis(sl, [(236, 500)]); K.keys(sl, p, LAKE)

# =============================================================================== B3: overtop cascade, washout
cs = ob("CAS_Overtop"); K.vis(cs, [(398, 456)]); K.keys(cs, '["rev"]', [(398, 0.0), (414, 1.0), (443, 1.0), (455, 0.0)])
K.keys(cs, "location", [(443, 0.0), (455, 0.7)], index=0); K.keys(cs, "scale", [(443, 1.0), (455, 0.1)], index=2)   # swept away with the boulders

# =============================================================================== B4: wall rebuilt, spillway opens (f542)
CR = L.CREST; Z0 = -1.25
s_b4 = (L.B4_WALL - Z0) / (CR - Z0)
for n in ("HERO_ThinWall", "HERO_ThinWallCore"):
    o = ob(n); set_origin(o, (0.0, 0.0, Z0))
    sz_ = lambda hh: (hh - Z0) / (CR - Z0)
    K.keys(o, "scale", [(514, 0.02), (532, s_b4 * 1.02), (537, s_b4), (720, s_b4),
                        (732, sz_(2.70)), (735, sz_(2.68)), (744, sz_(2.68)), (756, sz_(2.94)), (759, sz_(2.92)),
                        (768, sz_(2.92)), (782, sz_(3.17)), (786, 1.0)], index=2)
    K.vis(o, [(514, 1087)])
tw = ob("HERO_ThinWall")
def bow(co):
    y, z = co[:, 1], co[:, 2]
    d = 0.06 * np.maximum(0.0, 1.0 - (z + 1.25) / 2.2) ** 1.5 * np.exp(-((y - 1.2) / 1.5) ** 2)
    return np.stack([d, 0 * d, 0 * d], 1)
shape_key(tw, "Bow", bow)
K.keys(tw.data.shape_keys, 'key_blocks["Bow"].value', [(955, 0.0), (1003, 0.8), (1005, 1.25), (1012, 1.0), (1043, 1.0), (1087, 1.0)])

RES = [(514, -0.22), (560, 1.1), (606, L.B4_LVL), (724, L.B4_LVL), (808, L.RES_LVL)]
rs = ob("WATER_Reservoir"); K.vis(rs, [(514, N)]); K.keys(rs, "location", [(f, v - L.RES_LVL) for f, v in RES], index=2)
for n, span in (("WATER_SecReservoirThin", (514, 1087)), ("WATER_SecReservoirDam", (1088, N))):
    o = ob(n); p = level_clamp(o, RES[0][1]); K.vis(o, [span]); K.keys(o, p, RES)
for n in ("WATER_Tailwater",): K.vis(ob(n), [(514, N)])

for o in obs("HERO_Spillway"):
    K.keys(o, "location", [(526, -1.3), (548, 0.0)], index=2); K.vis(o, [(526, N)])
cl = ob("HERO_ChuteLid"); K.keys(cl, "location", [(528, 0.0), (549, -0.75)], index=2); K.vis(cl, [(1, 549)])
P = np.array(L.chute_path())
for n in ("WATER_Chute", "FOAM_Chute"):
    o = ob(n); co = np.array([v.co[:] for v in o.data.vertices])
    _, cp = L._seg_dist(co[:, 0], co[:, 1], [tuple(p) for p in P]); point_attr(o, "s", cp)
    K.keys(o, '["rev"]', [(598, 0.0), (634, 1.02)]); K.vis(o, [(598, N)])
K.vis(ob("FOAM_ChutePlunge"), [(626, N)])

# chevrons racing down the chute (f600-721)
Pa = np.array(L.chute_path()); seg = np.hypot(*np.diff(Pa, axis=0).T); Sa = np.concatenate([[0], np.cumsum(seg)]); cpa = Sa / Sa[-1]
Za = L.chute_floor(cpa)
for k, o in enumerate(obs("CHEV_")):
    fr = list(range(600, 722)); X, Y, Zs, RX, RY, RZ, SC = [], [], [], [], [], [], []
    for f in fr:
        u = ((f - 600) / 34.0 + k / len(obs("CHEV_"))) % 1.0
        x = np.interp(u, cpa, Pa[:, 0]); y = np.interp(u, cpa, Pa[:, 1]); z = float(np.interp(u, cpa, Za)) + 0.09
        u2 = min(u + 0.01, 1.0); u1 = max(u - 0.01, 0.0)
        dx = np.interp(u2, cpa, Pa[:, 0]) - np.interp(u1, cpa, Pa[:, 0]); dy = np.interp(u2, cpa, Pa[:, 1]) - np.interp(u1, cpa, Pa[:, 1])
        dz = float(np.interp(u2, cpa, Za) - np.interp(u1, cpa, Za))
        X.append(x); Y.append(y); Zs.append(z); RZ.append(math.atan2(dy, dx)); RY.append(-math.atan2(dz, math.hypot(dx, dy))); RX.append(0.0)
        SC.append(max(0.0, math.sin(math.pi * u)) ** 0.5)
    for i, arr in enumerate((X, Y, Zs)): K.bake(o, "location", fr, arr, index=i)
    for i, arr in enumerate((RX, RY, RZ)): K.bake(o, "rotation_euler", fr, arr, index=i)
    for i in range(3): K.bake(o, "scale", fr, SC, index=i)
    K.vis(o, [(600, 721)])

# =============================================================================== B5: taller wall, deeper lake, pressure, crack
for o in obs("OVL_Pressure") + obs("OVL_Depth"):
    co = np.array([v.co[:] for v in o.data.vertices]); set_origin(o, (co[:, 0].max(), co[:, 1].mean(), co[:, 2].max()))
    K.vec(o, "scale", [(812, (0.0, 1.0, 0.0)), (842, (1.0, 1.0, 1.0)), (1186, (1, 1, 1)), (1205, (0.0, 1.0, 0.0))])
    K.vis(o, [(812, 1206)])
arrows = sorted(obs("OVL_Arrow_"), key=lambda o: int(o.name.split("_")[-1]))
for k, o in enumerate(arrows):
    f0 = 848 + 13 * k
    fr = list(range(f0 - 1, 1207)); sx, syz = [], []
    for f in fr:
        if f < f0: a, b = 0.0, 0.3
        elif f <= f0 + 7: t = (f - f0) / 7; a, b = 1.12 * (1 - (1 - t) ** 3), 0.3 + 0.7 * t
        elif f <= f0 + 11: t = (f - f0 - 7) / 4; a, b = 1.12 - 0.12 * t, 1.0
        else: a, b = 1.0, 1.0
        if k >= 5 and 955 <= f <= 1043:                               # bottom arrows pulse hard: pushing hardest at the bottom
            amp = 0.10 + 0.07 * (k - 5); b = b * (1 + amp * (0.5 + 0.5 * math.sin((f - 955) / 30 * T * 2.2)))
        if f >= 1186: t = min(1.0, (f - 1186) / 19); a, b = a * (1 - t), b * (1 - t)
        sx.append(a); syz.append(b)
    K.bake(o, "scale", fr, sx, index=0); K.bake(o, "scale", fr, syz, index=1); K.bake(o, "scale", fr, syz, index=2)
    K.vis(o, [(f0 - 1, 1206)])
for k, o in enumerate(obs("CJET_")):                                  # pressurised bursts fire one after another
    f0 = 1004 + 2 * k
    K.keys(o, '["rev"]', [(f0, 0.0), (f0 + 6, 1.0), (1068, 1.0), (1086, 0.0)]); K.vis(o, [(f0, 1087)])
cw = OB.get("CRK_Web")
if cw: K.keys(cw, '["rev"]', [(1003, 0.0), (1005, 0.45), (1012, 1.0)], interp="LINEAR"); K.vis(cw, [(1004, 1087)])

# =============================================================================== B6: thin wall -> massive gravity dam (pressure triangle)
for n in ("HERO_GravityDam", "HERO_DamCrest", "HERO_DamLamps"):
    o = ob(n); K.keys(o, "scale", [(1088, 0.034), (1110, 0.18), (1186, 1.0)], index=0); K.vis(o, [(1088, N)])

# =============================================================================== B7: pit reveal, machinery assembles, gate, jet
for o in obs("HERO_PitLid"):
    sgn = -1 if o.name.endswith("L") else 1
    K.vec(o, "location", [(1242, (0, 0, 0)), (1262, (0.28 * sgn, 0, -0.6))]); K.vis(o, [(1, 1262)])
g = ob("FOL_GrassPH"); K.keys(g, "location", [(1242, 0.0), (1258, -0.5)], index=2); K.vis(g, [(1, 1258)])
def rise(n, f0, f1, dz, axis=2):
    o = ob(n); base = o.location[axis]
    K.keys(o, "location", [(f0, base + dz), (f1, base)], index=axis); K.vis(o, [(f0, N)]); return o
rise("HERO_Powerhouse", 1244, 1264, -1.4)
xf = float(L.dam_section_x(L.PEN_Z))
pen = ob("HERO_Penstock")
hw = split_region(pen, "HERO_Handwheel", lambda c: abs(c.x - 2.97) < 0.30 and abs(c.y - L.PEN_Y) < 0.30 and c.z > L.PEN_Z + 1.34)
set_origin(pen, (xf, L.PEN_Y, L.PEN_Z)); K.keys(pen, "scale", [(1244, 0.01), (1266, 1.0)], index=0); K.vis(pen, [(1244, N)])
if hw:
    set_origin(hw, (2.97, L.PEN_Y, L.PEN_Z + 1.40))
    K.keys(hw, "location", [(1274, hw.location.z + 0.7), (1288, hw.location.z), (1300, hw.location.z), (1340, hw.location.z + 0.06)], index=2)
    K.keys(hw, "rotation_euler", [(1284, 0.0), (1342, 2.5 * T)], index=2); K.vis(hw, [(1274, N)])
wh = ob("HERO_PeltonWheel"); set_origin(wh, L.WHEEL_C)
K.keys(wh, "location", [(1262, L.WHEEL_C[2] - 0.9), (1280, L.WHEEL_C[2])], index=2); K.vis(wh, [(1262, N)])
fr = list(range(1340, N + 1)); ang, a = [], 0.0
for f in fr:                                                        # rev/s: kicks at the jet (f1355), races up f1410+
    w = 0.0 if f < 1355 else (0.5 * L.smooth(1355, 1378, f) + 3.0 * L.smooth(1408, 1450, f))
    a += w * T / 30.0; ang.append(a)
K.bake(wh, "rotation_euler", fr, ang, index=1)
rise("HERO_ShaftBearings", 1266, 1282, -0.8)
for n in ("HERO_Generator", "HERO_GenCoils"): rise(n, 1270, 1288, 0.9)
rise("PROP_PowerPoles", 1282, 1300, -1.9); rise("HERO_Footbridge", 1278, 1296, -0.6)
for o in obs("CABLE_"): K.vis(o, [(1300, N)])
pw = ob("WATER_Pit"); K.keys(pw, "location", [(1262, -0.13), (1282, 0.0)], index=2); K.vis(pw, [(1262, N)])
sp_ = ob("WATER_SecPit"); set_origin(sp_, ((L.PIT_X0 + L.PIT_X1) / 2, 0.012, L.PIT_Z + 0.005))
K.keys(sp_, "scale", [(1262, 0.02), (1282, 1.0)], index=2); K.vis(sp_, [(1262, N)])
K.vis(ob("FOAM_Pit"), [(1358, N)])
for o in obs("FX_"):
    if o.name in ("FX_JetCore", "FX_JetSheath"):
        set_origin(o, (3.43, L.PEN_Y, L.PEN_Z)); K.vec(o, "scale", [(1350, (0.02, 0.6, 0.6)), (1356, (1.0, 1.0, 1.0))]); K.vis(o, [(1350, N)])
    elif o.name == "FX_PourSheet":
        co = np.array([v.co[:] for v in o.data.vertices]); set_origin(o, (co[:, 0].mean(), co[:, 1].mean(), co[:, 2].max()))
        K.keys(o, "scale", [(1355, 0.05), (1365, 1.0)], index=2); K.vis(o, [(1355, N)])
    else:
        K.vis(o, [(1356, N)])

# =============================================================================== B8: generator, power pulse, blue hour, village lights
def k_scene(path, kv, interp="BEZIER"): K.keys(sc, path, kv, interp=interp)
k_scene('["flow"]', [(1, 1 / 30.0), (N, N / 30.0)], interp="LINEAR")
k_scene('["night"]', [(1430, 0.0), (1530, 1.0)])
k_scene('["dyn"]', [(1410, 0.0), (1460, 1.0)])
k_scene('["vlit"]', [(1505, 0.0), (1546, 1.45)], interp="LINEAR")   # g4fix: brighter payoff
k_scene('["pglow"]', [(806, 0.0), (830, 1.0), (1060, 1.0), (1110, 0.0)])
k_scene('["crack"]', [(1003, 0.0), (1005, 0.3), (1016, 1.0), (1065, 1.0), (1088, 0.0)])
k_scene('["lvl_res"]', [(513, -10.0)] + RES, interp="BEZIER")
k_scene('["riv_off"]', [(513, 0.50), (514, 0.45)], interp="CONSTANT")
K.keys(sc, "view_settings.exposure", [(1430, 0.0), (1530, 0.55)])

def light_ramp(n, kv, hide_below=1e-3):
    o = OB.get(n)
    if o is None: return
    K.keys(o.data, "energy", kv)
    on = [f for f, v in kv if v > hide_below]
    if on: K.vis(o, [(min(on) - 2 if kv[0][1] <= hide_below else 1, max(f for f, v in kv) if kv[-1][1] <= hide_below else N)])
    else: K.vis(o, [])
light_ramp("LT_Sun", [(1430, 4.6), (1532, 0.0)])
light_ramp("LT_SkyRim", [(1430, 0.55), (1530, 0.6)])
light_ramp("LT_TwilightKey", [(1430, 0.0), (1530, 2.2)])
light_ramp("LT_DuskKey", [(1440, 0.0), (1530, 1.6)])
light_ramp("LT_Powerhouse", [(1410, 0.0), (1460, 18.0)])
light_ramp("LT_GenGlow", [(1410, 0.0), (1460, 2.2)])
for o in obs("LT_Crest_"): light_ramp(o.name, [(1490, 0.0), (1500, 1.2)])
for o in obs("LT_VillageBounce_"): light_ramp(o.name, [(1515, 0.0), (1546, 45.0)])
# switch-on order: from the end of the line (last pole) outwards; 'hord' feeds the window / lamp shaders
end = Vector((*POLES[-1], 0))
hs = sorted(range(len(V.HOUSES)), key=lambda i: (Vector((V.HOUSES[i][0], V.HOUSES[i][1], 0)) - end).length)
HORD = {i: 0.02 + 0.92 * r / max(len(hs) - 1, 1) for r, i in enumerate(hs)}
for o in OB:
    if o.name.startswith("VIL_H"):
        idx = int(o.name[5:].split("_")[0]); o["hord"] = HORD[idx]
for k in range(len(V.HOUSES)):
    f_on = int(1505 + HORD[k] * 40); light_ramp(f"LT_House_{k}", [(f_on - 1, 0.0), (f_on + 2, 2.0)])
ls = sorted(range(len(V.LAMPS)), key=lambda i: (Vector((*V.LAMPS[i], 0)) - end).length)
for r, i in enumerate(ls):
    h = 0.04 + 0.9 * r / max(len(ls) - 1, 1); lo = OB.get(f"VIL_Lamp_{i}")
    if lo: lo["hord"] = h
    f_on = int(1505 + h * 40); light_ramp(f"LT_Street_{i}", [(f_on - 1, 0.0), (f_on + 2, 2.2)])
# golden pulses racing along the conductors (generator -> poles -> village), f1468-1506
nP = len(POLES)
def strand(s):
    pts = []
    for c in range(s * nP, s * nP + nP):
        co_ = OB.get(f"CABLE_{c:02d}")
        if co_ is None: continue
        sp0 = co_.data.splines[0]; pp = [co_.matrix_world @ Vector(p.co[:3]) for p in sp0.points] if len(sp0.points) else \
            [co_.matrix_world @ p.co for p in sp0.bezier_points]
        pts += pp
    return np.array([p[:] for p in pts])
for k, o in enumerate(obs("PULSE_")):
    sp0 = strand(k % 2 if nP else 0)
    if len(sp0) < 2: K.vis(o, []); continue
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp0, axis=0), axis=1))]); d /= d[-1]
    f0 = 1468 + 3 * k; fr = list(range(f0, f0 + 40))
    us = [L.smooth(0, 1, (f - f0) / 38.0) ** 1.3 for f in fr]
    for i in range(3): K.bake(o, "location", fr, [float(np.interp(u, d, sp0[:, i])) for u in us], index=i)
    K.vis(o, [(f0, f0 + 38)])

# =============================================================================== audio lock + beat markers
sc.timeline_markers.clear()
for i, b in enumerate(TS["beats"], 1):
    sc.timeline_markers.new(f"S{i:02d}_{b['id']}", frame=int(b["frame_start"]))
sc.timeline_markers.new("AUDIO_SYNC", frame=1)
se = sc.sequence_editor or sc.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips):
    strips.remove(s_)
strips.new_sound("dam_vo", os.path.abspath(os.path.join(HERE, "..", "..", "dam", "dam_vo.wav")), 1, 1)

CR_.build()
import dm_b8_twilight as B8_; B8_.apply(sc)                       # Gate 5c: Beat-8 twilight upgrade (after the camera bake)
print("ANIM keyed objects:", sum(1 for o in OB if o.animation_data), "frames", sc.frame_start, sc.frame_end)
bpy.ops.wm.save_mainfile(filepath=bpy.data.filepath)
print("ANIM SAVED", bpy.data.filepath)
