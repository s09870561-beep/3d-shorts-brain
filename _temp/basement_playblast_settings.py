import bpy
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 50
r.use_motion_blur = False
sc.eevee.taa_render_samples = 4; sc.eevee.use_raytracing = False
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "IMAGE"
r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; r.image_settings.color_management = "FOLLOW_SCENE"
r.filepath = "D:/3d shorts/_temp/playblast_frames/f_"
r.use_file_extension = True
