import bpy, sys
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_set as S
cx, cy, r = S.HX, S.FLUE_XY.y, S.FLUE_R
for n in ("BAKE_SNOW_Plateau_flue", "BAKE_SOIL_Plateau_flue", "CHIMNEY_Cap", "BAKE_Rock_M_flue"):
    o = bpy.data.objects[n]; me = o.data; mw = o.matrix_world; hits = []
    for p in me.polygons:
        c = mw @ p.center
        if abs(c.x - cx) < r - 0.02 and c.y < cy + r and c.z > 5.2:
            hits.append((round(c.x, 2), round(c.y, 2), round(c.z, 2), round(p.normal.x, 2), round(p.normal.y, 2), round(p.normal.z, 2), round(p.area, 4)))
    print("WEDGE", n, len(hits), sorted(hits, key=lambda h: -h[6])[:8])
