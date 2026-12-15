"""Render candidate rig poses on a STATIC blend (never saves): -- <outdir> <json poses {name: [t, yaw, pitch, dist, lens, frame]}>"""
import bpy, sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_cam as CM
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; od = a[0]; poses = json.load(open(a[1]))
sc = bpy.context.scene; rig = bpy.data.objects["CAM_RIG_MASTER"]; cam = bpy.data.objects["CAM_Main"]
for o in (rig, cam, cam.data):
    if o.animation_data: o.animation_data_clear()
sc.render.resolution_percentage = 40; sc.eevee.taa_render_samples = 4; sc.render.use_overwrite = True
sc.render.image_settings.color_management = "FOLLOW_SCENE"
chamber = [(-2.25, 0, 0), (1.95, 0, 0), (-2.25, 0, 2.95), (1.95, 0, 2.95)]
for name, (t, yaw, pitch, dist, lens, fr) in poses.items():
    sc.frame_set(fr)
    rig.location = t; rig.rotation_euler = (math.radians(-pitch), 0, math.radians(-yaw))
    cam.location = (0, -dist, 0); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.lens = lens
    bpy.context.view_layer.update()
    pr = [p for p in CM.project(chamber) if p[2] > 0]
    bx = (min(p[0] for p in pr), max(p[0] for p in pr), min(p[1] for p in pr), max(p[1] for p in pr)) if pr else None
    sl = bpy.data.objects.get("SLAB_0"); sb = CM.obj_screen_box([sl]) if sl else None
    print("POSE", name, "cam", [round(v, 2) for v in cam.matrix_world.translation], "chamber", [round(v, 2) for v in bx] if bx else None,
          "slab0", [round(v, 2) for v in sb] if sb else None)
    sc.render.filepath = f"{od}/p_{name}.png"; bpy.ops.render.render(write_still=True)
