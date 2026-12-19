import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene; f = int(a[0]); out = a[1]
sc.render.image_settings.color_management = "FOLLOW_SCENE"
sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"
sc.render.resolution_percentage = int(a[2]) if len(a) > 2 else 100
sc.frame_set(f); sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out)
