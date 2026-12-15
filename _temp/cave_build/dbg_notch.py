import bpy, sys
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_states as ST
ST.apply("thermal_10ft")
o = bpy.data.objects["Earth_Cutaway_Block"]
def cnt():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return len(o.evaluated_get(dg).data.polygons)
print("mods", [(m.name, m.show_render, m.solver) for m in o.modifiers if m.show_render])
full = cnt()
m = o.modifiers["LIVE_CUT_FlueNotch"]; m.show_viewport = False; no = cnt(); m.show_viewport = True
f = o.modifiers["LIVE_CUT_Flue"]; f.show_viewport = False; nof = cnt(); f.show_viewport = True
print("polys all", full, "| without notch", no, "| without flue", nof)
c = bpy.data.objects["CUT_FlueNotch"]; import bmesh; bm = bmesh.new(); bm.from_mesh(c.data)
print("notch nonmanifold", sum(1 for e in bm.edges if not e.is_manifold), "bbox", [tuple(round(v,2) for v in c.matrix_world @ __import__("mathutils").Vector(b)) for b in (c.bound_box[0], c.bound_box[6])])
