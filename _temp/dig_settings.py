import bpy
sc = bpy.context.scene; e = sc.eevee; r = sc.render
print("SET|", r.resolution_x, r.resolution_y, r.resolution_percentage, "spp", e.taa_render_samples, "vsamp", e.volumetric_samples, "tile", e.volumetric_tile_size, "rt 1:" + e.ray_tracing_options.resolution_scale, "mb", r.use_motion_blur, r.motion_blur_shutter, "overwrite", r.use_overwrite, "placeholder", r.use_placeholder, "out", r.filepath, sc.view_settings.look)
