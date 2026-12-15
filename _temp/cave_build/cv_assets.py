"""Build D:\\3d shorts\\assets\\polyhaven\\cave\\cave_assets.blend: one collection AST_<id> per Poly Haven model,
cleaned (metric, transforms applied, roughness re-mapped, no emission, smooth). Run headless:
blender -b --factory-startup --python cv_assets.py"""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cv_common import PH, NB
from mathutils import Vector

OUT = os.path.join(PH, "cave_assets.blend")
MODELS = {  # id: (snow dust?, roughness remap?)
    "fir_sapling_medium": (True, True),
    "boulder_01": (False, True), "rock_moss_set_02": (False, True), "namaqualand_rocks_01": (False, True),
    "dead_tree_trunk": (False, True), "pot_enamel_01": (False, False), "wooden_bowl_01": (False, True),
    "ceramic_pot": (False, True), "wooden_candlestick": (False, True), "brass_candleholders": (False, False),
    "wicker_basket_01": (False, True), "wooden_lantern_01": (False, True), "dry_branches_medium_01": (True, True),
    "pine_roots": (False, True), "wooden_axe": (False, True), "stone_01": (False, True),
    "book_encyclopedia_set_01": (False, True), "tea_set_01": (False, False), "brass_diya_lantern": (False, False),
}


SPLIT = {"fir_sapling_medium", "book_encyclopedia_set_01"}
LOD_RATIO = 0.30


def snow_dust(mat):
    """Mix a snow layer onto up-facing normals (outdoor assets)."""
    nt = mat.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or b.get("snowed"): return
    g = NB(nt); g.x = -600
    geo = g.n("ShaderNodeNewGeometry"); sep = g.n("ShaderNodeSeparateXYZ"); g.l(geo.outputs["Normal"], sep.inputs[0])
    nz = g.n("ShaderNodeTexNoise", **{"Scale": 6.0}); nz.inputs["Detail"].default_value = 3
    up = g.math("ADD", sep.outputs[2], g.math("MULTIPLY", g.math("SUBTRACT", nz.outputs[0], 0.5), 0.5))
    fac = g.maprange(up, 0.35, 0.7, 0.0, 0.9)
    bc = b.inputs["Base Color"]
    src = bc.links[0].from_socket if bc.is_linked else None
    col = g.mix(fac, src if src is not None else tuple(bc.default_value), (0.78, 0.80, 0.84))
    g.l(col, bc)
    r = b.inputs["Roughness"]; rs = r.links[0].from_socket if r.is_linked else None
    g.l(g.mixf(fac, rs if rs is not None else r.default_value, 0.6), r)
    b["snowed"] = 1


def clean_material(mat, remap):
    nt = mat.node_tree
    for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        b.inputs["Emission Strength"].default_value = 0.0
        if remap and not b.get("remapped"):
            r = b.inputs["Roughness"]; g = NB(nt); g.x = -300
            if r.is_linked:
                src = r.links[0].from_socket; g.l(g.maprange(src, 0, 1, 0.55, 0.92), r)
            else:
                r.default_value = min(0.92, max(0.55, r.default_value))
            b["remapped"] = 1
        bc = b.inputs["Base Color"]
        if not bc.is_linked:
            bc.default_value = tuple(min(0.8, max(0.03, c)) for c in bc.default_value[:3]) + (1,)


def import_model(mid):
    d = os.path.join(PH, "models", mid)
    gl = next(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".gltf"))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=gl)
    new = [o for o in bpy.data.objects if o not in before]
    c = bpy.data.collections.new("AST_" + mid); bpy.context.scene.collection.children.link(c)
    for o in new:
        for uc in list(o.users_collection): uc.objects.unlink(o)
        c.objects.link(o)
    # apply transforms (bake world matrix into mesh data, keep hierarchy flat)
    for o in new:
        if o.type == "MESH":
            mw = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy() if o.data.users > 1 else o.data
            o.data.transform(mw); o.matrix_world = mw.Identity(4)
            for p in o.data.polygons: p.use_smooth = True
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in c.objects]
    lo = Vector((min(v[0] for o in meshes for v in o.bound_box), min(v[1] for o in meshes for v in o.bound_box), min(v[2] for o in meshes for v in o.bound_box)))
    hi = Vector((max(v[0] for o in meshes for v in o.bound_box), max(v[1] for o in meshes for v in o.bound_box), max(v[2] for o in meshes for v in o.bound_box)))
    snow, remap = MODELS[mid]
    for o in meshes:
        for m in o.data.materials:
            if m: clean_material(m, remap); snow and snow_dust(m)
    nf = sum(len(o.data.polygons) for o in meshes)
    c["size"] = list(hi - lo); c["min"] = list(lo)
    print(f"AST {mid:24s} objs {len(meshes):3d} faces {nf:8d} size {tuple(round(x, 2) for x in hi - lo)} min {tuple(round(x, 2) for x in lo)} | {[o.name for o in meshes][:6]}")
    if mid in SPLIT:                                   # one collection per variant, centred on XY, base at z=0
        for o in meshes:
            import numpy as np
            co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            lo2, hi2 = Vector(co.min(0)), Vector(co.max(0))
            o.data.transform(__import__("mathutils").Matrix.Translation((-(lo2.x + hi2.x) / 2, -(lo2.y + hi2.y) / 2, -lo2.z)))
            sfx = o.name.split("_")[-2] if mid == "fir_sapling_medium" else o.name[len(mid) + 1:]
            sc = bpy.data.collections.new("AST_" + mid + "_" + sfx); bpy.context.scene.collection.children.link(sc)
            c.objects.unlink(o); sc.objects.link(o); sc["size"] = list(hi2 - lo2); sc["min"] = [0.0, 0.0, 0.0]
            if mid != "fir_sapling_medium": pass
            else:
             dm = o.modifiers.new("lod", "DECIMATE"); dm.ratio = LOD_RATIO; dm.use_collapse_triangulate = True
             dg = bpy.context.evaluated_depsgraph_get(); dg.update()
             me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
             o.modifiers.clear(); old = o.data; o.data = me2
             if old.users == 0: bpy.data.meshes.remove(old)
            print(f"  split {sc.name} faces {len(o.data.polygons)} size {tuple(round(x, 2) for x in hi2 - lo2)}")
        bpy.data.collections.remove(c)


for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for mid in MODELS:
    if os.path.isdir(os.path.join(PH, "models", mid)):
        try: import_model(mid)
        except StopIteration: print("missing gltf", mid)
    else:
        print("not downloaded:", mid)
for c in bpy.data.collections:
    for o in c.objects: o.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("saved", OUT)
