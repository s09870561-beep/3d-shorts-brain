import bpy, sys, os, bmesh
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_states as ST
ST.apply("arch_drain")
dg = bpy.context.evaluated_depsgraph_get(); ev = bpy.data.objects["Earth_Cutaway_Block"].evaluated_get(dg)
bm = bmesh.new(); bm.from_mesh(ev.data); bm.edges.ensure_lookup_table()
fl = lambda e: all(abs(v.co.z) < 0.02 for v in e.verts) and all(v.co.y > 0.02 for v in e.verts)
bad = [e for e in bm.edges if fl(e) and len(e.link_faces) != 2]
print("floor non-manifold edges", len(bad))
for e in bad[:20]: print("  ", [tuple(round(c, 3) for c in v.co) for v in e.verts], len(e.link_faces))
sharp = [e for e in bm.edges if fl(e) and len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.02]
print("floor creased edges", len(sharp)); 
for e in sharp[:15]: print("  ", [tuple(round(c, 3) for c in v.co) for v in e.verts], round(e.calc_face_angle(0), 3), [round(f.normal.z, 3) for f in e.link_faces])
