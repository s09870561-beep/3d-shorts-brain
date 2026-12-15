"""Gate 3 + 4: bake the approved S01-S12 CAM_RIG_MASTER move and animate all 7 engineering chains, FX and 3D
callouts on D:\\3d shorts\\cave\\cave.blend (built by cv_build.py). Rerun-safe: clears its own previous output.
blender -b "D:/3d shorts/_temp/cave_built.blend" --python cv_anim.py   (ALWAYS from the clean build: the saved
anim file holds pre-drop offsets at f1, so re-animating it would compound them)
Frames follow D:\\3d shorts\\_temp\\cave_timestamps.json (30 fps, N = 1999). bpy.data only (no context ops)."""
import bpy, bmesh, math, json, os, sys, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for m_ in [k for k in sys.modules if k.startswith("cv_")]: del sys.modules[m_]
import cv_common as C, cv_set as S, cv_cam as CM, cv_campath as CP

sc = bpy.context.scene
TS = json.load(open(r"D:\3d shorts\_temp\cave_timestamps.json", encoding="utf-8"))
N = TS["N"]
O = bpy.data.objects.get
FXC = "07_FX_Overlays"
LOG = []
def log(*a): print("[anim]", *a, flush=True); LOG.append(" ".join(str(x) for x in a))


# =================================================================== generic keying helpers (legacy + slotted actions)
def fcurves(id_):
    ad = getattr(id_, "animation_data", None)
    if not ad or not ad.action: return []
    act = ad.action
    try:
        return list(act.fcurves)
    except AttributeError:
        pass
    out = []
    for lay in getattr(act, "layers", []):
        for st in lay.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out


def setv(id_, path, v, idx=-1):
    if path.endswith('"]'):
        i = path.rindex('["'); own = id_.path_resolve(path[:i]) if i else id_
        own[path[i + 2:-2]] = v
        return
    if "." in path:
        op, attr = path.rsplit(".", 1); own = id_.path_resolve(op)
    else:
        own, attr = id_, path
    if idx >= 0: getattr(own, attr)[idx] = v
    else: setattr(own, attr, v)


def K(id_, path, f, v=None, idx=-1, interp=None, easing=None):
    if v is not None: setv(id_, path, v, idx)
    id_.keyframe_insert(data_path=path, frame=f, index=idx)
    if interp or easing:
        for fc in fcurves(id_):
            if fc.data_path == path and (idx < 0 or fc.array_index == idx):
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - f) < 0.01:
                        if interp: kp.interpolation = interp
                        if easing: kp.easing = easing


def Kvec(id_, path, f, vec, interp=None, easing=None):
    setv(id_, path, tuple(vec))
    id_.keyframe_insert(data_path=path, frame=f)
    if interp or easing:
        for fc in fcurves(id_):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - f) < 0.01:
                        if interp: kp.interpolation = interp
                        if easing: kp.easing = easing


def vis(o, spans):
    """visible on the inclusive frame spans, hidden elsewhere (render + viewport, constant)."""
    if o is None: return
    keys = {1: True}
    for a, b in spans:
        keys[max(1, a)] = False
        if b + 1 <= N + 1: keys[b + 1] = True
    for f in sorted(keys):
        for p in ("hide_render", "hide_viewport"):
            setattr(o, p, keys[f]); o.keyframe_insert(p, frame=f)
    for fc in fcurves(o):
        if fc.data_path in ("hide_render", "hide_viewport"):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def set_origin(o, p):
    p = Vector(p); M = o.matrix_world.copy(); loc = M.inverted() @ p
    o.data.transform(Matrix.Translation(-loc)); o.matrix_world = M @ Matrix.Translation(loc)


def mesh_obj(name, bm, mat=None, cname=FXC):
    o = C.obj_from_bm(name, bm, cname, mat); return o


# =================================================================== 0. clean previous run
for o in [o for o in bpy.data.objects if o.name.startswith("FXA_")]:
    bpy.data.objects.remove(o, do_unlink=True)
for m_ in [m for m in bpy.data.materials if m.name in ("M_OVL_Peach", "M_Water", "M_DustPuff", "M_Steam", "M_Ripple", "M_Wind") or m.name.startswith(("M_Arrow_", "M_DustPuff"))]:
    bpy.data.materials.remove(m_)
for cu in [c for c in bpy.data.curves if c.name.startswith("FXA_") and c.users == 0]: bpy.data.curves.remove(cu)
for idb in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.materials) + list(bpy.data.cameras) + list(bpy.data.curves):
    if getattr(idb, "animation_data", None): idb.animation_data_clear()
    nt = getattr(idb, "node_tree", None)
    if nt is not None and nt.animation_data: nt.animation_data_clear()
for o in bpy.data.objects:
    if o.type in ("MESH", "EMPTY", "CURVE", "FONT", "LIGHT") and not o.name.startswith(("Earth_Cutaway_Block", "SOIL_Plateau", "SNOW_Plateau", "CUT_")):
        o.hide_viewport = False
for n in ("Earth_Cutaway_Block", "SOIL_Plateau", "SNOW_Plateau"):
    o = O(n); o.hide_render = True; o.hide_viewport = True
sc.frame_set(1)


# =================================================================== shared FX materials
def peach_mat():
    m = bpy.data.materials.get("M_OVL_Peach")
    if m: return m
    m, nt, b = C.new_mat("M_OVL_Peach"); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    at = g.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="alpha")
    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.913, 0.479, 0.258, 1.0)   # #F5B88A (linear)
    em.inputs["Strength"].default_value = 0.9           # saturated peach under AgX (2.6 washed to white)
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader")
    g.l(at.outputs["Fac"], mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])
    nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
    m.use_backface_culling = True
    return m


def glow_mat(name, col, strength=3.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = C.flat_mat(name, tuple(min(0.8, c) for c in col), rough=0.4, emit=col, estr=strength)
    return m


def water_mat():
    m = bpy.data.materials.get("M_Water")
    if m: return m
    m, nt, b = C.new_mat("M_Water")
    b.inputs["Base Color"].default_value = (0.012, 0.016, 0.018, 1); b.inputs["Roughness"].default_value = 0.015
    b.inputs["IOR"].default_value = 1.33; b.inputs["Specular IOR Level"].default_value = 1.0     # dark glossy reflective water
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.02
    b.inputs["Emission Color"].default_value = (0.06, 0.20, 0.32, 1); b.inputs["Emission Strength"].default_value = 0.12   # faint sheen reads on mobile
    return m


def puff_mat(col=(0.50, 0.42, 0.33)):
    nm = "M_DustPuff_%02d%02d%02d" % tuple(int(c * 99) for c in col)
    m = bpy.data.materials.get(nm)
    if m: return m
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); g = C.NB(nt)
    pv = g.n("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*col, 1); pv.inputs["Anisotropy"].default_value = 0.25
    tc = g.n("ShaderNodeTexCoord")
    ln = g.n("ShaderNodeVectorMath", operation="LENGTH"); g.l(tc.outputs["Object"], ln.inputs[0])
    sph = g.maprange(ln.outputs["Value"], 0.48, 0.12, 0.0, 1.0)
    nz = g.n("ShaderNodeTexNoise", noise_dimensions="4D", Scale=2.6); nz.inputs["Detail"].default_value = 3; nz.name = "PUFF_NOISE"
    g.l(tc.outputs["Object"], nz.inputs["Vector"])
    at = g.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="fade")
    d = g.math("MULTIPLY", g.math("MULTIPLY", sph, g.maprange(nz.outputs[0], 0.35, 0.7, 0.1, 1.0)), at.outputs["Fac"])
    g.l(g.math("MULTIPLY", d, 9.0), pv.inputs["Density"]); g.l(pv.outputs[0], out.inputs["Volume"])
    return m


PUFFS = []
def puff(f0, loc, s0=0.5, s1=1.6, dur=26, peak=1.0, name=None, col=(0.50, 0.42, 0.33)):
    """rock-dust / snow-dust puff: expanding noisy volume blob, fades in 3 frames, out by f0+dur."""
    bm = bmesh.new(); C.box_bm(bm, -0.5, 0.5, -0.5, 0.5, -0.5, 0.5)
    o = mesh_obj(name or f"FXA_Puff_{len(PUFFS):02d}", bm, puff_mat(col)); o.visible_shadow = False
    o.location = loc; o["fade"] = 0.0; PUFFS.append(o)
    K(o, '["fade"]', f0 - 1, 0.0); K(o, '["fade"]', f0 + 3, peak); K(o, '["fade"]', f0 + dur, 0.0)
    Kvec(o, "scale", f0 - 1, (s0,) * 3); Kvec(o, "scale", f0 + dur, (s1,) * 3, easing="EASE_OUT")
    Kvec(o, "location", f0 - 1, loc); Kvec(o, "location", f0 + dur, Vector(loc) + Vector((0, 0, 0.25 * s1)))
    vis(o, [(f0 - 1, f0 + dur)])
    return o


