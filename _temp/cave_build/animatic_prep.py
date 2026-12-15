"""Animatic overrides IN MEMORY ONLY (never saved): 360x640, 4 TAA, every 2nd frame (15 fps), lighter volumes,
no motion blur. Resume-safe (overwrite off). blender -b cave.blend --python animatic_prep.py -s A -e B -a"""
import bpy
sc = bpy.context.scene; r = sc.render; ee = sc.eevee
r.resolution_x, r.resolution_y, r.resolution_percentage = 360, 640, 100
ee.taa_render_samples = 4; ee.volumetric_samples = 24; ee.volumetric_tile_size = "16"
r.use_motion_blur = False; sc.frame_step = 2
r.use_overwrite = False; r.use_placeholder = False; r.use_persistent_data = True
r.filepath = "D:/3d shorts/_temp/animatic/a_####"
r.image_settings.color_management = "FOLLOW_SCENE"
print("ANIMATIC prep", r.resolution_x, r.resolution_y, ee.taa_render_samples, sc.frame_step, flush=True)
