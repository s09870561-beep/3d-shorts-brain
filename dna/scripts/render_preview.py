"""Gate 2 preview render (half res, low samples, JPEG), resumable.
blender -b dna.blend -P render_preview.py -- START END OUTDIR"""
import bpy, os, sys

argv = sys.argv[sys.argv.index("--") + 1:]
f0, f1, out = int(argv[0]), int(argv[1]), argv[2]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 8
sc.render.use_motion_blur = False
sc.render.image_settings.media_type = "IMAGE"
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 88
sc.render.image_settings.color_management = "FOLLOW_SCENE"
sc.camera = bpy.data.objects["CAM_MAIN"]
for f in range(f0, f1 + 1):
    path = os.path.join(out, f"{f:04d}.jpg")
    if os.path.exists(path):
        continue
    sc.frame_set(f)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("DONE", f, flush=True)