def arrow_mesh(name, mat, size=1.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.032 * size, radius2=0.032 * size, depth=0.34 * size,
                          matrix=Matrix.Translation((-0.06 * size, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.085 * size, radius2=0.0, depth=0.17 * size,
                          matrix=Matrix.Translation((0.195 * size, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    o = mesh_obj(name, bm, mat); o.visible_shadow = False
    for p in o.data.polygons: p.use_smooth = True
    return o


def path_curve(name, pts, cyclic=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (q[0], q[1], q[2], 1.0)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu); C.coll(FXC).objects.link(o)
    return o


ARROWS = []
def arrows_along(tag, pts, mat, starts, travel, size=1.0, vis_curve=False, maker=None):
    """3D arrows (round shaft + cone head) riding a poly path (Follow Path, offset keyed linear), pop in/out."""
    cv = path_curve(f"FXA_Path_{tag}", pts); cv.hide_render = True; cv.data.use_path = True
    out = []
    for k, f0 in enumerate(starts):
        a = (maker or arrow_mesh)(f"FXA_Arrow_{tag}_{k:02d}", mat, size); a.location = (0, 0, 0)
        c = a.constraints.new("FOLLOW_PATH"); c.target = cv; c.use_fixed_location = True; c.use_curve_follow = True
        c.forward_axis = "FORWARD_X"; c.up_axis = "UP_Z"
        K(a, 'constraints["Follow Path"].offset_factor', f0, 0.0, interp="LINEAR")
        K(a, 'constraints["Follow Path"].offset_factor', f0 + travel, 1.0, interp="LINEAR")
        Kvec(a, "scale", f0, (0.01,) * 3); Kvec(a, "scale", f0 + 4, (1.0,) * 3)
        Kvec(a, "scale", f0 + travel - 5, (1.0,) * 3); Kvec(a, "scale", f0 + travel, (0.01,) * 3)
        vis(a, [(f0, f0 + travel)]); out.append(a); ARROWS.append(a)
    return out


def arrow_sleek(name, mat, size=1.0):
    """FINAL polish: crisp tapered 3D arrow (needle shaft widening into a sharp head), +X forward."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.007 * size, radius2=0.028 * size, depth=0.34 * size,
                          matrix=Matrix.Translation((-0.09 * size, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=0.085 * size, radius2=0.0, depth=0.20 * size,
                          matrix=Matrix.Translation((0.18 * size, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Diagonal((1.0, 0.45, 1.0, 1.0)))
    o = mesh_obj(name, bm, mat); o.visible_shadow = False
    for p in o.data.polygons: p.use_smooth = True
    return o


def arrow_flat(name, mat, size=1.0):
    """FINAL polish: sleek FLAT water-flow arrow lying on the water surface (+X forward, 1 cm thick)."""
    s = size; outline = [(-0.17, -0.018), (0.04, -0.018), (0.035, -0.060), (0.16, 0.0), (0.035, 0.060), (0.04, 0.018), (-0.17, 0.018)]
    bm = bmesh.new()
    top = [bm.verts.new((x * s, y * s, 0.005)) for x, y in outline]; bot = [bm.verts.new((x * s, y * s, -0.005)) for x, y in outline]
    bm.faces.new(top); bm.faces.new(bot[::-1])
    n = len(outline)
    for i in range(n): bm.faces.new((top[i], bot[i], bot[(i + 1) % n], top[(i + 1) % n]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = mesh_obj(name, bm, mat); o.visible_shadow = False
    return o


def strip_mesh(name, pts, half_w, mat, plane_n=(0, 0, 1), cname=None):
    """ribbon along a polyline: lateral = tangent x plane normal; UV.x = arc-length fraction (reveal), UV.y across."""
    pts = [Vector(p) for p in pts]; L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    tot = max(L[-1], 1e-6); n_ = Vector(plane_n)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); rows = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); lat = t.cross(n_).normalized()
        w = half_w[i] if isinstance(half_w, (list, tuple)) else half_w
        rows.append((bm.verts.new(p - lat * w), bm.verts.new(p + lat * w), L[i] / tot))
    for (a0, a1, u0), (b0, b1, u1) in zip(rows, rows[1:]):
        f = bm.faces.new((a0, b0, b1, a1))
        for lp, uv in zip(f.loops, ((u0, 0), (u1, 0), (u1, 1), (u0, 1))): lp[uvl].uv = uv
    o = mesh_obj(name, bm, mat, cname or FXC); o.visible_shadow = False
    o["head"] = 0.0; o["tail"] = 0.0; o["fade"] = 1.0
    return o


def reveal_nodes(g, soft=0.03):
    """alpha mask from UV.x between object props tail..head, times object prop fade."""
    uv = g.n("ShaderNodeUVMap"); sp = g.n("ShaderNodeSeparateXYZ"); g.l(uv.outputs[0], sp.inputs[0])
    hd = g.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="head")
    tl = g.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="tail")
    fd = g.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="fade")
    a = g.maprange(g.math("SUBTRACT", hd.outputs["Fac"], sp.outputs[0]), 0.0, soft, 0.0, 1.0)
    b = g.maprange(g.math("SUBTRACT", sp.outputs[0], tl.outputs["Fac"]), -0.001, soft, 0.0, 1.0)
    return g.math("MULTIPLY", g.math("MULTIPLY", a, b), fd.outputs["Fac"]), sp


def reveal_mat(name, col, emit=0.0, alpha=1.0, blended=False, rough=0.8, noise_scale=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, b = C.new_mat(name); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    mask, sp = reveal_nodes(g)
    if noise_scale:
        nz = g.n("ShaderNodeTexNoise", noise_dimensions="4D", Scale=noise_scale); nz.name = "REV_NOISE"; nz.inputs["Detail"].default_value = 4
        tc = g.n("ShaderNodeTexCoord"); g.l(tc.outputs["Object"], nz.inputs["Vector"])
        mask = g.math("MULTIPLY", mask, g.maprange(nz.outputs[0], 0.30, 0.68, 0.15, 1.0))
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader")
    g.l(g.math("MULTIPLY", mask, alpha), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(b.outputs[0], mx.inputs[2])
    g.l(mx.outputs[0], out.inputs[0])
    if blended:
        try: m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError): pass
    return m


def tube_curve(name, pts, mat, radius=0.02, cyclic=False):
    o = path_curve(name, pts, cyclic); cu = o.data
    cu.bevel_depth = radius; cu.bevel_resolution = 3; cu.use_fill_caps = True; cu.materials.append(mat)
    o.visible_shadow = False
    return o


def peach_fade(o, f_on, f_end, f_zero):
    """peach callout: ramps in over 2 frames at the term start, holds to the term end, eases to 0 alpha by f_zero."""
    o["alpha"] = 0.0
    K(o, '["alpha"]', f_on - 2, 0.0); K(o, '["alpha"]', f_on + 1, 1.0); K(o, '["alpha"]', f_end, 1.0); K(o, '["alpha"]', f_zero, 0.0)
    vis(o, [(f_on - 2, f_zero)])


# =================================================================== 1. rock mechanical stages (baked variants)
VSTART = [("A_thin", 1), ("B_cracks", 95), ("C_clean", 266), ("D_t1", 452), ("E_t2", 462), ("F_t3", 472), ("G_trench", 482),
          ("H_recess", 846), ("I_b1", 1136), ("J_b2", 1146), ("K_b3", 1156), ("L_b4", 1166), ("M_flue", 1175), ("N_cozy", 1578)]
for k, (vn, f0) in enumerate(VSTART):
    f1 = VSTART[k + 1][1] - 1 if k + 1 < len(VSTART) else N
    vis(O("BAKE_Rock_" + vn), [(f0, f1)])
vis(O("BAKE_SOIL_Plateau_base"), [(1, 1174)]); vis(O("BAKE_SOIL_Plateau_flue"), [(1175, N)])
for n in ("BAKE_SNOW_Plateau_base", "BAKE_SNOW_Plateau_flue", "SNOW_Terrain"): vis(O(n), [])       # no white blankets
for kk, ff in (("frost", ((1, 0.0), (1704, 0.0), (1762, 0.75))), ("squall", ((1, 0.0), (1700, 0.0), (1714, 1.0)))):
    for f_, v_ in ff: K(sc, f'["{kk}"]', f_, v_)
log("rock stages", [v for v, _ in VSTART])

# camera shake accumulator: frame -> (dx_deg, dz_deg)
SHAKE = {}
def shake(f0, dur, amp, freq=1.0, seed=0):
    r = random.Random(seed)
    for i in range(dur + 1):
        d = amp * (1 - i / dur) ** 1.6
        a, b = SHAKE.get(f0 + i, (0.0, 0.0))
        SHAKE[f0 + i] = (a + d * math.sin(i * 2.3 * freq + r.uniform(0, 6)), b + d * math.cos(i * 1.9 * freq + r.uniform(0, 6)))


# =================================================================== 2. C1 collapse: cracks -> slabs -> rubble cleared -> stone arches
rock0 = O("BAKE_Rock_A_thin"); dg = bpy.context.evaluated_depsgraph_get()
def ceiling_z(x, y):
    ok, loc, nrm, idx = rock0.ray_cast(Vector((x, y, 1.4)), Vector((0, 0, 1)), distance=4.0)
    return loc.z if ok else None

def inst_world_box(e):
    pts = []
    for so in e.instance_collection.all_objects:
        if so.type != "MESH": continue
        off = Vector(e.instance_collection.instance_offset)
        pts += [e.matrix_world @ (so.matrix_world @ Vector(c) - off) for c in so.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi

slabs = sorted([o for o in bpy.data.objects if o.name.startswith("SLAB_")], key=lambda o: o.name)
IMPACT = [147, 137, 140, 150, 153]                           # hero SLAB_0 smashes down on "jagged ROCKS" (f145-153)
PRY = [196, 202, 208, 214, 220]                              # "pry away every loose slab" f203-242 (locked beat timing)
def jolt(f0, amp, seed=0):
    """sharp damped VERTICAL impact jolt (camera pitch), full amplitude on the touchdown frame."""
    for i in range(16):
        d = amp * math.exp(-i / 3.0) * math.cos(i * 1.45)
        a, b = SHAKE.get(f0 + i, (0.0, 0.0)); SHAKE[f0 + i] = (a + d, b + 0.12 * d * math.sin(i * 2.1 + seed))
LANDED = {}
for k, sl in enumerate(slabs):
    lo, hi = inst_world_box(sl)
    zs = [ceiling_z(x, y) for x in (lo.x + 0.05, (lo.x + hi.x) / 2, hi.x - 0.05) for y in (lo.y + 0.05, (lo.y + hi.y) / 2, hi.y - 0.05)]
    zs = [z for z in zs if z is not None and z < 3.15]            # ignore rays that escape up a crack
    cz = max(zs) if zs else hi.z
    sl.location.z += (cz + 0.04) - hi.z                        # top tucked 4 cm INTO the ceiling: flush, nothing hovering
    bpy.context.view_layer.update(); lo, hi = inst_world_box(sl)
    base = sl.location.copy(); rot0 = Euler(sl.rotation_euler); th = hi.z - lo.z
    fall_h = (lo.z + hi.z) / 2 - th / 2 - 0.005 - 0.03
    nf = max(8, int(math.ceil(math.sqrt(2 * fall_h / 9.81) * 30)))
    fi = IMPACT[k]; fd = fi - nf
    log(f"boulder {k}: ceiling {cz:.2f} top {hi.z:.2f} thick {th:.2f} fall {fall_h:.2f} m release f{fd} impact f{fi}")
    Kvec(sl, "location", 1, base); Kvec(sl, "rotation_euler", 1, rot0)
    r = random.Random(40 + k)
    for f in range(95, fd - 3, 3):                              # loosening tremble after the ceiling cracks
        Kvec(sl, "location", f, base + Vector((r.uniform(-1, 1) * 0.005, r.uniform(-1, 1) * 0.005, -0.003 * (f - 95) / max(1, fd - 95))), interp="LINEAR")
    Kvec(sl, "location", fd - 3, base + Vector((0, 0, -0.004)), interp="LINEAR"); Kvec(sl, "rotation_euler", fd - 3, rot0, interp="LINEAR")
    tilt = Vector((r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), 0))
    Kvec(sl, "location", fd, base + Vector((0, 0, -0.03)), interp="LINEAR"); Kvec(sl, "rotation_euler", fd, Vector(rot0) + tilt, interp="LINEAR")  # 3-frame tension drop
    drift = Vector((r.uniform(-0.12, 0.12), r.uniform(-0.08, 0.08), 0)) * (0.3 if k == 0 else 1.0)
    spin = Vector((r.uniform(-0.35, 0.35), r.uniform(-0.4, 0.4), r.uniform(-0.25, 0.25)))
    for i in range(1, nf + 1):                                  # free fall, real 9.81 m/s^2
        t = i / 30.0; dz = min(0.5 * 9.81 * t * t, fall_h)
        Kvec(sl, "location", fd + i, base + Vector((0, 0, -0.03 - dz)) + drift * (i / nf), interp="LINEAR")
        Kvec(sl, "rotation_euler", fd + i, Vector(rot0) + tilt + spin * (i / nf), interp="LINEAR")
    landed = base + Vector((0, 0, -0.03 - fall_h)) + drift; LANDED[k] = (landed, fi)
    rest_rot = Vector((rot0.x * 0.3, rot0.y * 0.3, rot0.z)) + Vector((0, 0, spin.z))
    Kvec(sl, "location", fi + 2, landed + Vector((0, 0, 0.02)), interp="BEZIER"); Kvec(sl, "rotation_euler", fi + 2, rest_rot)
    Kvec(sl, "location", fi + 5, landed); Kvec(sl, "location", PRY[k], landed)
    cx, cy = (lo.x + hi.x) / 2 + drift.x, (lo.y + hi.y) / 2 + drift.y
    puff(fi, Vector((cx, cy, 0.2)), 0.7, 2.4 if k == 0 else 2.0, 30)
    puff(fd, Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z - 0.15)), 0.3, 1.1, 18)      # ceiling dust as it breaks free
    jolt(fi, 1.5 if k == 0 else 0.45, seed=k)
    # pry away: tip up, slide out toward the mouth, shrink away (rubble cleared)
    Kvec(sl, "rotation_euler", PRY[k], rest_rot)
    Kvec(sl, "location", PRY[k] + 4, landed + Vector((-0.1, 0, 0.08)))
    Kvec(sl, "rotation_euler", PRY[k] + 4, rest_rot + Vector((0.35, 0, 0)))
    Kvec(sl, "location", PRY[k] + 13, Vector((-3.2, landed.y * 0.5 + 0.6, 0.05)), easing="EASE_IN")
    Kvec(sl, "scale", PRY[k] + 6, tuple(sl.scale)); Kvec(sl, "scale", PRY[k] + 13, (0.001,) * 3)
    vis(sl, [(1, PRY[k] + 13)])
# hero touchdown: fast RADIAL dust burst + 12 bouncing angular rock splinters across the floor
hero_land, hero_f = LANDED.get(0, (Vector((-0.3, 0.95, 0.3)), 147))
for j in range(6):
    a_ = j / 6 * 2 * math.pi + 0.4; dv = Vector((math.cos(a_), math.sin(a_) * 0.55, 0))
    p0 = Vector((hero_land.x, hero_land.y, 0.18)) + dv * 0.3
    pf = puff(hero_f, p0, 0.45, 1.5, 24, peak=0.9)
    Kvec(pf, "location", hero_f + 24, p0 + dv * 1.0 + Vector((0, 0, 0.22)), easing="EASE_OUT")
SPL = sorted([c for c in bpy.data.collections if c.name.startswith("ASTP_namaqualand")], key=lambda c: c.name)
rs_ = random.Random(77)
for j in range(12 if SPL else 0):
    src_k = 0 if j < 8 else (1 if j < 10 else 2)
    pl, f0 = LANDED.get(src_k, (hero_land, hero_f))
    c_ = SPL[j % len(SPL)]; sz_ = Vector(c_.get("size", (0.2, 0.2, 0.2))); size = rs_.uniform(0.07, 0.13); s_ = size / max(sz_)
    e = C.empty(f"FXA_Splinter_{j:02d}", FXC, (0, 0, 0), size=0.05); e.instance_type = "COLLECTION"; e.instance_collection = c_
    e.scale = (s_,) * 3
    a_ = rs_.uniform(0, 2 * math.pi); sp_ = rs_.uniform(1.3, 2.8)
    p = Vector((pl.x, pl.y, 0.25)) + Vector((math.cos(a_), math.sin(a_), 0)) * 0.25
    v = Vector((math.cos(a_) * sp_, math.sin(a_) * sp_ * 0.7, rs_.uniform(1.2, 2.6)))
    w_ = Vector((rs_.uniform(-14, 14), rs_.uniform(-14, 14), rs_.uniform(-9, 9))); rot = Vector((rs_.uniform(0, 6), rs_.uniform(0, 6), rs_.uniform(0, 6)))
    rz = size * 0.32; bounces = 0
    for i in range(0, 34):
        Kvec(e, "location", f0 + i, p, interp="LINEAR"); Kvec(e, "rotation_euler", f0 + i, rot, interp="LINEAR")
        dt = 1 / 30.0; v.z -= 9.81 * dt; p = p + v * dt; rot = rot + w_ * dt
        if p.z < rz:
            p.z = rz; bounces += 1
            if bounces <= 2 and abs(v.z) > 0.6: v = Vector((v.x * 0.6, v.y * 0.6, -v.z * 0.33)); w_ *= 0.5
            else: v = Vector((v.x * 0.7, v.y * 0.7, 0.0)); w_ *= 0.6
        xr = S.floor_extent(min(max(p.y, 0.2), 3.3))
        if xr and not (xr[0] + 0.05 < p.x < xr[1] - 0.05): v.x = -v.x * 0.5; p.x = min(max(p.x, xr[0] + 0.05), xr[1] - 0.05)
        if p.y < 0.15 or p.y > 3.2: v.y = -v.y * 0.5; p.y = min(max(p.y, 0.15), 3.2)
    Kvec(e, "scale", 182, (s_,) * 3); Kvec(e, "scale", 189, (0.001,) * 3)       # swept away before the locked S03 beat
    vis(e, [(f0, 189)])
# S02 "freezing air CRACKS the ceiling": jagged branching cracks rip across the roof + the cut face, frost-lined edges
crk_core = reveal_mat("M_FXA_CrackCore", (0.030, 0.020, 0.013), rough=0.97)          # deep umber-black crevice (~#1A120C on screen)
crk_lip = bpy.data.materials.get("M_FXA_CrackLip")
if crk_lip is None:                                                                     # soft dark recess shading either side
    crk_lip, nt, b = C.new_mat("M_FXA_CrackLip"); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b.inputs["Base Color"].default_value = (0.045, 0.031, 0.020, 1); b.inputs["Roughness"].default_value = 0.95
    mask, sp = reveal_nodes(g)
    across = g.math("POWER", g.math("SUBTRACT", 1.0, g.math("ABSOLUTE", g.math("SUBTRACT", g.math("MULTIPLY", sp.outputs[1], 2.0), 1.0))), 1.6)
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader")
    g.l(g.math("MULTIPLY", g.math("MULTIPLY", mask, across), 0.45), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(b.outputs[0], mx.inputs[2])
    g.l(mx.outputs[0], out.inputs[0])
    try: crk_lip.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
def jag(p0, d0, length, step, rnd, amp, plane="xz"):
    pts = [Vector(p0)]; d = Vector(d0).normalized(); n_ = int(length / step)
    for i in range(n_):
        ang = rnd.uniform(-amp, amp)
        if plane == "xz": d = (Matrix.Rotation(ang, 3, "Y") @ d).normalized()
        else: d = (Matrix.Rotation(ang, 3, "Z") @ d).normalized()
        pts.append(pts[-1] + d * step * rnd.uniform(0.7, 1.3))
    return pts
def cut_face_top(x):
    ok, loc, nrm, idx = rock0.ray_cast(Vector((x, 0.004, 1.4)), Vector((0, 0, 1)), distance=4.0)
    return loc.z if ok else None
CRACKS = []
rc = random.Random(91)
for ci, (x0, f0) in enumerate(((-1.25, 91), (-0.25, 93), (0.85, 92))):
    zt = cut_face_top(x0)
    if zt is None: continue
    main = jag((x0, -0.014, zt - 0.02), (rc.uniform(-0.3, 0.3), 0, 1), 1.3, 0.08, rc, 0.6)
    CRACKS.append((main, f0, 12, 0.024))
    for bi in range(2):
        st = main[rc.randint(4, len(main) - 6)]
        br = jag(st, (rc.choice((-1, 1)) * rc.uniform(0.6, 1.0), 0, rc.uniform(0.4, 0.9)), rc.uniform(0.35, 0.6), 0.06, rc, 0.7)
        CRACKS.append((br, f0 + 5 + 2 * bi, 9, 0.015))
for ci, (p0, d0, f0) in enumerate((((-1.9, 0.25), (1.0, 0.55), 94), ((1.5, 0.3), (-0.7, 1.0), 96), ((-0.4, 0.2), (0.15, 1.0), 95))):
    raw = jag((p0[0], p0[1], 0), (d0[0], d0[1], 0), 2.6, 0.1, rc, 0.5, plane="xy")
    pts = []
    for q in raw:
        cz_ = ceiling_z(q.x, q.y)
        if cz_ is None or cz_ > 3.15: break
        pts.append(Vector((q.x, q.y, cz_ - 0.012)))
    if len(pts) > 4: CRACKS.append((pts, f0, 14, 0.03))
for ci, (pts, f0, dur, w) in enumerate(CRACKS):
    plane = (0, -1, 0) if abs(pts[0].y) < 0.05 else (0, 0, -1)
    nn = len(pts); hw = [w * (1 - 0.8 * i / max(1, nn - 1)) * (0.75 + 0.5 * rc.random()) for i in range(nn)]
    off = Vector(plane) * 0.004
    fr = strip_mesh(f"FXA_CrackLip_{ci:02d}", [p - off for p in pts], [h * 2.6 for h in hw], crk_lip, plane)
    co = strip_mesh(f"FXA_CrackCore_{ci:02d}", [p + off for p in pts], hw, crk_core, plane)
    for o_, lag in ((co, 0), (fr, 2)):
        K(o_, '["head"]', f0 + lag, 0.0, interp="LINEAR"); K(o_, '["head"]', f0 + lag + dur, 1.02, easing="EASE_OUT")
        K(o_, '["fade"]', 176, 1.0); K(o_, '["fade"]', 188, 0.0)
        vis(o_, [(f0 + lag, 188)])
# gravel + dust trickling from the fresh cracks in warning (f100-f126)
peb_m = bpy.data.materials["M_Limestone"]; npb = 0
for si, (x, y) in enumerate(((-0.95, 0.75), (0.15, 0.65), (0.75, 1.45))):
    cz_ = ceiling_z(x, y) or 2.7
    puff(101 + 4 * si, (x, y, cz_ - 0.1), 0.18, 0.7, 20)
    rp = random.Random(300 + si)
    for j in range(8):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=rp.uniform(0.010, 0.019))
        for v_ in bm.verts: v_.co *= rp.uniform(0.7, 1.25)
        pb = mesh_obj(f"FXA_Gravel_{npb:02d}", bm, peb_m); npb += 1; pb.visible_shadow = False
        f0 = 100 + 3 * j + si; p0 = Vector((x + rp.uniform(-0.05, 0.05), y + rp.uniform(-0.05, 0.05), cz_ - 0.02))
        nf_ = int(math.sqrt(2 * (p0.z - 0.02) / 9.81) * 30)
        for i in range(nf_ + 1):
            t = i / 30.0; Kvec(pb, "location", f0 + i, (p0.x, p0.y, max(0.02, p0.z - 0.5 * 9.81 * t * t)), interp="LINEAR")
        vis(pb, [(f0, f0 + nf_ + 3)])
# S02 "FREEZING AIR": a curling tongue of icy pale-cyan frost vapour blasts in through the mouth and up along the ceiling
tongue_pts = [Vector(p) for p in ((-5.4, 1.05, 1.15), (-4.3, 1.12, 1.35), (-3.3, 1.2, 1.6), (-2.5, 1.18, 2.0), (-1.6, 1.08, 2.35),
                                    (-0.6, 1.0, 2.5), (0.4, 1.05, 2.5), (1.15, 1.2, 2.35), (1.45, 1.4, 2.05), (1.25, 1.6, 1.8))]
fine = []
for a, b in zip(tongue_pts, tongue_pts[1:]):
    for i in range(6): fine.append(a.lerp(b, i / 6))
fine.append(tongue_pts[-1])
tm_ = bpy.data.materials.get("M_FXA_FrostTongue")
if tm_ is None:
    tm_, nt, b = C.new_mat("M_FXA_FrostTongue"); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    mask, sp = reveal_nodes(g, soft=0.22)
    nz = g.n("ShaderNodeTexNoise", noise_dimensions="4D", Scale=5.5); nz.name = "REV_NOISE"; nz.inputs["Detail"].default_value = 6
    nz.inputs["Roughness"].default_value = 0.62; tc = g.n("ShaderNodeTexCoord"); g.l(tc.outputs["Object"], nz.inputs["Vector"])
    lw = g.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    soft = g.math("POWER", g.math("SUBTRACT", 1.0, lw.outputs["Facing"]), 2.6)
    a = g.math("MULTIPLY", g.math("MULTIPLY", mask, g.maprange(nz.outputs[0], 0.46, 0.80, 0.0, 1.0)), soft)
    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.62, 0.86, 1.0, 1); em.inputs["Strength"].default_value = 0.9
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader")
    g.l(g.math("MULTIPLY", a, 0.28), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])
    nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: tm_.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); rings = []; segs = 10
Ltot = sum((b - a).length for a, b in zip(fine, fine[1:])); acc = 0.0
for i, p in enumerate(fine):
    if i: acc += (p - fine[i - 1]).length
    u = acc / Ltot; t = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
    n1 = t.cross(Vector((0, 0, 1))).normalized(); n2 = t.cross(n1).normalized()
    r = 0.07 + 0.24 * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.8 + 0.03 * math.sin(u * 23)
    rings.append(([bm.verts.new(p + (n1 * math.cos(2 * math.pi * k / segs) + n2 * math.sin(2 * math.pi * k / segs) * 0.75) * r) for k in range(segs)], u))
for (r0, u0), (r1, u1) in zip(rings, rings[1:]):
    for k in range(segs):
        f = bm.faces.new((r0[k], r1[k], r1[(k + 1) % segs], r0[(k + 1) % segs]))
        for lp, uv in zip(f.loops, ((u0, k / segs), (u1, k / segs), (u1, (k + 1) / segs), (u0, (k + 1) / segs))): lp[uvl].uv = uv
tongue = mesh_obj("FXA_FrostTongue", bm, tm_); tongue.visible_shadow = False
for p_ in tongue.data.polygons: p_.use_smooth = True
tongue["head"] = 0.0; tongue["tail"] = 0.0; tongue["fade"] = 1.0
K(tongue, '["head"]', 79, 0.0, interp="LINEAR"); K(tongue, '["head"]', 101, 1.03, easing="EASE_OUT")
K(tongue, '["tail"]', 94, 0.0, easing="EASE_IN"); K(tongue, '["tail"]', 124, 1.0)
TN = tm_.node_tree
K(TN, 'nodes["REV_NOISE"].inputs["W"].default_value', 79, 0.0, interp="LINEAR"); K(TN, 'nodes["REV_NOISE"].inputs["W"].default_value', 124, 2.6, interp="LINEAR")
vis(tongue, [(79, 124)])
# crack opening (variant swap f95) + ceiling dust trickles + small tremor
for x in (-1.35, -0.55, 0.25, 1.05):
    puff(95, (x, 1.3, 2.7), 0.25, 0.9, 22)
shake(95, 8, 0.30, seed=9)

# stone arches: piers rise course by course from both sides, voussoirs pair inward, keystone drops on f265
def grow(o, f_land, dur=4):
    """build-on from the ground: z-scale 0.04 -> 1.02 -> 1 with the bottom face pinned (affine keys, same easing)."""
    b = o.location.copy(); lo = min((o.matrix_world @ Vector(c)).z for c in o.bound_box); hz = b.z - lo
    for f, sz in ((f_land - dur, 0.04), (f_land, 1.02), (f_land + 2, 1.0)):
        Kvec(o, "scale", f, (1.0, 1.0, sz)); Kvec(o, "location", f, (b.x, b.y, lo + hz * sz))
    for p in [o] + list(o.children): vis(p, [(f_land - dur, N)])


def place(o, f_land, off=(0, 0, 0.30), dur=5, settle=0.008):
    b = o.location.copy()
    Kvec(o, "location", f_land - dur, b + Vector(off), interp="BEZIER", easing="EASE_IN")
    Kvec(o, "location", f_land, b + Vector((0, 0, -settle)))
    Kvec(o, "location", f_land + 2, b)
    for p in [o] + list(o.children): vis(p, [(f_land - dur, N)])

arch_stones = []; ARCH_X0 = {1: -0.27, 2: -0.85}
for rib, f_start in ((2, 213), (1, 219)):
    piers = {s: sorted([o for o in bpy.data.objects if o.name.startswith(f"ARCH_{rib}_P{s}")], key=lambda o: o.location.z) for s in "LR"}
    for lvl in range(max(len(piers["L"]), len(piers["R"]))):
        for s in "LR":
            if lvl < len(piers[s]): place(piers[s][lvl], f_start + 3 * lvl + (1 if s == "R" else 0)); arch_stones.append(piers[s][lvl])
    vous = sorted([o for o in bpy.data.objects if o.name.startswith(f"ARCH_{rib}_V")], key=lambda o: o.name)
    n = len(vous); kmid = n // 2; f = f_start + 3 * len(piers["L"]) + 3
    for i in range(kmid):
        for v in (vous[i], vous[n - 1 - i]):
            out = (v.location - Vector((ARCH_X0[rib], v.location.y, 0.95))).normalized()
            place(v, f, off=tuple(out * 0.22 + Vector((0, 0, 0.12)))); arch_stones.append(v)
        f += 3 if rib == 1 else 2
    ks = vous[kmid]; arch_stones.append(ks)
    if rib == 1:
        place(ks, 265, off=(0, 0, 0.75), dur=8, settle=0.02)
        puff(265, ks.location + Vector((0, 0, 0.1)), 0.35, 1.3, 20); shake(265, 6, 0.22, seed=3)
    else:
        place(ks, f + 1, off=(0, 0, 0.45), dur=6)
# peach STONE ARCH hull (inverted shell around every stone of both ribs)
bm = bmesh.new()
for st in arch_stones:
    tmp = bmesh.new(); tmp.from_mesh(st.data); tmp.transform(st.matrix_world)
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces); tmp.normal_update()
    for v in tmp.verts: v.co += v.normal * 0.024
    bmesh.ops.reverse_faces(tmp, faces=tmp.faces)
    me = bpy.data.meshes.new("_tmp_hull"); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
pa = mesh_obj("FXA_Peach_StoneArch", bm, peach_mat()); pa.visible_shadow = False
pk = TS["peach_terms"][0]; peach_fade(pa, pk["frame_start"], pk["frame_end"], pk["frame_end"] + 10)       # 265 -> 280 -> 0 by 290
log("arch stones", len(arch_stones))


# =================================================================== 3. C2 groundwater: veins seep -> puddle -> trench in 4 bites -> drain out
LM = bpy.data.materials["M_Limestone"].node_tree
def Knode(nt, name, f, v, interp=None):
    K(nt, f'nodes["{name}"].outputs[0].default_value', f, v, interp=interp)
for f, v in ((1, 0.0), (340, 0.0), (422, 1.0), (520, 1.0), (590, 0.25), (606, 0.0)): Knode(LM, "WET_FAC", f, v)
# puddle
bm = bmesh.new(); ring = []
for i in range(40):
    a = i / 40 * 2 * math.pi; rr = 1.0 + 0.22 * math.sin(3 * a + 1) + 0.12 * math.sin(7 * a)
    ring.append(bm.verts.new((rr * math.cos(a) * 0.95, rr * math.sin(a) * 0.75, 0.0)))
c0 = bm.verts.new((0, 0, 0)); [bm.faces.new((c0, ring[i], ring[(i + 1) % 40])) for i in range(40)]
pud = mesh_obj("FXA_Puddle", bm, water_mat()); pud.location = (-0.75, 2.75, 0.006); pud.visible_shadow = False
for f, s in ((397, 0.01), (428, 1.0), (512, 1.0), (548, 0.01)): Kvec(pud, "scale", f, (s, s, 1))
Kvec(pud, "location", 512, (-0.75, 2.75, 0.006)); Kvec(pud, "location", 548, (-1.55, 2.55, 0.006))
vis(pud, [(397, 548)])
rip_m = bpy.data.materials.get("M_Ripple")
if rip_m is None:
    rip_m, nt_, b_ = C.new_mat("M_Ripple"); g_ = C.NB(nt_); out_ = next(n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL")
    at_ = g_.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="fade")
    em_ = g_.n("ShaderNodeEmission"); em_.inputs["Color"].default_value = (0.55, 0.65, 0.72, 1); em_.inputs["Strength"].default_value = 0.9
    tr_ = g_.n("ShaderNodeBsdfTransparent"); mx_ = g_.n("ShaderNodeMixShader")
    g_.l(at_.outputs["Fac"], mx_.inputs[0]); g_.l(tr_.outputs[0], mx_.inputs[1]); g_.l(em_.outputs[0], mx_.inputs[2])
    nt_.nodes.remove(b_); g_.l(mx_.outputs[0], out_.inputs[0])
    try: rip_m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
rd = random.Random(55)
for i, fhit in enumerate(range(410, 522, 14)):
    px, py = -0.75 + rd.uniform(-0.45, 0.45), 2.75 + rd.uniform(-0.3, 0.3)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.016)
    dr = mesh_obj(f"FXA_Drip_{i:02d}", bm, water_mat()); dr.scale = (1, 1, 1.8); dr.visible_shadow = False
    ztop_ = 2.75; nf_ = int(math.sqrt(2 * (ztop_ - 0.02) / 9.81) * 30)
    for k in range(nf_ + 1):
        t = k / 30.0; Kvec(dr, "location", fhit - nf_ + k, (px, py, max(0.02, ztop_ - 0.5 * 9.81 * t * t)), interp="LINEAR")
    vis(dr, [(fhit - nf_, fhit)])
    for rr_, dl in ((0, 0), (1, 4)):
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=32, radius=1.0)
        rg_ = mesh_obj(f"FXA_Ripple_{i:02d}_{rr_}", bm, rip_m); rg_.visible_shadow = False
        sol = rg_.modifiers.new("w", "SOLIDIFY"); sol.thickness = 0.02
        rg_.location = (px, py, 0.012); rg_["fade"] = 0.0
        Kvec(rg_, "scale", fhit + dl, (0.02, 0.02, 1)); Kvec(rg_, "scale", fhit + dl + 22, (0.42, 0.42, 1), easing="EASE_OUT")
        K(rg_, '["fade"]', fhit + dl, 0.85); K(rg_, '["fade"]', fhit + dl + 22, 0.0)
        vis(rg_, [(fhit + dl, fhit + dl + 22)])
# trench bites: chips on parabolic arcs + chisel dust
chip_mat = bpy.data.materials["M_Limestone"]
BITES = [(452, (-1.70, 4.00)), (462, (-1.93, 3.18)), (472, (-1.71, 2.52)), (482, (-2.75, 1.72))]
nchip = 0
for bi, (fb, (bx, by)) in enumerate(BITES):
    puff(fb, (bx, by, 0.12), 0.25, 0.8, 16)
    r = random.Random(70 + bi)
    for j in range(7):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r.uniform(0.022, 0.04))
        for v in bm.verts: v.co *= r.uniform(0.7, 1.2)
        ch = mesh_obj(f"FXA_Chip_{nchip:02d}", bm, chip_mat); nchip += 1
        p0 = Vector((bx + r.uniform(-0.15, 0.15), by + r.uniform(-0.15, 0.15), 0.02))
        vel = Vector((r.uniform(-1.3, 1.3), r.uniform(-1.4, 0.6), r.uniform(1.6, 2.6)))
        spin = Vector((r.uniform(-12, 12), r.uniform(-12, 12), r.uniform(-12, 12)))
        landed_ = None; fland = None
        for i in range(0, 22):
            t = i / 30.0; p = p0 + vel * t + Vector((0, 0, -0.5 * 9.81 * t * t))
            if landed_ is None and p.z < 0.02 and i > 2: landed_ = Vector((p.x, p.y, 0.02)); fland = fb + i
            q = landed_ if landed_ is not None else p
            tt = (fland - fb) / 30.0 if fland is not None else t
            Kvec(ch, "location", fb + i, q, interp="LINEAR"); Kvec(ch, "rotation_euler", fb + i, spin * tt, interp="LINEAR")
        vis(ch, [(fb, fb + 26)])
# FINAL water: ONE continuous, gently winding glossy stream -- along the chiselled trench, up a smooth ramp over the
# sealed outlet lip and down the soft groove on the mossy slope (no tube, no L-bend, no step, no separate patches).
st_xy, u0 = S.wall_cross()
dpath = S.drain_path()
def chaikin(P, it=2, c=0.18):
    for _ in range(it):
        Q = [P[0]]
        for a, b in zip(P, P[1:]): Q += [a.lerp(b, c), a.lerp(b, 1 - c)]
        Q.append(P[-1]); P = Q
    return P
tp = [Vector(p) for p in S.TRENCH_PATH[:-2]] + [Vector((st_xy.x, st_xy.y, S.TRENCH_PATH[-3][2] + (S.TRENCH_PATH[-2][2] - S.TRENCH_PATH[-3][2]) * u0))]
tp = chaikin(tp)
inner = []
for a, b in zip(tp, tp[1:]):
    n_ = max(1, int((b - a).length / 0.05))
    for i in range(n_): inner.append(a.lerp(b, i / n_))
BED = [p.z for p in inner] + [None] * 0                     # chiselled trench bed height per inner station
inner = [Vector((p.x, p.y, p.z * 0.45)) for p in inner]
outer = [Vector((q.x, q.y, S.outlet_ground(q.x, q.y) - 0.040)) for q in dpath]
rpts = inner + outer
L_ = [0.0]
for a, b in zip(rpts, rpts[1:]): L_.append(L_[-1] + (Vector(b[:2]) - Vector(a[:2])).length)
s_wall = L_[len(inner) - 1]
zs = [p.z for p in rpts]                                    # gaussian-smoothed surface (0.18 m sigma) around the lip
for i in range(len(rpts)):
    if abs(L_[i] - s_wall) > 0.9: continue
    ws = [(math.exp(-((L_[j] - L_[i]) / 0.18) ** 2), zs[j]) for j in range(len(rpts)) if abs(L_[j] - L_[i]) < 0.6]
    rpts[i].z = sum(a * b for a, b in ws) / sum(a for a, b in ws)
# plug under the lip: from 0.5 m up the trench to past the chiselled stub, top = water surface - 1.4 cm + groove shape
ta_, tb_ = Vector(S.TRENCH_PATH[-3][:2]), Vector(S.TRENCH_PATH[-2][:2])
s_stub = s_wall + (tb_ + (tb_ - ta_).normalized() * 0.16 - st_xy).length + 0.05
bm = bmesh.new(); rows = []
lats = (-0.15, -0.10, -0.05, 0.0, 0.05, 0.10, 0.15)
for i, p in enumerate(rpts):
    if not (s_wall - 0.22 <= L_[i] <= s_stub): continue
    dq = (Vector(rpts[min(i + 1, len(rpts) - 1)][:2]) - Vector(rpts[max(i - 1, 0)][:2])).normalized(); nrm2 = Vector((-dq.y, dq.x))
    zc = p.z - 0.014; gl = S.outlet_ground(p.x, p.y)
    rw = max(0.0, min(1.0, (L_[i] - (s_wall - 0.22)) / 0.18)); rw = rw * rw * (3 - 2 * rw)   # upstream end ramps to the bed
    if i < len(BED): zc = (BED[i] + 0.004) * (1 - rw) + zc * rw
    top = [bm.verts.new((p.x + nrm2.x * l, p.y + nrm2.y * l, min(zc + S.groove_dz(l) - S.groove_dz(0.0), gl + S.groove_dz(l)) + 0.001)) for l in lats]
    bot = [bm.verts.new((p.x + nrm2.x * l, p.y + nrm2.y * l, gl - 0.45)) for l in (lats[-1], lats[0])]
    rows.append(top + bot)
nr = len(rows[0])
for r0_, r1_ in zip(rows, rows[1:]):
    for k_ in range(nr): bm.faces.new((r0_[k_], r0_[(k_ + 1) % nr], r1_[(k_ + 1) % nr], r1_[k_]))
bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
plug = mesh_obj("FXA_OutletPlug", bm, bpy.data.materials["M_Limestone"], "01_Terrain")
for p_ in plug.data.polygons: p_.use_smooth = True
vis(plug, [(482, N)])
log(f"outlet plug: {len(rows)} stations (ramped, groove-surface top)")
hw = [0.075] * len(inner) + [0.075 + 0.025 * min(1.0, i / 12) for i in range(len(outer))]
wr_m = bpy.data.materials.get("M_FXA_WaterRibbon")
if wr_m is None:
    wr_m, nt_, b_ = C.new_mat("M_FXA_WaterRibbon"); g_ = C.NB(nt_); out_ = next(n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL")
    b_.inputs["Base Color"].default_value = (0.030, 0.036, 0.040, 1); b_.inputs["Roughness"].default_value = 0.03
    b_.inputs["IOR"].default_value = 1.33; b_.inputs["Coat Weight"].default_value = 0.7; b_.inputs["Coat Roughness"].default_value = 0.02
    b_.inputs["Emission Color"].default_value = (0.07, 0.22, 0.34, 1); b_.inputs["Emission Strength"].default_value = 0.10
    mk_, sp_ = reveal_nodes(g_, soft=0.02)
    side = g_.math("POWER", g_.math("SUBTRACT", 1.0, g_.math("ABSOLUTE", g_.math("SUBTRACT", g_.math("MULTIPLY", sp_.outputs[1], 2.0), 1.0))), 0.35)
    tr_ = g_.n("ShaderNodeBsdfTransparent"); mx_ = g_.n("ShaderNodeMixShader")
    g_.l(g_.math("MULTIPLY", mk_, side), mx_.inputs[0]); g_.l(tr_.outputs[0], mx_.inputs[1]); g_.l(b_.outputs[0], mx_.inputs[2]); g_.l(mx_.outputs[0], out_.inputs[0])
ribbon = strip_mesh("FXA_Water_Stream", rpts, hw, wr_m, (0, 0, 1))
if sum(p_.normal.z for p_ in ribbon.data.polygons) < 0: ribbon.data.flip_normals()      # glossy surface faces UP
for p_ in ribbon.data.polygons: p_.use_smooth = True
u_wall = s_wall / L_[-1]
K(ribbon, '["head"]', 505, 0.0, interp="LINEAR"); K(ribbon, '["head"]', 578, 1.02, easing="EASE_OUT")
K(ribbon, '["tail"]', 596, 0.0, easing="EASE_IN"); K(ribbon, '["tail"]', 640, u_wall)
K(ribbon, '["tail"]', 800, u_wall, easing="EASE_IN"); K(ribbon, '["tail"]', 832, 1.02)
vis(ribbon, [(505, 832)])
log(f"water stream: {len(rpts)} stations, {L_[-1]:.2f} m, wall at u={u_wall:.3f}")
# sleek FLAT icy-blue flow arrows hugging the stream surface
blue = glow_mat("M_Arrow_FlowFlat", (0.10, 0.48, 1.0), 0.75)
i_c = min(range(len(inner)), key=lambda i: (Vector(inner[i][:2]) - Vector(S.TRENCH_PATH[-3][:2])).length)   # last trench corner
apts = [p + Vector((0, 0, 0.012)) for p in rpts[i_c:]]
arrows_along("Drain", apts, blue, [522, 532, 542, 552, 564], 40, size=1.0, maker=arrow_flat)   # last spawn would pass under the lens
# peach DRAIN TRENCH outline: closed rim loop around the inside part of the trench
P2 = [Vector(p[:2]) for p in S.TRENCH_PATH[:-1]] + [Vector((-3.25, 1.53))]
def offs(sgn):
    out = []
    for i, p in enumerate(P2):
        d = (P2[min(i + 1, len(P2) - 1)] - P2[max(i - 1, 0)]).normalized(); nrm = Vector((-d.y, d.x)) * sgn
        q = p + nrm * 0.17; out.append((q.x, q.y, 0.03))
    return out
rim = offs(1) + offs(-1)[::-1]
pt = tube_curve("FXA_Peach_DrainTrench", rim, peach_mat(), radius=0.022, cyclic=True)
pk = TS["peach_terms"][1]; peach_fade(pt, pk["frame_start"], pk["frame_end"], pk["frame_end"] + 12)      # 481 -> 496 -> 0 by 508


# =================================================================== 4. C3 wind + front wall course by course, door, window
vis(O("FX_WindStreaks"), [])
def alpha_glow(name, col, strength, alpha):
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, b = C.new_mat(name); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
    g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2]); nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
    return m
wind_a = alpha_glow("M_Arrow_Wind", (0.138, 0.565, 1.0), 1.7, 0.92)           # #68C6FF icy blue, crisp
wind_r = alpha_glow("M_Wind", (0.35, 0.65, 1.0), 1.3, 0.42)
Mw_, Lw_ = S.wall_matrix(); R3 = Mw_.to_3x3(); n_out = -(R3 @ Vector((1, 0, 0))).normalized()
def wall_pt(t_, s_, z_): return Mw_ @ Vector((t_, s_, z_))
WIND_END = 788
def wind_flow(tag, pts, spawns, travel, end_frame, ribbons=2):
    arr = arrows_along(tag, pts, wind_a, spawns, travel, size=1.25, maker=arrow_sleek)
    for a_, f0 in zip(arr, spawns): vis(a_, [(f0, min(f0 + travel, end_frame))])
    for k in range(ribbons):
        wav = [(x, y, z + 0.05 * math.sin(i * 1.7 + k)) for i, (x, y, z) in enumerate(pts)]
        rb = tube_curve(f"FXA_WindRibbon_{tag}_{k}", wav, wind_r, radius=0.010)
        rb.data.bevel_factor_mapping_start = "SPLINE"; rb.data.bevel_factor_mapping_end = "SPLINE"
        ph = spawns[0] + 7 * k
        K(rb.data, "bevel_factor_end", ph, 0.0, interp="LINEAR"); K(rb.data, "bevel_factor_end", ph + 20, 1.0, interp="LINEAR")
        K(rb.data, "bevel_factor_start", ph + 8, 0.0, interp="LINEAR"); K(rb.data, "bevel_factor_start", ph + 28, 1.0, interp="LINEAR")
        for fc in fcurves(rb.data): fc.modifiers.new("CYCLES")
        vis(rb, [(ph, end_frame - 2)])
# phase A (636-716): through the open mouth, y >= 1.45 so the paths clear the front arch's left pier (y 0.73-1.17)
for j, (yb, zb) in enumerate(((1.5, 0.8), (1.95, 1.35), (2.35, 0.95), (1.75, 1.85))):
    pts = [(-4.6, yb - 0.2, zb + 0.12), (-3.6, yb - 0.05, zb + 0.04), (-2.6, yb + 0.08, zb), (-1.6, yb + 0.25, zb - 0.06), (-0.7, yb + 0.45, zb - 0.1)]
    wind_flow(f"WindA{j}", pts, list(range(638 + 3 * j, 699, 10)), 18, 716)
# phase B (719-788): only the door and window gaps are left open -> wind squeezes through them, then cuts off
for tag, (sm_, zm_, last) in (("Door", ((S.DOOR_S[0] + S.DOOR_S[1]) / 2, 1.05, 762)), ("Win", ((S.WIN_S[0] + S.WIN_S[1]) / 2, (S.WIN_Z[0] + S.WIN_Z[1]) / 2, 768))):
    c_ = wall_pt(0.0, sm_, zm_)
    pts = [tuple(c_ + n_out * 1.7 + Vector((0, 0, 0.12))), tuple(c_ + n_out * 0.8 + Vector((0, 0, 0.03))), tuple(c_),
           tuple(c_ - n_out * 1.0 - Vector((0, 0, 0.05))), tuple(c_ - n_out * 1.9 - Vector((0, 0, 0.08)))]
    wind_flow(f"Wind{tag}", pts, list(range(721, last, 9)), 18, WIND_END if tag == "Win" else 781, ribbons=1)
COURSE = {0: 719, 1: 725, 2: 731, 3: 739, 4: 745, 5: 751, 6: 757, 7: 765, 8: 773, 9: 778}
for o in bpy.data.objects:
    if o.name.startswith(("WALL_C", "WALL_Seal")):
        k = int(o.name[-2:]); grow(o, COURSE.get(k, 778 + 4 * (k - 9)), dur=4)
grow(O("WALL_Lintel_Sill"), 735, dur=3); grow(O("WALL_Lintel_Win"), 761, dur=3); grow(O("WALL_Lintel_Door"), 769, dur=3)
grow(O("DOOR_Frame"), 744, dur=4)
door = O("DOOR_Oak"); r0 = door.rotation_euler.copy()
vis(door, [(744, N)]); vis(O("DOOR_Iron"), [(744, N)])
Kvec(door, "rotation_euler", 744, (r0.x, r0.y, r0.z - math.radians(78)))
Kvec(door, "rotation_euler", 783, (r0.x, r0.y, r0.z - math.radians(78)), easing="EASE_IN")
Kvec(door, "rotation_euler", 790, (r0.x, r0.y, r0.z + math.radians(1.6)))
Kvec(door, "rotation_euler", 793, (r0.x, r0.y, r0.z))
Kvec(door, "rotation_euler", 795, (r0.x, r0.y, r0.z), interp="CONSTANT"); Kvec(door, "rotation_euler", N, (r0.x, r0.y, r0.z), interp="CONSTANT")
shake(791, 5, 0.15, seed=21)
win = O("WINDOW_Frame"); wl = win.location.copy(); nrm_out = -(win.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
vis(win, [(802, N)]); vis(O("WINDOW_Glass"), [(802, N)])
Kvec(win, "location", 802, wl + nrm_out * 0.55); Kvec(win, "scale", 802, (0.9, 0.9, 0.9))
Kvec(win, "location", 811, wl - nrm_out * 0.012); Kvec(win, "scale", 811, (1.0, 1.0, 1.0)); Kvec(win, "location", 814, wl)


# =================================================================== 5. C4 hearth, firewood, fire
puff(848, (S.HX, S.HY + 0.3, 0.9), 0.35, 1.3, 20)                          # recess carved (variant swap f846)
HS = {0: 855, 1: 858, 2: 860, 3: 863, 4: 866, 5: 869, 6: 871}
for o in bpy.data.objects:
    if o.name.startswith("HEARTH_Stone_"): place(o, HS[int(o.name[-2:])], dur=4)
place(O("HEARTH_Mantel"), 874, dur=4)
for n in ("HEARTH_Iron", "HEARTH_Grate", "HEARTH_VentHole"): vis(O(n), [(876, N)])
hatch = O("HEARTH_Hatch"); hl = hatch.location.copy(); vis(hatch, [(876, N)])
Kvec(hatch, "location", 1233, hl); Kvec(hatch, "location", 1236, hl + Vector((0, 0, 0.05)))
Kvec(hatch, "location", 1241, hl + Vector((0.50, 0.0, 0.02)), easing="EASE_OUT"); Kvec(hatch, "location", 1243, hl + Vector((0.50, 0.0, -0.01)))
puff(1241, (S.HX, S.HY - 0.57, 0.22), 0.2, 0.7, 14)
alc = O("FIREWOOD_Alcove"); place(alc, 862, off=(0, 0, 0.3), dur=4)
stk = O("FIREWOOD_Stack")
if stk:
    lo = min((stk.matrix_world @ Vector(c)).z for c in stk.bound_box)
    ctr = sum((stk.matrix_world @ Vector(c) for c in stk.bound_box), Vector()) / 8
    set_origin(stk, (ctr.x, ctr.y, lo)); vis(stk, [(865, N)])
    Kvec(stk, "scale", 865, (1, 1, 0.02)); Kvec(stk, "scale", 882, (1, 1, 1.0))
logs = O("FX_CharLogs"); ll = logs.location.copy(); vis(logs, [(878, N)])
Kvec(logs, "location", 878, ll + Vector((0, 0, 0.45)), easing="EASE_IN"); Kvec(logs, "location", 883, ll + Vector((0, 0, -0.006))); Kvec(logs, "location", 885, ll)
vis(O("FX_Embers"), [(886, N)])
fl = O("FX_Flames"); set_origin(fl, (S.HX, S.HY + 0.18, 0.18)); vis(fl, [(887, N)])
for f, s in ((887, (0.15, 0.15, 0.02)), (891, (0.9, 0.9, 1.25)), (895, (1, 1, 1))): Kvec(fl, "scale", f, s)
FM = bpy.data.materials["M_FlameCard"].node_tree
K(FM, 'nodes["FLAME_NOISE"].inputs["W"].default_value', 1, 0.0, interp="LINEAR"); K(FM, 'nodes["FLAME_NOISE"].inputs["W"].default_value', N, 95.0, interp="LINEAR")


# =================================================================== 6. C5 carbon monoxide + chimney bore + intake vent + draft
co = O("VOL_CarbonMonoxide"); vis(co, [(931, 1322)])
CO = bpy.data.materials["M_Vol_CO"].node_tree
def Kco(f, dens, zmin, zmax):
    K(CO, 'nodes["DENSITY_SCALE"].outputs[0].default_value', f, dens)
    K(CO, 'nodes["RAMP_2"].inputs[1].default_value', f, zmin); K(CO, 'nodes["RAMP_2"].inputs[2].default_value', f, zmax)
Kco(1, 0.0, 2.85, 3.0); Kco(931, 0.0, 2.85, 3.0); Kco(944, 0.6, 2.6, 2.95); Kco(1010, 0.85, 1.95, 2.6)
Kco(1090, 1.45, 1.45, 2.0); Kco(1101, 1.45, 1.45, 2.0); Kco(1180, 1.1, 1.6, 2.2); Kco(1240, 0.75, 1.9, 2.5); Kco(1290, 0.35, 2.5, 2.9); Kco(1320, 0.0, 2.85, 3.0)
pvc = next(n for n in CO.nodes if n.type == "PRINCIPLED_VOLUME")          # ominous grey-amber, not pink
pvc.inputs["Color"].default_value = (0.22, 0.24, 0.15, 1); pvc.inputs["Absorption Color"].default_value = (0.30, 0.33, 0.18, 1)
pvc.inputs["Emission Strength"].default_value = 0.02
if CO.nodes.get("VOL_NOISE"):
    K(CO, 'nodes["VOL_NOISE"].inputs["W"].default_value', 1, 0.0, interp="LINEAR"); K(CO, 'nodes["VOL_NOISE"].inputs["W"].default_value', N, 40.0, interp="LINEAR")
# bore progress dust (variant swaps 1136/1146/1156/1166) + breakthrough eruption into the blizzard (1175)
for f, h in zip((1136, 1146, 1156, 1166), S.FLUE_STAGES):
    puff(f, (S.HX, 0.6, h - 0.25), 0.3, 1.0, 16)
    shake(f, 4, 0.08, seed=f)
puff(1175, (S.HX, 1.2, S.ZTOP0 + 0.55), 0.5, 2.4, 34, peak=1.4, col=(0.32, 0.21, 0.12))   # earthy rock dust
shake(1175, 8, 0.3, seed=11)
cap = O("CHIMNEY_Cap"); place(cap, 1186, off=(0, 0, 0.6), dur=6)
# draft (white-grey) up the bore and out of the cap, fresh-air intake (blue) up through the vent grate
grey = glow_mat("M_Arrow_Draft", (0.78, 0.80, 0.82), 2.2)
cap_top = max((cap.matrix_world @ Vector(c)).z for c in cap.bound_box)
dpts = [(S.HX, 1.55, 0.75), (S.HX, 1.72, 1.55), (S.HX, 1.35, 2.45), (S.HX, 1.0, 3.4), (S.HX, 1.0, 5.2), (S.HX, 1.3, cap_top + 0.15), (S.HX + 0.35, 1.6, cap_top + 0.75)]
arrows_along("DraftBore", [(S.HX, 1.55, 0.75), (S.HX, 1.72, 1.55), (S.HX, 1.35, 2.45), (S.HX, 1.0, 3.4), (S.HX, 1.0, S.FLUE_STAGES[3] - 0.1)],
             grey, [1146, 1152, 1158, 1164, 1170], 18, size=0.85)
arrows_along("DraftOut", dpts, grey, [1178, 1186], 26)
arrows_along("Draft", dpts, grey, [1272, 1280, 1288, 1296, 1304], 34)       # camera is back up the flue by then
ipts = [(S.HX - 0.05, S.HY - 0.57, 0.02), (S.HX, S.HY - 0.55, 0.30), (S.HX, S.HY - 0.05, 0.42), (S.HX, S.HY + 0.30, 0.55)]
cyan = glow_mat("M_Arrow_Cyan", (0.107, 0.672, 1.0), 3.0)                      # #5CD6FF
arrows_along("Intake", ipts, cyan, [1240, 1247, 1254, 1261, 1268, 1275, 1282, 1289, 1296], 20, size=1.1)
# peach CHIMNEY FLUE: two edge rails on the cut face that grow with the bore head, then fade
pk = TS["peach_terms"][2]; z_lo = 2.93; z_hi = S.ZTOP0 - 0.04          # never into the sky
for side in (-1, 1):
    x = S.HX + side * (S.FLUE_R + 0.045)
    rail = tube_curve(f"FXA_Peach_Flue_{'LR'[side > 0]}", [(x, -0.04, z_lo), (x, -0.04, z_hi)], peach_mat(), radius=0.022)
    rail.data.bevel_factor_mapping_end = "SPLINE"
    for f, h in ((1158, S.FLUE_STAGES[2]), (1166, S.FLUE_STAGES[3]), (1175, S.ZTOP0 + 0.2), (1186, z_hi)):
        K(rail.data, "bevel_factor_end", f, max(0.0, min(1.0, (h - z_lo) / (z_hi - z_lo))))
    peach_fade(rail, pk["frame_start"], 1178, 1190)


# =================================================================== 7. C6 thermal battery: 10 FEET pop, cold deflects, warm glow pulses back in
for n in ("OVL_10FT_Text", "OVL_10FT_TextOutline", "OVL_10FT_Arrow", "OVL_10FT_ArrowOutline"):
    o = O(n)
    if o.type == "MESH":
        ctr = sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8; set_origin(o, ctr)
    for f, s in ((1330, 0.01), (1334, 1.12), (1337, 0.96), (1340, 1.0), (1378, 1.0), (1390, 0.01)):
        Kvec(o, "scale", f, (s, s, s))
    vis(o, [(1330, 1390)])
icy = glow_mat("M_Arrow_Cold", (0.138, 0.565, 1.0), 3.0)                         # #68C6FF
amber = glow_mat("M_Arrow_Heat", (1.0, 0.392, 0.073), 3.0)                       # #FFA84C
for j, hx in enumerate(CP.COLD_X):
    arrows_along(f"Cold{j}", CP.cold_path(hx), icy, [1340 + j * 5, 1374 + j * 5, 1408 + j * 5, 1442 + j * 5], 30, size=1.4)
for f, v in ((1, 0.0), (1344, 0.0), (1352, 0.7), (1368, 0.45), (1394, 1.0), (1412, 0.55), (1430, 1.0), (1448, 0.55), (1466, 1.0), (1482, 0.6), (1500, 0.0)):
    Knode(LM, "THERMAL_FAC", f, v)
for j, (a, b) in enumerate(CP.HEAT):
    arrows_along(f"Heat{j}", [(a[0], -0.25, a[1]), (b[0], -0.25, b[1])], amber, [1348 + j * 2, 1396 + j * 2, 1430 + j * 2, 1464 + j * 2], 20, size=1.35)


# =================================================================== 8. C7 finish: gravel, planks, plaster, rug; dressing; S10 blizzard; steam
gr = O("FLOOR_Gravel"); sock = gr["reveal_socket"]; vis(gr, [(1496, 1566)])    # fully under the planks after f1562: off (Gate-6 budget)
GP = f'modifiers["gravel"].properties.inputs.{sock}.value'         # Blender 5.2 GN-modifier input path
K(gr, GP, 1, -9.0, interp="CONSTANT"); K(gr, GP, 1496, -3.6); K(gr, GP, 1522, 2.3)
planks = sorted([o for o in bpy.data.objects if o.name.startswith("FLOOR_P")], key=lambda o: (-o["row"], o.location.x))
n_p = len(planks)
for i, p in enumerate(planks):
    fl_ = 1521 + int(round(i * 40.0 / max(1, n_p - 1)))
    place(p, fl_, off=(0, 0, 0.22), dur=4, settle=0.004)
log("planks", n_p)
for f, v in ((1, 0.0), (1600, 0.0), (1628, 1.0)): Knode(LM, "PLASTER_FAC", f, v)
pp = []                                                     # peach LIME PLASTER: vault contour (raycast) at y = 2.6
from mathutils.bvhtree import BVHTree
rk = O("BAKE_Rock_M_flue"); ctr = Vector((-0.45, 2.6, 1.25))
bvh = BVHTree.FromPolygons([v.co.copy() for v in rk.data.vertices], [tuple(p.vertices) for p in rk.data.polygons])
for i in range(0, 43):
    a = math.radians(-12 + i * (204 / 42)); d = Vector((math.cos(a), 0, math.sin(a)))
    loc, nrm, idx, dist_ = bvh.ray_cast(ctr, d, 5.0)
    if loc is not None and loc.z > 0.12: pp.append(tuple(loc - d * 0.05))
pl = tube_curve("FXA_Peach_LimePlaster", pp, peach_mat(), radius=0.024)
pk = TS["peach_terms"][3]; peach_fade(pl, pk["frame_start"], 1625, 1638)
# rug unrolls toward the camera with a rolled log riding its front edge
rug = O("RUG_Wool"); roll = O("RUG_Roll"); ry0, ry1 = 0.08, S.HY - 0.70; L_ = ry1 - ry0
vis(rug, [(1673, N)]); vis(roll, [(1673, 1693)])
for f in range(1673, 1695, 2):
    p = smooth((f - 1673) / 20.0); rr = 0.075 * math.sqrt(max(0.0, 1 - p)) + 0.004
    Kvec(rug, "scale", f, (1, max(0.002, p), 1), interp="LINEAR")
    Kvec(roll, "location", f, (S.HX, ry1 - p * L_, 0.095 + rr), interp="LINEAR")
    Kvec(roll, "scale", f, (1, rr, rr), interp="LINEAR")
    Kvec(roll, "rotation_euler", f, (p * L_ / 0.05, 0, 0), interp="LINEAR")
# shelves carved + dressed, kettle hung (S10, while the camera rises outside)
puff(1578, (S.SHELF_X, S.back_wall_y(S.SHELF_X, 1.3) - 0.3, 1.3), 0.35, 1.2, 18)
for pl_ in [o for o in bpy.data.objects if o.name.startswith("NICHE_Plug_")]:
    vis(pl_, [(1578, 1593)]); Kvec(pl_, "scale", 1578, (1, 1, 1), easing="EASE_IN_OUT"); Kvec(pl_, "scale", 1592, (1, 0.02, 1))
props = sorted([o for o in bpy.data.objects if o.name.startswith("SHELF_")], key=lambda o: o.name)
for i, o in enumerate(props):
    f = 1594 + i; s0 = tuple(o.scale)
    Kvec(o, "scale", f, tuple(v * 0.01 for v in s0)); Kvec(o, "scale", f + 4, s0)
    vis(o, [(f, N)])
ket = O("PROP_Kettle"); set_origin(ket, (S.HX, S.HY + 0.115, 1.02)); vis(ket, [(1712, N)])     # pivot = crane hook
Kvec(ket, "scale", 1712, (0.02, 0.02, 0.02), easing="EASE_OUT"); Kvec(ket, "scale", 1724, (1.0, 1.0, 1.0))
# S10: blizzard thickens and drifts over the cliff, eases back for a seamless loop
bz = O("FX_Blizzard"); ds = bz["density_socket"]
for f, v in ((1, 0.45), (1702, 0.45), (1740, 1.0), (N, 1.0)): K(bz, f'modifiers["blizzard"].properties.inputs.{ds}.value', f, v)
BV = bpy.data.materials["M_Vol_Blizzard"].node_tree
for f, v in ((1, 0.45), (1702, 0.45), (1745, 1.8), (N, 1.8)): K(BV, 'nodes["DENSITY_SCALE"].outputs[0].default_value', f, v)
if BV.nodes.get("VOL_NOISE"):
    K(BV, 'nodes["VOL_NOISE"].inputs["W"].default_value', 1, 0.0, interp="LINEAR"); K(BV, 'nodes["VOL_NOISE"].inputs["W"].default_value', N, 30.0, interp="LINEAR")
# kettle steam wisps (looping cards)
sm = bpy.data.materials.get("M_Steam")
if sm is None:
    sm, nt, b = C.new_mat("M_Steam"); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tc = g.n("ShaderNodeTexCoord"); sp_ = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs["UV"], sp_.inputs[0])
    nz = g.n("ShaderNodeTexNoise", noise_dimensions="4D", Scale=4.0); nz.name = "STEAM_NOISE"; nz.inputs["Detail"].default_value = 3
    g.l(tc.outputs["Object"], nz.inputs["Vector"])
    prof = g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", sp_.outputs[0], math.pi)), g.math("SINE", g.math("MULTIPLY", sp_.outputs[1], math.pi)))
    at = g.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="fade")
    a_ = g.math("MULTIPLY", g.math("MULTIPLY", prof, g.maprange(nz.outputs[0], 0.3, 0.7, 0.45, 1.0)), at.outputs["Fac"])
    # warm rim: brighter + warmer where the card edge faces away (fresnel-ish via UV distance from the wisp core)
    rim = g.maprange(prof, 0.15, 0.55, 1.0, 0.0)
    ecol = g.mix(rim, (0.86, 0.84, 0.80), (1.0, 0.80, 0.58))
    em = g.n("ShaderNodeEmission"); g.l(ecol, em.inputs["Color"]); em.inputs["Strength"].default_value = 3.2
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader")
    g.l(g.math("MINIMUM", g.math("MULTIPLY", a_, 1.25), 0.92), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])
    nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: sm.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
SN = sm.node_tree
K(SN, 'nodes["STEAM_NOISE"].inputs["W"].default_value', 1, 0.0, interp="LINEAR"); K(SN, 'nodes["STEAM_NOISE"].inputs["W"].default_value', N, 70.0, interp="LINEAR")
spout = Vector((S.HX - 0.26, S.HY + 0.115, 0.715))                      # spout tip of the hanging kettle
for k in range(4):                                                   # 3-4 readable wisps (360p-proof)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(v) for v in ((-0.035, 0, 0), (0.035, 0, 0), (0.11, 0, 0.40), (-0.11, 0, 0.40))]
    f_ = bm.faces.new(vs)
    for lp, uv in zip(f_.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
    st = mesh_obj(f"FXA_Steam_{k}", bm, sm); st.visible_shadow = False; st["fade"] = 0.0
    ph = 1790 + k * 9
    for f, z, s, a, rz in ((ph, 0.0, 0.55, 0.0, -10), (ph + 4, 0.02, 0.8, 1.0, 0), (ph + 20, 0.15, 1.1, 0.9, 16), (ph + 36, 0.32, 1.45, 0.0, 30)):
        Kvec(st, "location", f, spout + Vector((-0.06 * z / 0.3 + 0.03 * math.sin(f * 0.22 + k), -0.03, z)), interp="LINEAR"); Kvec(st, "scale", f, (s, s, s), interp="LINEAR")
        Kvec(st, "rotation_euler", f, (0, math.radians(rz * 0.6), math.radians(-12 + 6 * k + rz)), interp="LINEAR")   # soft curl
        K(st, '["fade"]', f, a, interp="LINEAR")
    for fc in fcurves(st):
        if fc.data_path in ("location", "scale", "rotation_euler", '["fade"]'): fc.modifiers.new("CYCLES")
    vis(st, [(ph, N)])


# =================================================================== 8b. HOOK STORM (S01 f1-~100 and the S12 loop-back): fast slanted sleet + mist + pine sway
import cv_light as LT_
def hook_storm():
    ng = bpy.data.node_groups.get("GN_HookStorm")
    if ng: bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new("GN_HookStorm", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ds = ng.interface.new_socket("Density", in_out="INPUT", socket_type="NodeSocketFloat"); ds.default_value = 1.0
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    Nn = ng.nodes; Lk = ng.links.new
    gi = Nn.new("NodeGroupInput"); go = Nn.new("NodeGroupOutput")
    lo, hi = Vector((-18.0, -2.6, -2.0)), Vector((3.0, 9.0, 13.0)); wind = Vector((6.2, 2.4, -5.2))
    pts = Nn.new("GeometryNodePoints"); pts.inputs["Count"].default_value = 15000
    rv = Nn.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"; rv.inputs["Seed"].default_value = 23
    LT_._sock(rv.inputs, "Min", "VECTOR").default_value = lo; LT_._sock(rv.inputs, "Max", "VECTOR").default_value = hi
    st = Nn.new("GeometryNodeInputSceneTime")
    sc1 = Nn.new("ShaderNodeVectorMath"); sc1.operation = "SCALE"; sc1.inputs[0].default_value = wind; Lk(st.outputs["Seconds"], sc1.inputs["Scale"])
    rs = Nn.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; LT_._sock(rs.inputs, "Min", "VALUE").default_value = 0.75
    LT_._sock(rs.inputs, "Max", "VALUE").default_value = 1.35; rs.inputs["Seed"].default_value = 4
    sc2 = Nn.new("ShaderNodeVectorMath"); sc2.operation = "SCALE"; Lk(sc1.outputs[0], sc2.inputs[0]); Lk(LT_._sock(rs.outputs, "Value", "VALUE"), sc2.inputs["Scale"])
    add = Nn.new("ShaderNodeVectorMath"); add.operation = "ADD"; Lk(rv.outputs[0], add.inputs[0]); Lk(sc2.outputs[0], add.inputs[1])
    wrap = Nn.new("ShaderNodeVectorMath"); wrap.operation = "WRAP"; Lk(add.outputs[0], wrap.inputs[0])
    wrap.inputs[1].default_value = hi; wrap.inputs[2].default_value = lo
    Lk(wrap.outputs[0], pts.inputs["Position"])
    pos = Nn.new("GeometryNodeInputPosition"); sp = Nn.new("ShaderNodeSeparateXYZ"); Lk(pos.outputs[0], sp.inputs[0])
    def mr(sock, a0, a1):
        m = Nn.new("ShaderNodeMapRange"); m.clamp = True; Lk(sock, m.inputs[0])
        m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = a0, a1, 0.0, 1.0
        return m.outputs[0]
    def op(o_, a, b):
        m = Nn.new("ShaderNodeMath"); m.operation = o_; Lk(a, m.inputs[0]); Lk(b, m.inputs[1]); return m.outputs[0]
    keep = op("MAXIMUM", op("MAXIMUM", mr(sp.outputs[0], -3.5, -4.1), mr(sp.outputs[2], 6.4, 7.0)), mr(sp.outputs[1], -0.25, -0.8))
    edge = op("MULTIPLY", op("MULTIPLY", mr(sp.outputs[0], lo.x, lo.x + 1.0), mr(sp.outputs[0], hi.x, hi.x - 1.0)),
              op("MULTIPLY", op("MULTIPLY", mr(sp.outputs[2], lo.z, lo.z + 1.0), mr(sp.outputs[2], hi.z, hi.z - 1.0)),
                 op("MULTIPLY", mr(sp.outputs[1], lo.y, lo.y + 1.0), mr(sp.outputs[1], hi.y, hi.y - 1.0))))
    rd = Nn.new("FunctionNodeRandomValue"); rd.data_type = "FLOAT"; rd.inputs["Seed"].default_value = 31
    dens = Nn.new("FunctionNodeCompare"); dens.data_type = "FLOAT"; dens.operation = "LESS_THAN"
    Lk(LT_._sock(rd.outputs, "Value", "VALUE"), dens.inputs[0]); Lk(gi.outputs[1], dens.inputs[1])
    fade = op("MULTIPLY", op("MULTIPLY", keep, edge), dens.outputs[0])
    ico = Nn.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.0042; ico.inputs["Subdivisions"].default_value = 1
    al = Nn.new("FunctionNodeAlignRotationToVector"); al.axis = "Z"; al.inputs["Vector"].default_value = wind
    ip = Nn.new("GeometryNodeInstanceOnPoints"); Lk(pts.outputs[0], ip.inputs["Points"]); Lk(ico.outputs[0], ip.inputs["Instance"])
    Lk(al.outputs[0], ip.inputs["Rotation"])
    rsz = Nn.new("FunctionNodeRandomValue"); rsz.data_type = "FLOAT"; LT_._sock(rsz.inputs, "Min", "VALUE").default_value = 0.7
    LT_._sock(rsz.inputs, "Max", "VALUE").default_value = 1.4; rsz.inputs["Seed"].default_value = 12
    ro = LT_._sock(rsz.outputs, "Value", "VALUE"); cs = Nn.new("ShaderNodeCombineXYZ"); Lk(ro, cs.inputs[0]); Lk(ro, cs.inputs[1])
    Lk(op("MULTIPLY", ro, ro), cs.inputs[2]); cs_m = Nn.new("ShaderNodeVectorMath"); cs_m.operation = "MULTIPLY"
    Lk(cs.outputs[0], cs_m.inputs[0]); cs_m.inputs[1].default_value = (1.0, 1.0, 17.0)
    fs = Nn.new("ShaderNodeVectorMath"); fs.operation = "SCALE"; Lk(cs_m.outputs[0], fs.inputs[0]); Lk(fade, fs.inputs["Scale"])
    Lk(fs.outputs[0], ip.inputs["Scale"])
    m = bpy.data.materials.get("M_FXA_HookSleet")
    if m is None:
        m, nt, b = C.new_mat("M_FXA_HookSleet"); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.66, 0.74, 0.82, 1); em.inputs["Strength"].default_value = 0.75
        tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.6
        g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2]); nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
        try: m.surface_render_method = "BLENDED"
        except (AttributeError, TypeError): pass
    sm_ = Nn.new("GeometryNodeSetMaterial"); sm_.inputs["Material"].default_value = m
    Lk(ip.outputs[0], sm_.inputs[0]); Lk(sm_.outputs[0], go.inputs[0])
    me = bpy.data.meshes.new("FXA_HookStorm"); o = bpy.data.objects.new("FXA_HookStorm", me); C.coll(FXC).objects.link(o)
    md = o.modifiers.new("storm", "NODES"); md.node_group = ng; o.visible_shadow = False
    return o, ds.identifier
storm, sid = hook_storm()
for f, v in ((1, 1.0), (62, 1.0), (96, 0.0), (1925, 0.0), (1980, 1.0), (N, 1.0)):
    K(storm, f'modifiers["storm"].properties.inputs.{sid}.value', f, v)
vis(storm, [(1, 100), (1922, N)])
# swirling cold mist sheets drifting across the mouth (loop-continuous: f1999 == f1 placement)
mist_m = bpy.data.materials.get("M_FXA_HookMist")
if mist_m is None:
    mist_m, nt, b = C.new_mat("M_FXA_HookMist"); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    uv = g.n("ShaderNodeUVMap"); sp = g.n("ShaderNodeSeparateXYZ"); g.l(uv.outputs[0], sp.inputs[0])
    eu = g.math("SINE", g.math("MULTIPLY", sp.outputs[0], math.pi)); ev = g.math("SINE", g.math("MULTIPLY", sp.outputs[1], math.pi))
    nz = g.n("ShaderNodeTexNoise", noise_dimensions="4D", Scale=1.6); nz.name = "MIST_NOISE"; nz.inputs["Detail"].default_value = 5
    tc = g.n("ShaderNodeTexCoord"); g.l(tc.outputs["Object"], nz.inputs["Vector"])
    at = g.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="fade")
    a = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", eu, ev), g.maprange(nz.outputs[0], 0.38, 0.72, 0.0, 1.0)), at.outputs["Fac"])
    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.70, 0.76, 0.82, 1); em.inputs["Strength"].default_value = 0.85
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader")
    g.l(g.math("MULTIPLY", a, 0.26), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])
    nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: mist_m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
MN = mist_m.node_tree; WR = 0.018                              # noise W per frame
for f, w_ in ((1, 0.0), (100, 99 * WR), (1900, -99 * WR), (N, 0.0)):
    K(MN, 'nodes["MIST_NOISE"].inputs["W"].default_value', f, w_, interp="LINEAR")
vel = Vector((0.028, 0.010, 0.002))                            # m per frame, across the mouth on the wind
for k, (p0, sz_, rz) in enumerate((((-5.6, -0.4, 0.9), (3.2, 1.5), 0.55), ((-6.4, 0.9, 1.6), (3.6, 1.7), 0.75),
                                    ((-4.9, 1.6, 0.5), (2.8, 1.2), 0.95), ((-7.2, -1.2, 2.2), (4.0, 1.8), 0.40))):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap"); w2, h2 = sz_[0] / 2, sz_[1] / 2
    vs = [bm.verts.new(v) for v in ((-w2, 0, -h2), (w2, 0, -h2), (w2, 0, h2), (-w2, 0, h2))]
    fc_ = bm.faces.new(vs)
    for lp, uv in zip(fc_.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = uv
    ms = mesh_obj(f"FXA_HookMist_{k}", bm, mist_m); ms.visible_shadow = False; ms.rotation_euler = (0, 0, rz); ms["fade"] = 0.0
    p0 = Vector(p0)
    for f, p_, fa in ((1, p0, 1.0), (60, p0 + vel * 59, 1.0), (98, p0 + vel * 97, 0.0)):
        Kvec(ms, "location", f, p_, interp="LINEAR"); K(ms, '["fade"]', f, fa)
    for f, p_, fa in ((1902, p0 - vel * 97, 0.0), (1945, p0 - vel * 54, 1.0), (N, p0, 1.0)):
        Kvec(ms, "location", f, p_, interp="LINEAR"); K(ms, '["fade"]', f, fa)
    vis(ms, [(1, 98), (1902, N)])
# subtle real wind sway on the exterior pine treetops (loop-periodic: identical phase at f1 and f1999)
for o in bpy.data.objects:
    if not o.name.startswith("PINE_"): continue
    rp = random.Random(sum(ord(c_) for c_ in o.name))
    Kvec(o, "rotation_euler", 1, tuple(o.rotation_euler), interp="LINEAR")
    for fc in fcurves(o):
        if fc.data_path != "rotation_euler" or fc.array_index > 1: continue
        for kk, amp in ((37, 0.9), (83, 0.35)):
            for (fa, fb, bi, bo) in ((1, 210, 0, 30), (1690, N, 40, 0)):
                m_ = fc.modifiers.new("FNGENERATOR"); m_.function_type = "SIN"; m_.use_additive = True
                m_.amplitude = math.radians(amp) * rp.uniform(0.8, 1.2) * (1.0 if fc.array_index == 0 else 0.6)
                m_.phase_multiplier = 2 * math.pi * kk / (N - 1); m_.phase_offset = rp.uniform(0, 6.28) - m_.phase_multiplier
                m_.use_restricted_range = True; m_.frame_start = fa; m_.frame_end = fb; m_.blend_in = bi; m_.blend_out = bo
log("hook storm + mist + pine sway")


# =================================================================== 9. lights: beats, flicker, then auto-hide zero-energy spans
def L(n): return O(n).data
def Kl(n, f, e, interp=None): K(L(n), "energy", f, e, interp=interp)
import cv_light as LT_
if O("SUN_Fill_West") is None:
    LT_.light("SUN_Fill_West", "SUN", (-14, 4, 10), 1.5, 6800, size=6.0, direction=(0.80, -0.15, -0.58))
fw_ = O("SUN_Fill_West").data
if hasattr(fw_, "shadow_maximum_resolution"): fw_.shadow_maximum_resolution = 0.08    # soft west fill: coarse shadow map (~-1 s/frame)
for f, e in ((1, 1.5), (1700, 1.5), (1760, 1.2)): Kl("SUN_Fill_West", f, e)
WN = sc.world.node_tree
for f, v in ((1, 0.0), (1700, 0.0), (1760, 1.0)): K(WN, 'nodes["NIGHT_FAC"].outputs[0].default_value', f, v)
for f, v in ((1, 0.32), (1700, 0.32), (1760, 0.26)): K(WN, 'nodes["ENV_LIGHT"].inputs[1].default_value', f, v)
for f, e in ((1, 3.8), (1700, 3.8), (1760, 2.6)): Kl("SUN_Key", f, e)
for f, e in ((1, 1.1), (1700, 1.1), (1760, 0.9)): Kl("SUN_Rim_Cool", f, e)
for f, e in ((1, 55.0), (790, 55.0), (813, 0.0)): Kl("AREA_Mouth_Cool", f, e)
for f, e in ((1, 0.0), (810, 0.0), (816, 10.0)): Kl("AREA_Window", f, e)
for f, e in ((1, 85.0), (886, 85.0), (900, 6.0)): Kl("AREA_Interior_Cool", f, e)
for n, e in (("POINT_Fire_A", 130.0), ("POINT_Fire_B", 110.0), ("POINT_Fire_Spill", 70.0)):
    for f, v in ((1, 0.0), (887, 0.0), (893, e), (1628, e), (1646, e * 1.6)): Kl(n, f, v)
for f, e in ((1, 0.0), (1614, 0.0), (1640, 70.0)): Kl("AREA_Plaster_Bounce", f, e)
for f, e in ((1, 0.0), (1136, 0.0), (1150, 110.0)): Kl("SPOT_Flue_Warm", f, e)
for f, e in ((1, 0.0), (1150, 0.0), (1160, 8.0)): Kl("POINT_Flue_Glow", f, e)
for f, e in ((1, 0.0), (1176, 0.0), (1186, 220.0)): Kl("SPOT_Flue_Rim", f, e)
for k in range(1, 4):
    for f, e in ((1, 0.0), (1703, 0.0), (1712, 35.0)): Kl(f"POINT_Candle_{k}", f, e)
def flicker(n, f0, strength, scale=2.5, phase=0.0):
    for fc in fcurves(L(n)):
        if fc.data_path == "energy":
            m = fc.modifiers.new("NOISE"); m.strength = strength; m.scale = scale; m.phase = phase
            m.use_restricted_range = True; m.frame_start = f0; m.frame_end = N; m.blend_in = 4
for n, s_, ph in (("POINT_Fire_A", 38, 0), ("POINT_Fire_B", 30, 3), ("POINT_Fire_Spill", 16, 7)): flicker(n, 893, s_, 2.2, ph)
for k in range(1, 4): flicker(f"POINT_Candle_{k}", 1712, 7, 1.6, 10 + k)
for o in bpy.data.objects:                                   # zero-energy lights leave the render (Gate-6 budget)
    if o.type != "LIGHT": continue
    fcs = [fc for fc in fcurves(o.data) if fc.data_path == "energy"]
    if not fcs: continue
    fc = fcs[0]; spans = []; on = None
    for f in range(1, N + 1):
        e = fc.evaluate(f)
        if e > 0.01 and on is None: on = f
        if e <= 0.01 and on is not None: spans.append((on, f - 1)); on = None
    if on is not None: spans.append((on, N))
    vis(o, spans)


# =================================================================== 10. S01-S12 continuous camera (one rig, zero cuts, loop-locked)
P = dict(CP.P); CAMKEYS = list(CP.CAMKEYS)
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cam_overrides.json")):
    ov = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cam_overrides.json")))
    for k_, v_ in ov.items():
        if k_ in CP.MANUAL: continue                       # hand-directed keys are never overridden by an old fit
        P[k_] = (tuple(v_[0]), v_[1], v_[2], v_[3], v_[4])
prev = None; DRIFT = {}
for f, pn in CAMKEYS:
    t, yaw, pitch, dist, lens = P[pn]
    if prev is not None and not (1090 <= f <= 1101):
        pt, py_, pp, pd, pl = prev
        if (Vector(t) - Vector(pt)).length < 0.03 and abs(yaw - py_) < 0.8 and abs(dist - pd) < 0.08:
            DRIFT[f] = (t, yaw + 2.0, pitch, dist * 0.965, lens)              # silky push-in drift instead of a hold
    prev = DRIFT.get(f, (t, yaw, pitch, dist, lens))
rig, cam = CM.rig()
for f, pn in CAMKEYS:
    t, yaw, pitch, dist, lens = DRIFT.get(f, P[pn])
    Kvec(rig, "location", f, t); Kvec(rig, "rotation_euler", f, (math.radians(-pitch), 0.0, math.radians(-yaw)))
    Kvec(cam, "location", f, (0.0, -dist, 0.0)); K(cam.data, "lens", f, lens)
for fc in fcurves(rig) + fcurves(cam) + fcurves(cam.data):
    for kp in fc.keyframe_points:
        kp.interpolation = "BEZIER"; kp.handle_left_type = "AUTO_CLAMPED"; kp.handle_right_type = "AUTO_CLAMPED"   # never overshoots
    fc.update()
# storm-buffet on the hook swoop and the S12 return (sin envelope: exactly zero at f1 / fN -> loop-safe)
rb_ = random.Random(5)
for (fa, fb) in ((2, 76), (1942, N - 1)):
    for f in range(fa, fb + 1):
        env = math.sin(math.pi * (f - fa + 1) / (fb - fa + 2)) ** 2
        a_, b_ = SHAKE.get(f, (0.0, 0.0))
        SHAKE[f] = (a_ + 0.16 * env * (math.sin(f * 0.71) + 0.5 * math.sin(f * 1.93 + 1.1)), b_ + 0.12 * env * math.sin(f * 0.57 + 2.0))
# impact / wind / latch shake on the child camera only (rig stays loop-locked), zero at f1 and fN
base = Vector((math.radians(90), 0.0, 0.0))
Kvec(cam, "rotation_euler", 1, base, interp="LINEAR"); Kvec(cam, "rotation_euler", N, base, interp="LINEAR")
for f in sorted(SHAKE):
    if 1 < f < N:
        dx, dz = SHAKE[f]
        Kvec(cam, "rotation_euler", f, base + Vector((math.radians(dx), 0.0, math.radians(dz))), interp="LINEAR")
for f in sorted(SHAKE):
    for g_ in (f - 1, f + 1):
        if g_ not in SHAKE and 1 < g_ < N: Kvec(cam, "rotation_euler", g_, base, interp="LINEAR")

# LOCKED camera ranges (f191-495, f855-1725): exact per-frame values from the approved cut (cam_locked.json),
# smoothstep-blended into the new choreography just outside each range, then baked as per-frame Bezier keys.
LK_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cam_lock_all.json")
if os.path.exists(LK_PATH):
    LKD = {int(k): v for k, v in json.load(open(LK_PATH)).items()}
    CH = [(rig, "location", i) for i in range(3)] + [(rig, "rotation_euler", i) for i in range(3)] +          [(cam, "location", i) for i in range(3)] + [(cam, "rotation_euler", i) for i in range(3)] + [(cam.data, "lens", 0)]
    def fc_of(id_, path, idx):
        for fc in fcurves(id_):
            if fc.data_path == path and fc.array_index == idx: return fc
        return None
    LOCKED = [(1, N, 0, 0)]                                      # entire approved camera, frame-exact
    def wlock(f):
        for a_, b_, ra, rb in LOCKED:
            if a_ <= f <= b_: return 1.0
            if a_ - ra <= f < a_: t = (f - (a_ - ra)) / ra; return t * t * (3 - 2 * t)
            if b_ < f <= b_ + rb: t = (b_ + rb - f) / rb; return t * t * (3 - 2 * t)
        return 0.0
    newv = {}
    for ci, (id_, path, idx) in enumerate(CH):
        fc = fc_of(id_, path, idx)
        cur = getattr(id_, path)[idx] if path != "lens" else id_.lens
        newv[ci] = [fc.evaluate(f) if fc else cur for f in range(1, N + 1)]
    for ci, (id_, path, idx) in enumerate(CH):
        vals = [newv[ci][f - 1] * (1 - wlock(f)) + LKD[f][ci] * wlock(f) for f in range(1, N + 1)]
        fc = fc_of(id_, path, idx)
        if fc is None:
            id_.keyframe_insert(path, index=idx if path != "lens" else -1, frame=1); fc = fc_of(id_, path, idx)
        fc.modifiers.clear() if hasattr(fc.modifiers, "clear") else [fc.modifiers.remove(m_) for m_ in list(fc.modifiers)]
        fc.keyframe_points.clear(); fc.keyframe_points.add(N)
        co = []
        for f, v in zip(range(1, N + 1), vals): co += [float(f), float(v)]
        fc.keyframe_points.foreach_set("co", co)
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"; kp.handle_left_type = "AUTO_CLAMPED"; kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()
    dmax = max(abs(newv[ci][f - 1] - LKD[f][ci]) for ci in range(len(CH)) for f in range(1, N + 1) if wlock(f) >= 1.0)
    log(f"camera locked ranges re-imposed from {os.path.basename(LK_PATH)} ({len(CH)} channels baked per frame; max new-vs-locked delta inside locks {dmax:.3f})")

# loop-lock verification
def cam_state(f):
    sc.frame_set(f); return (tuple(round(v, 6) for v in rig.location), tuple(round(v, 6) for v in rig.rotation_euler),
                            round(cam.data.lens, 6), tuple(round(v, 6) for v in cam.location), tuple(round(v, 6) for v in cam.rotation_euler))
s1, sN, sN1 = cam_state(1), cam_state(N), cam_state(N - 1)
log("LOOP_LOCK f1 == fN:", s1 == sN, "| moving into fN (fN-1 != fN):", sN1 != sN)
sc.frame_set(1)
sc.eevee.light_threshold = 0.05                       # Gate-4 budget (same as cv_light.render_settings)
sc["anim_log"] = json.dumps(LOG[-40:])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(C.CAVE, "cave.blend"), compress=True)
r = sc.render
log(f"saved | {r.resolution_x}x{r.resolution_y}@{r.resolution_percentage}% taa {sc.eevee.taa_render_samples} vol {sc.eevee.volumetric_samples} "
    f"tile {sc.eevee.volumetric_tile_size} rt {sc.eevee.ray_tracing_options.resolution_scale} mb {r.use_motion_blur} {r.motion_blur_shutter} "
    f"persist {r.use_persistent_data} overwrite {r.use_overwrite} placeholder {r.use_placeholder} out {r.filepath} "
    f"{sc.view_settings.view_transform}/{sc.view_settings.look} frames {sc.frame_start}-{sc.frame_end}")
