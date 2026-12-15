import bpy, sys, time, bmesh
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_states as ST
rock = bpy.data.objects["Earth_Cutaway_Block"]
bm = bmesh.new(); bm.from_mesh(rock.data); print("BASE verts", len(bm.verts), "non-manifold edges", sum(1 for e in bm.edges if not e.is_manifold))
for m in rock.modifiers:
    if m.type == "BOOLEAN": m.use_self = True
def nv():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return len(rock.evaluated_get(dg).data.vertices)
for s in ST.ORDER:
    ST.apply(s); t = time.time(); print("STATE", s, nv(), f"{time.time()-t:.1f}s")
