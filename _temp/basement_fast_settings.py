import bpy
sc = bpy.context.scene; e = sc.eevee; r = sc.render
def setenum(obj, attr, val):
    try: setattr(obj, attr, val)
    except TypeError as ex: print("FS| enum fail", attr, ex)
print("FS| before: spp", e.taa_render_samples, "rt", e.use_raytracing, getattr(e.ray_tracing_options, "resolution_scale", None),
      "vtile", e.volumetric_tile_size, "vsamp", e.volumetric_samples, "overwrite", r.use_overwrite, "placeholder", r.use_placeholder)
e.taa_render_samples = 24
setenum(e.ray_tracing_options, "resolution_scale", "2")
setenum(e, "volumetric_tile_size", "8")
e.volumetric_samples = 32
r.use_overwrite = False; r.use_placeholder = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"
print("FS| after: engine", r.engine, "spp", e.taa_render_samples, "rt", e.use_raytracing, e.ray_tracing_options.resolution_scale,
      "vtile", e.volumetric_tile_size, "vsamp", e.volumetric_samples, "mb", r.use_motion_blur, r.motion_blur_shutter,
      "overwrite", r.use_overwrite, "placeholder", r.use_placeholder, "res", r.resolution_x, r.resolution_y, r.resolution_percentage)
bpy.ops.wm.save_mainfile(); print("FS| SAVED", bpy.data.filepath)
