import bpy, time
sc = bpy.context.scene; r = sc.render; e = sc.eevee; r.use_overwrite = True
def run(tag, f=2150):
    sc.frame_set(f); r.filepath = "D:/3d shorts/_temp/bench/prof_%s.png" % tag; t = time.time(); bpy.ops.render.render(write_still=True)
    print("PF|", tag, round(time.time() - t, 1), flush=True)
run("warm"); run("base")
e.use_fast_gi = False; run("no_fastgi"); e.use_fast_gi = True
st, rc = e.shadow_step_count, e.shadow_ray_count; e.shadow_step_count = 3; run("shadow_steps3"); e.shadow_step_count = st
lt = e.light_threshold; e.light_threshold = 0.05; run("light_thr05"); e.light_threshold = lt
r.use_motion_blur = False; run("no_mb"); r.use_motion_blur = True
e.use_raytracing = False; run("no_rt"); e.use_raytracing = True
vs = e.volumetric_samples; e.volumetric_samples = 16; run("vol16"); e.volumetric_samples = vs
ve = e.volumetric_end; e.volumetric_end = 170; run("volend170"); e.volumetric_end = ve
hid = [o for o in bpy.data.objects if o.name.startswith(("Grass_Lip", "Yard_", "BG_TreeSil", "Tree_Yard", "Bush_", "Grass_Clump"))]
for o in hid: o.hide_render = True
run("no_veg_fence")
for o in hid: o.hide_render = False
pl = [o for o in bpy.data.objects if o.type == "LIGHT" and o.name not in ("LGT_Sun_Overcast",)]
for o in pl: o.data.shadow_resolution_scale = 0.5
run("lightshadowres05")
