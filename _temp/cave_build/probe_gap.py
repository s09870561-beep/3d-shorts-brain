import bpy, sys
sys.path.insert(0, "D:/3d shorts/_temp/cave_build")
import cv_set as S
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ob = bpy.data.objects["BAKE_Rock_N_cozy"]; mw = ob.matrix_world
T = BVHTree.FromPolygons([mw @ v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])
def inside(p):
    n = 0
    for d in (Vector((0, 0, 1)), Vector((0.577, 0.577, 0.577)), Vector((-0.6, 0.0, 0.8))):
        c, o = 0, p.copy()
        for _ in range(40):
            loc, nr, i, dd = T.ray_cast(o, d)
            if loc is None: break
            c += 1; o = loc + d * 1e-4
        n += c % 2
    return n >= 2
M, L = S.wall_matrix()
arch = []
for o in bpy.data.objects:
    if o.name.startswith(("ARCH_2_PL", "ARCH_2_V0", "ARCH_1_PL")) and o.type == "MESH": arch.append(o)
Mi = M.inverted()
for z in (2.6, 2.9, 3.2, 3.5):
    print(f"Z {z}  rows t (+0.3 inner .. -2.0 outer), cols s 2.4..4.4  #=rock .=void")
    for t in [0.3 - 0.15 * i for i in range(16)]:
        row = "".join("#" if inside(M @ Vector((t, s, z))) else "." for s in [2.4 + 0.1 * j for j in range(21)])
        print(f"  t={t:+.2f} {row}")
