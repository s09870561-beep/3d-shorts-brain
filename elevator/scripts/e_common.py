"""Shared helpers for Elevator reel scene scripts (exec'd inside Blender)."""
import bpy, bmesh, json, math
from mathutils import Vector

FPS = 30
CUE = json.load(open(r"D:\3d shorts\elevator\vo\cue_times_v2.json"))
WORDS = json.load(open(r"D:\3d shorts\elevator\vo\vo_words_v2.json", encoding="utf-8"))


def F(sec):
    """seconds (VO timeline) -> frame"""
    return 1 + round(sec * FPS)


def C(name, off=0.0):
    return F(CUE[name] + off)


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def clear_coll(name):
    c = bpy.data.collections.get(name)
    if c:
        for o in list(c.all_objects):
            bpy.data.objects.remove(o, do_unlink=True)
    return coll(name)


def box(name, x0, x1, y0, y1, z0, z1, mat=None, c=None, bevel=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1
        v.co.y = y0 if v.co.y < 0 else y1
        v.co.z = z0 if v.co.z < 0 else z1
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    (c or bpy.context.scene.collection).objects.link(o)
    if mat:
        me.materials.append(mat if not isinstance(mat, str) else bpy.data.materials[mat])
    if bevel:
        b = o.modifiers.new("bv", 'BEVEL')
        b.width = bevel
        b.segments = 2
    return o


def mat(name, col, rough=0.6, metal=0.0, emit=None, estr=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col[:3], 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit[:3], 1)
        b.inputs['Emission Strength'].default_value = estr
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    return m


def key(obj, path, frame, value, index=-1, interp=None):
    if index >= 0:
        getattr(obj, path)[index] = value
        obj.keyframe_insert(path, index=index, frame=frame)
    else:
        setattr(obj, path, value)
        obj.keyframe_insert(path, frame=frame)
    if interp:
        set_interp(obj, interp)


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        out = []
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
        return out


def set_interp(idb, interp='BEZIER', easing=None, path=None):
    for fc in fcurves(idb):
        if path and fc.data_path != path:
            continue
        for k in fc.keyframe_points:
            k.interpolation = interp
            if easing:
                k.easing = easing


def show_between(obj, f0, f1=None):
    """visible (viewport+render) only from f0 to f1"""
    for p in ("hide_render", "hide_viewport"):
        setattr(obj, p, True); obj.keyframe_insert(p, frame=max(0, f0 - 1))
        setattr(obj, p, False); obj.keyframe_insert(p, frame=f0)
        if f1:
            setattr(obj, p, True); obj.keyframe_insert(p, frame=f1)
    set_interp(obj, 'CONSTANT', path="hide_render")
    set_interp(obj, 'CONSTANT', path="hide_viewport")


def pop_in(obj, f, dur=8, overshoot=1.12):
    s = obj.scale.copy()
    key(obj, "scale", f - 1, Vector((0.001, 0.001, 0.001)))
    key(obj, "scale", f + int(dur * 0.65), s * overshoot)
    key(obj, "scale", f + dur, s)


def hexcol(h):
    """sRGB hex -> linear RGB tuple"""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


PAL = {k: hexcol(v) for k, v in dict(
    bone="#E8E2D6", gunmetal="#3B4048", shaft="#5C6B7A", navy="#141B26", silver="#C9CDD2", walnut="#6B4226",
    orange="#FF6A13", denim="#2F4A6D", alarm="#FF2A2A", amber="#FFB020", hotred="#FF3B30", eblue="#2EA8FF",
    lime="#7CFF4F", cyan="#00E5FF", sepia="#B08D57", white="#FFFFFF").items()}

FLOOR_H = 3.0          # floor-to-floor (10 floors = 30 m fall)
N_FLOORS = 12
CAR_START_FLOOR = 10
SHAFT_X = 1.35         # shaft half-width (x)
SHAFT_Y = 1.25         # shaft half-depth (y); camera looks from -y
PIT_Z = -1.6
CAR_X, CAR_Y = -0.35, 0.08
CW_X = 1.28
