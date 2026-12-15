import bpy, math
from mathutils import Vector
from collections import Counter
sc = bpy.context.scene; rig = bpy.data.objects["CAM_RIG_MASTER"]; cam = bpy.data.objects["CAM_Main"]
for o in (rig, cam, cam.data):
    if o.animation_data: o.animation_data_clear()
sc.frame_set(560)
t, yaw, pitch, dist, lens = (-1.95, 2.1, -0.1), -60, 62, 2.2, 30
rig.location = t; rig.rotation_euler = (math.radians(-pitch), 0, math.radians(-yaw)); cam.location = (0, -dist, 0); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.lens = lens
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
fr = [cam.matrix_world @ v for v in cam.data.view_frame(scene=sc)]; o = cam.matrix_world.translation
c = Counter()
for i in range(14):
    for j in range(10):
        u = 0.22 + 0.24 * i / 13; v = 0.47 + 0.12 * j / 9
        p = fr[2] + (fr[1] - fr[2]) * u + (fr[3] - fr[2]) * v
        hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, o, (p - o).normalized())
        if hit: c[(ob.name, tuple(round(x, 1) for x in nrm))] += 1
for k, n in c.most_common(14): print("HIT", n, k)
