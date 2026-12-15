import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera
pts = {"x-4.5": (-4.5, 3.5, 0.4), "x-6.5": (-6.5, 3.5, 0.4), "x-8": (-8, 3.5, 0.4), "x-9.5": (-9.5, 3.5, 0.4), "x-6.5y1.5": (-6.5, 1.5, 0.4), "x-6.5y5.5": (-6.5, 5.5, 0.4), "tornado": (-22, 130, 15)}
for f in (1, 12, 18, 24, 30, 36, 45, 60, 83, 108, 161, 206, 270, 1150):
    sc.frame_set(f); row = []
    for n, p in pts.items():
        v = w2c(sc, cam, Vector(p)); row.append(f"{n}:({v.x:.2f},{1-v.y:.2f})")
    print("DP|", f, " ".join(row))
c = bpy.data.objects["Cutter_Pit"]; ad = c.animation_data
from bpy_extras.anim_utils import action_get_channelbag_for_slot as cb
for fc in cb(ad.action, ad.action_slot).fcurves: print("DP| cutter", fc.data_path, fc.array_index, [(int(k.co[0]), round(k.co[1],3), k.interpolation, k.easing) for k in fc.keyframe_points])
print("DP| cutter dims local z", [round(v,2) for v in (min(v.co.z for v in c.data.vertices), max(v.co.z for v in c.data.vertices))], c.location[:])
