"""Workbench framing pass on the ANIMATED scene (no state apply): blender -b dam.blend --python dm_wbframes.py -- <outdir> <f1,f2,...> [w h]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
outd, frames = a[0], [int(f) for f in a[1].split(",")]
w, h = (int(a[2]), int(a[3])) if len(a) > 3 else (216, 384)
os.makedirs(outd, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = False; sh.show_cavity = False
sc.render.resolution_percentage = 100; sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.use_compositing = False; sc.render.use_motion_blur = False
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_management = "FOLLOW_SCENE"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0
for f in frames:
    sc.frame_set(f)
    sc.render.filepath = os.path.join(outd, f"f{f:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("WB", f)
