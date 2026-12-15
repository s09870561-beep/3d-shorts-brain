import bpy, sys
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_states as ST, cv_cam as CM
keep = int(sys.argv[sys.argv.index("--") + 1])
sc = bpy.context.scene; sc.frame_set(15); ST.apply("hook"); CM.set_pose("hook")
pines = sorted([o for o in bpy.data.objects if o.name.startswith(("PINE_", "SAPLING_"))], key=lambda o: o.name)
for k, o in enumerate(pines): o.hide_render = k >= keep
sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 8; sc.render.use_overwrite = True
sc.render.filepath = r"D:\3d shorts\_temp\cave_build\prev\r1\dbg_pines_%d.png" % keep
bpy.ops.render.render(write_still=True); print("RENDER_OK", keep, flush=True)
