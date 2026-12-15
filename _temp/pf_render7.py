import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; T = {}
def pre(s, *a): T["t"] = time.time()
def post(s, *a): print("P7| f", s.frame_current, round(time.time() - T["t"], 1), "s", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
OUT = "D:/3d shorts/basement/previews/preflight/"
for f, n in ((10, "pf_f10_bite1"), (24, "pf_f24_hole"), (501, "pf_f501_40tons"), (861, "pf_f861_drain"), (1360, "pf_f1360_dark"), (1640, "pf_f1640_radon"), (1800, "pf_f1800_fan")):
    sc.frame_set(f); r.filepath = OUT + n + ".png"; bpy.ops.render.render(write_still=True)
e = sc.eevee
print("P7| settings in file:", r.resolution_x, r.resolution_y, r.resolution_percentage, "spp", e.taa_render_samples, "vsamp", e.volumetric_samples, "tile", e.volumetric_tile_size, "rt 1:" + e.ray_tracing_options.resolution_scale, "mb", r.motion_blur_shutter, sc.view_settings.look, "out", r.filepath)
