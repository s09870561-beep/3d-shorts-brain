# Cactus: snapshot / restore of the runtime animation state, so a fresh background Blender can render
# exactly what the GUI namespace renders.
#   GUI : exec into any dict, then dump_state(ns)            -> STATE (pickle)
#   bg  : bg_init.py execs the scripts (defs only where needed), then load_state(ns) overlays values
import bpy, pickle, hashlib, types
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree

STATE = "D:/3d shorts/cactus/render_full/ns_state.pkl"
ID_COLL = {"OBJECT": "objects", "MESH": "meshes", "MATERIAL": "materials", "IMAGE": "images", "COLLECTION": "collections",
           "SCENE": "scenes", "WORLD": "worlds", "CAMERA": "cameras", "LIGHT": "lights", "NODETREE": "node_groups",
           "CURVE": "curves", "ARMATURE": "armatures", "ACTION": "actions", "TEXTURE": "textures", "FONT": "fonts"}

def _enc(v, path, bvh_paths, depth=0):
    if depth > 14: raise TypeError("deep")
    if isinstance(v, (bool, int, float, str, bytes, type(None))): return v
    if isinstance(v, (np.ndarray, np.generic)): return v
    if isinstance(v, Vector): return ("__V__", tuple(v))
    if isinstance(v, Quaternion): return ("__Q__", tuple(v))
    if isinstance(v, Euler): return ("__E__", tuple(v), v.order)
    if isinstance(v, Matrix): return ("__M__", [tuple(r) for r in v])
    if isinstance(v, BVHTree): bvh_paths.append(path); return ("__BVH__",)
    if isinstance(v, bpy.types.ID): return ("__ID__", v.id_type, v.name)
    if isinstance(v, tuple): return ("__T__", [_enc(x, path + (i,), bvh_paths, depth + 1) for i, x in enumerate(v)])
    if isinstance(v, list): return ("__L__", [_enc(x, path + (i,), bvh_paths, depth + 1) for i, x in enumerate(v)])
    if isinstance(v, dict):
        return ("__D__", [(_enc(k, path, bvh_paths, depth + 1), _enc(x, path + (k,), bvh_paths, depth + 1)) for k, x in v.items()])
    raise TypeError(type(v).__name__)

def _dec(v):
    if isinstance(v, tuple) and v and isinstance(v[0], str) and v[0].startswith("__"):
        t = v[0]
        if t == "__V__": return Vector(v[1])
        if t == "__Q__": return Quaternion(v[1])
        if t == "__E__": return Euler(v[1], v[2])
        if t == "__M__": return Matrix(v[1])
        if t == "__BVH__": return None
        if t == "__ID__":
            return getattr(bpy.data, ID_COLL.get(v[1], "objects")).get(v[2])
        if t == "__T__": return tuple(_dec(x) for x in v[1])
        if t == "__L__": return [_dec(x) for x in v[1]]
        if t == "__D__": return {_dec(k): _dec(x) for k, x in v[1]}
    return v

def code_hash(c):
    h = hashlib.md5(c.co_code)
    h.update(repr(c.co_names).encode()); h.update(repr(c.co_varnames).encode())
    for k in c.co_consts:
        if isinstance(k, types.CodeType): h.update(code_hash(k).encode())
        else: h.update(repr(k).encode())
    return h.hexdigest()

def fn_hashes(ns):
    return {k: code_hash(v.__code__) for k, v in ns.items() if isinstance(v, types.FunctionType)}

def dump_state(ns, path=STATE):
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    vals, skipped, bvh = {}, [], []
    for k, v in ns.items():
        if k.startswith("__") or isinstance(v, (types.ModuleType, types.FunctionType, type, types.BuiltinFunctionType)): continue
        if v is ns: continue
        try: vals[k] = _enc(v, ("ns", k), bvh)
        except TypeError as e: skipped.append((k, str(e)))
    dn = {}
    for k in bpy.app.driver_namespace.keys():
        if k.startswith("cactus") and k not in ("cactus_ns", "cactus_apply"):
            try: dn[k] = _enc(bpy.app.driver_namespace[k], ("dn", k), bvh)
            except TypeError as e: skipped.append(("dn:" + k, str(e)))
    pickle.dump({"ns": vals, "dn": dn, "fn": fn_hashes(ns), "bvh": bvh}, open(path, "wb"), protocol=4)
    return skipped, bvh

def load_state(ns, path=STATE, overlay_ns=True):
    S = pickle.load(open(path, "rb"))
    if overlay_ns:
        for k, v in S["ns"].items(): ns[k] = _dec(v)
    for k, v in S["dn"].items(): bpy.app.driver_namespace[k] = _dec(v)
    return S
