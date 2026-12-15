# ---- 5. render speed: grass lip trimmed to ~300 camera-visible clumps (lawn lip near the pit + pit back rim); production settings locked
g = OB["Grass_Lip_Strip"]; me = g.data; at = me.attributes["dens"]
for i, v in enumerate(me.vertices):
    x, y = v.co.x, v.co.y; ax = abs(x)
    lip = (4.25 <= ax <= 8.6) and y <= 1.1
    rim = (ax <= 4.5) and (5.95 <= y <= 6.75)
    d = at.data[i].value
    if lip: d *= (1 - sstep(7.6, 8.6, ax)) * (1 - sstep(0.7, 1.1, y)) * 1.15
    elif rim: d *= (1 - sstep(6.4, 6.75, y))
    else: d = 0.0
    at.data[i].value = d
dm = next(n for n in bpy.data.node_groups["GN_GrassLip"].nodes if n.bl_idname == "ShaderNodeMath")
def count():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    return sum(1 for d in dg.object_instances if d.is_instance and d.parent and d.parent.original == g)
n = count()
if n: dm.inputs[1].default_value *= 300.0 / n
log("grass lip trimmed:", n, "->", count(), "instances (density", round(dm.inputs[1].default_value, 1), ")")
e = sc.eevee; r = sc.render
e.taa_render_samples = 24; e.volumetric_samples = 64; e.volumetric_tile_size = "8"; e.use_raytracing = True; e.ray_tracing_options.resolution_scale = "2"
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"; r.image_settings.color_management = "FOLLOW_SCENE"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
r.filepath = "D:/3d shorts/basement/frames/frame_####.png"; r.use_overwrite = False; r.use_placeholder = False
log("LOCKED spp", e.taa_render_samples, "vsamp", e.volumetric_samples, "tile", e.volumetric_tile_size, "rt 1:" + e.ray_tracing_options.resolution_scale, "mb", r.motion_blur_shutter,
    r.resolution_x, "x", r.resolution_y, sc.view_settings.look, "overwrite", r.use_overwrite, "placeholder", r.use_placeholder)
# measured: tree shadows cost ~5.7 s/frame and are invisible under the storm sun (diff 0.01/255) -> keep them only for the sunny hook
for o in [o for o in OB if o.name.startswith("Tree_Yard")]:
    o.visible_shadow = True; o.keyframe_insert("visible_shadow", frame=1)
    o.visible_shadow = False; o.keyframe_insert("visible_shadow", frame=150)
    for fc in fcurves(o):
        if fc.data_path == "visible_shadow":
            for k in fc.keyframe_points: k.interpolation = "CONSTANT"
sc.frame_set(100); a = OB["Tree_Yard_01"].visible_shadow; sc.frame_set(400); b = OB["Tree_Yard_01"].visible_shadow
log("tree shadows keyed: f100", a, "f400", b)
e.light_threshold = 0.03
log("light_threshold 0.01 -> 0.03 (-5 s/frame, mean diff 1/255)")
