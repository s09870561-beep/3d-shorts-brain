# Render ONE motion-test clip per process (fresh GPU memory). usage: blender -b file --python render_clips.py -- <name>
import bpy, os, sys
CLIPS = {"1_dig": (330, 375), "2_cavein": (402, 447), "3_crawl": (690, 735), "4_escape": (1258, 1303), "5_finale": (1468, 1513)}
name = sys.argv[sys.argv.index("--") + 1]
a, b = CLIPS[name]
sc = bpy.context.scene
exec(bpy.data.texts["t57_handlers.py"].as_string())
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 8
sc.render.use_motion_blur = False
sc.render.use_overwrite = False          # resume: skip frames already on disk
sc.render.use_placeholder = False
ims = sc.render.image_settings; ims.media_type = 'IMAGE'; ims.file_format = 'PNG'
d = os.path.join(r"D:\3d shorts\tunnel57\renders\clips", name); os.makedirs(d, exist_ok=True)
sc.frame_start, sc.frame_end = a, b
sc.render.filepath = os.path.join(d, "f_")
bpy.ops.render.render(animation=True)
print("CLIP DONE", name, flush=True)
