import bpy, sys, os
sys.path.insert(0, "D:/3d shorts/_temp/cave_build")
import cv_set as S
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(805)
Mw, L = S.wall_matrix(); Mi = Mw.inverted()
print("WALL L", round(L, 3), "p0", [round(v, 3) for v in Mw.translation], "DOOR_S", S.DOOR_S, "WIN_S", S.WIN_S)
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.name.startswith(("ARCH_1_P", "ARCH_2_P", "DOOR_", "WALL_", "WINDOW_")): continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    loc = [Mi @ v for v in bb]
    lo = [min(v[i] for v in loc) for i in range(3)]; hi = [max(v[i] for v in loc) for i in range(3)]
    print("OBJ", o.name, "wall-local t", round(lo[0], 2), round(hi[0], 2), "s", round(lo[1], 2), round(hi[1], 2), "z", round(lo[2], 2), round(hi[2], 2))
