import bpy, sys, math, json
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_cam as CM
a = sys.argv[sys.argv.index("--") + 1:]
f = int(a[0]); out = a[1]; pose = json.loads(a[2])
sc = bpy.context.scene; rig, cam = CM.rig()
for idb in (rig, cam, cam.data): idb.animation_data_clear()
sc.frame_set(f); CM.set_pose((tuple(pose[0]), pose[1], pose[2], pose[3], pose[4])); cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 4; sc.render.use_overwrite = True; sc.render.filepath = out
sc.render.image_settings.color_management = "FOLLOW_SCENE"; bpy.ops.render.render(write_still=True)
