import bpy, bmesh, math
from mathutils import Vector
cap = bpy.data.objects["CHIMNEY_Cap"]; print("CAP verts", len(cap.data.vertices), "bbox", [tuple(round(c,2) for c in cap.matrix_world @ Vector(b)) for b in (cap.bound_box[0], cap.bound_box[6])], "hide", cap.hide_render)
rock = bpy.data.objects["Earth_Cutaway_Block"]; me = rock.data
fl = [p for p in me.polygons if all(abs(me.vertices[v].co.z) < 0.03 for v in p.vertices) and p.center.y > 0]
bad = [p for p in fl if p.normal.z < 0.999]
print("floor polys", len(fl), "tilted", len(bad), "smooth", sum(p.use_smooth for p in fl))
for p in bad[:12]: print("  ", tuple(round(c, 3) for c in p.center), round(p.normal.z, 4), round(p.area, 5))
near = [v for v in me.vertices if 0.001 < abs(v.co.z) < 0.03 and v.co.y > 0]
print("near-floor off-plane verts", len(near), [tuple(round(c,3) for c in v.co) for v in near[:8]])
