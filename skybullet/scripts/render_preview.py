"""Gate 2 preview (half res, low samples, JPEG). Run:
blender -b skybullet.blend -P scripts/render_preview.py -s A -e B -a -- OUTDIR
s_load execs s_shots and registers the frame_change_pre handler; -a then renders each frame through go(f)."""
import bpy, os, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0] if argv else r"D:\3d shorts\skybullet\previews\pv1"
os.makedirs(out, exist_ok=True)
exec(compile(open(r"D:\3d shorts\skybullet\scripts\s_load.py", encoding="utf8").read(), "s_load", "exec"))
sc = bpy.context.scene
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 8
sc.render.use_motion_blur = False
sc.render.use_persistent_data = True
im = sc.render.image_settings
try: im.media_type = "IMAGE"
except Exception: pass
im.file_format = "JPEG"; im.quality = 88
try: im.color_management = "FOLLOW_SCENE"
except Exception: pass
sc.render.use_overwrite = False; sc.render.use_placeholder = True
sc.render.filepath = os.path.join(out, "####")
sc.camera = bpy.data.objects["CAM"]
print("PREVIEW READY", out, flush=True)
