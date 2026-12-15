import bpy, sys
sc = bpy.context.scene; sc.frame_set(1865)
mode = sys.argv[sys.argv.index("--") + 1]
for o in bpy.data.objects:
    if o.type == "LIGHT" and not o.hide_render:
        d = o.data; print("LIGHT", o.name, d.type, round(d.energy,1), "shadow", d.use_shadow, "res", round(getattr(d, "shadow_maximum_resolution", -1),4), "jit", getattr(d,"use_shadow_jitter",None), "rad", round(getattr(d,"shadow_soft_size",0),3))
print("EEVEE shadow_res_scale", getattr(sc.eevee, "shadow_resolution_scale", None), "rays", sc.eevee.shadow_ray_count, "steps", sc.eevee.shadow_step_count)
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.eevee.taa_render_samples = 8
r.use_border = True; r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.3, 0.85, 0.55, 0.9
if mode == "fine":
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.data.shadow_maximum_resolution = 0.001
    if hasattr(sc.eevee, "shadow_resolution_scale"): sc.eevee.shadow_resolution_scale = 1.0
if mode == "noshadow":
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.data.use_shadow = False
r.filepath = f"D:/3d shorts/_temp/bugcheck2/sh_{mode}.png"; r.image_settings.file_format = "PNG"
if mode != "list": bpy.ops.render.render(write_still=True)
