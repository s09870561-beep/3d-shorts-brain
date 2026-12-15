import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dm_layout as L, numpy as np
for k in range(6):
    o = bpy.data.objects[f"HERO_ClayFill_{k}"]; zs = [v.co.z for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
    print("CLAY", k, round(min(ys), 2), round(max(ys), 2), "top", round(max(zs), 3))
for k in range(8):
    e = bpy.data.objects[f"HERO_Boulder_{k}"]; print("BOULD", k, tuple(round(v, 2) for v in e.location), round(e["r"], 2))
print("RIVER", round(float(L.river_level(np.array(0.25))), 3), "bed", round(float(L.zbed(np.array(0.25))), 3), "yc", round(float(L.yc(np.array(0.25))), 2), "hw", round(float(L.half_w(np.array(0.25))), 2))
print("HY", [round(float(L.h_at(0.25, y)), 2) for y in (-0.9, -0.4, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 2.9)])
