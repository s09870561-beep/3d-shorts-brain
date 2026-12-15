import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Euler, noise
from bpy_extras import anim_utils
sc = bpy.context.scene
OB = bpy.data.objects
ASSET = r"D:\3d shorts\assets\polyhaven\basement_leap"
def log(*a): print("VL|", *a, flush=True)
def principled(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ---------------- keyframe engine (gate5 style: per-key interpolation applied after insertion)
_IP = []
def _set(idb, path, value, idx):
    if "." in path and not path.startswith("["):
        owner_path, attr = path.rsplit(".", 1); owner = idb.path_resolve(owner_path)
    else:
        owner, attr = idb, path
    if idx >= 0: getattr(owner, attr)[idx] = value
    else: setattr(owner, attr, value)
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
    _IP.clear()
def fc_of(idb, path, i):
    return next((f for f in fcurves(idb) if f.data_path == path and f.array_index == i), None)
def drop_fc(idb, path):
    ad = idb.animation_data
    if not ad or not ad.action: return
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for f in [f for f in cb.fcurves if f.data_path == path]: cb.fcurves.remove(f)

# ---------------- scene helpers
def coll(name, parent="03_Props"):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (bpy.data.collections.get(parent) or sc.collection).children.link(c)
    return c
def kill(prefixes):
    n = 0
    for o in [o for o in bpy.data.objects if o.name.startswith(prefixes)]:
        d = o.data; bpy.data.objects.remove(o, do_unlink=True); n += 1
        if d is not None and d.users == 0:
            if isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
            elif isinstance(d, bpy.types.Curve): bpy.data.curves.remove(d)
            elif isinstance(d, bpy.types.Light): bpy.data.lights.remove(d)
    return n
def obj_from_bm(name, bm, c, mats, smooth=False, parent=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); c.objects.link(o)
    if parent: keep_parent(o, parent)
    return o
def keep_parent(o, par):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = par; o.matrix_parent_inverse = par.matrix_world.inverted(); o.matrix_world = mw
def bm_box(bm, x0, x1, y0, y1, z0, z1, mi=0):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = mi
    return r["verts"]
def bm_cyl(bm, center, r1, r2, depth, segs=24, axis="Z", mi=0, cap=True):
    res = bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    rot = {"Z": Matrix.Identity(3), "X": Matrix.Rotation(math.pi / 2, 3, "Y"), "Y": Matrix.Rotation(math.pi / 2, 3, "X")}[axis]
    for v in res["verts"]: v.co = rot @ v.co + Vector(center)
    for f in {f for v in res["verts"] for f in v.link_faces}: f.material_index = mi
    return res["verts"]
def bm_torus(bm, center, R, r, segs=24, rsegs=8, axis="Z", mi=0):
    rot = {"Z": Matrix.Identity(3), "X": Matrix.Rotation(math.pi / 2, 3, "Y"), "Y": Matrix.Rotation(math.pi / 2, 3, "X")}[axis]
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs; ring = []
        for j in range(rsegs):
            b = 2 * math.pi * j / rsegs
            p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            ring.append(bm.verts.new(rot @ p + Vector(center)))
        rings.append(ring)
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for j in range(rsegs):
            f = bm.faces.new((a[j], b[j], b[(j + 1) % rsegs], a[(j + 1) % rsegs])); f.material_index = mi
def mat(name, base, rough=0.5, metal=0.0, emit=None, estr=0.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; p = principled(m)
    p.inputs["Base Color"].default_value = (*base, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal; p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1); p.inputs["Emission Strength"].default_value = estr
    return m
def img(path, colorspace="sRGB"):
    im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = colorspace; return im
def pbr_mat(name, folder, stem, tint=None, rough_range=(0.55, 0.92), scale=1.0, coords="Object", diff_name=None):
    """Box-projected PH texture material (diff/nor/rough)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); p = N.new("ShaderNodeBsdfPrincipled"); L.new(p.outputs[0], out.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs[coords], mp.inputs[0])
    def tex(fn, cs):
        t = N.new("ShaderNodeTexImage"); t.image = img(os.path.join(folder, fn), cs); t.projection = "BOX"; t.projection_blend = 0.25
        L.new(mp.outputs[0], t.inputs[0]); return t
    files = os.listdir(folder)
    dfn = diff_name or next((f for f in files if "_diff_" in f), None)
    if dfn:
        d = tex(dfn, "sRGB")
        if tint:
            mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
            L.new(d.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); L.new(mx.outputs[2], p.inputs["Base Color"])
        else:
            L.new(d.outputs[0], p.inputs["Base Color"])
    nfn = next((f for f in files if "_nor_gl_" in f), None)
    if nfn:
        n = tex(nfn, "Non-Color"); nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.8
        L.new(n.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], p.inputs["Normal"])
    rfn = next((f for f in files if "_rough_" in f), None)
    if rfn:
        r = tex(rfn, "Non-Color"); mr = N.new("ShaderNodeMapRange")
        mr.inputs[3].default_value, mr.inputs[4].default_value = rough_range; L.new(r.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], p.inputs["Roughness"])
    return m
def pop(o, f0, f1, full=None, ip="BACK", ease="EASE_OUT", axis=None):
    full = tuple(full or o.scale)
    zero = tuple((0.0 if (axis is None or a in axis) else full[a]) for a in range(3))
    K(o, "scale", 1, zero, ip="CONSTANT"); K(o, "scale", f0, zero, ip=ip, ease=ease); K(o, "scale", f1, full, ip="CONSTANT")
def import_gltf(path, c):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        for uc in list(o.users_collection): uc.objects.unlink(o)
        c.objects.link(o)
    return new
def fix_roughness(m, lo=0.55, hi=0.92):
    """route PH/gltf roughness through Map Range (CLAUDE.md import cleanup)"""
    p = principled(m)
    if not p: return
    L = m.node_tree.links; N = m.node_tree.nodes
    lk = p.inputs["Roughness"].links
    if lk and lk[0].from_node.type != "MAP_RANGE":
        src = lk[0].from_socket; mr = N.new("ShaderNodeMapRange"); mr.inputs[3].default_value, mr.inputs[4].default_value = lo, hi
        L.new(src, mr.inputs[0]); L.new(mr.outputs[0], p.inputs["Roughness"])
    elif not lk:
        p.inputs["Roughness"].default_value = min(max(p.inputs["Roughness"].default_value, lo), hi)
    p.inputs["Emission Strength"].default_value = 0.0
def set_origin(o, p):
    bpy.context.view_layer.update()
    p = Vector(p); mw = o.matrix_world.copy(); local = mw.inverted() @ p
    o.data.transform(Matrix.Translation(-local)); o.matrix_world = mw @ Matrix.Translation(local)
def origin_base(o):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    set_origin(o, ((min(p.x for p in bb) + max(p.x for p in bb)) / 2, (min(p.y for p in bb) + max(p.y for p in bb)) / 2, min(p.z for p in bb)))
