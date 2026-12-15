"""Build D:/3d shorts/assets/polyhaven/dam/dam_assets.blend: one collection AST_<model>__<variant> per object,
cleaned (metric, transforms applied, roughness re-mapped 0.55-0.92 on rocks/bark, no emission, smooth, centred XY,
base at z=0). Leaf/needle cards keep alpha + transparent shadows. Prints faces per variant for the VRAM budget.
blender -b --factory-startup --python dm_assets.py"""
import bpy, os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dm_common import PH, NB
from mathutils import Vector, Matrix

OUT = os.path.join(PH, "dam_assets.blend")
FOLIAGE_KEYS = ("leaf", "leaves", "needle", "branches", "twig", "grass", "fern", "moss", "shrub", "nettle", "celandine",
                "dandelion", "weed", "alpha")


def clean_material(mat):
    nt = mat.node_tree
    if nt is None: return
    for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        b.inputs["Emission Strength"].default_value = 0.0
        r = b.inputs["Roughness"]
        if not b.get("remapped"):
            g = NB(nt); g.x = -300
            if r.is_linked:
                src = r.links[0].from_socket; g.l(g.maprange(src, 0, 1, 0.55, 0.92), r)
            else:
                r.default_value = min(0.92, max(0.55, r.default_value))
            b["remapped"] = 1
        bc = b.inputs["Base Color"]
        if not bc.is_linked:
            bc.default_value = tuple(min(0.8, max(0.03, c)) for c in bc.default_value[:3]) + (1,)
        alpha_linked = b.inputs["Alpha"].is_linked
        if alpha_linked or any(k in mat.name.lower() for k in FOLIAGE_KEYS):
            for k, v in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True), ("blend_method", "HASHED")):
                try: setattr(mat, k, v)
                except (AttributeError, TypeError): pass
            mat.use_backface_culling = False


def import_model(mid):
    d = os.path.join(PH, "models", mid)
    gl = next(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".gltf"))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=gl)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == "MESH":
            mw = o.matrix_world.copy(); o.parent = None
            if o.data.users > 1: o.data = o.data.copy()
            o.data.transform(mw); o.matrix_world = Matrix.Identity(4)
            o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), dtype=bool))
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in new if o.name in bpy.data.objects and bpy.data.objects[o.name] == o and o.type == "MESH"]
    for o in meshes:
        for m in o.data.materials:
            if m: clean_material(m)
    rep = []
    # group objects into variants: PH names variants '<mid>_<a|b|...>' or '<mid>_<n>'; parts share a suffix
    groups = {}
    for o in meshes:
        groups.setdefault(o.name, []).append(o)
    for key, objs in groups.items():
        co = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in objs])
        lo, hi = co.min(0), co.max(0)
        T = Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
        cname = "AST_" + mid + "__" + key.replace(mid, "").strip("_.") if key != mid else "AST_" + mid + "__main"
        c = bpy.data.collections.new(cname)
        for o in objs:
            o.data.transform(T)
            for uc in list(o.users_collection): uc.objects.unlink(o)
            c.objects.link(o)
        c.use_fake_user = True
        nf = sum(len(o.data.polygons) for o in objs)
        c["size"] = list(map(float, hi - lo)); c["faces"] = nf
        rep.append((cname, nf, tuple(round(float(v), 2) for v in hi - lo)))
    return rep


for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
report = {}
for mid in sorted(os.listdir(os.path.join(PH, "models"))):
    try:
        r = import_model(mid)
    except StopIteration:
        print("missing gltf", mid); continue
    except Exception as e:
        print("FAILED", mid, e); continue
    for cname, nf, size in r:
        print(f"AST {cname:46s} faces {nf:9d} size {size}")
        report[cname] = {"faces": nf, "size": size}
json.dump(report, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "asset_report.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT)
