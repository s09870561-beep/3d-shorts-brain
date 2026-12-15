import bpy
sc = bpy.context.scene; rig = bpy.data.objects["CAM_RIG_MASTER"]; tgt = bpy.data.objects["CAM_TARGET"]; cam = bpy.data.objects["Camera_Main"]
prev = None; rows = []
for f in range(2140, 2201):
    sc.frame_set(f); p = cam.matrix_world.translation.copy(); t = tgt.matrix_world.translation.copy(); L = cam.data.lens
    if prev: rows.append((f, (p - prev[0]).length * 1000, (t - prev[1]).length * 1000, L - prev[2]))
    prev = (p, t, L)
for f, dp, dt, dl in rows:
    if f % 4 == 0 or f > 2190 or 2153 <= f <= 2170: print("CM| f%d cam move %.2f mm/frame  target move %.2f mm/frame  lens %+.4f" % (f, dp, dt, dl))
