"""Full-res per-setting cost: blender -b dam.blend --python _prof3.py -- <state> <spp>"""
import bpy, sys, os, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM, dm_perf as PF
a = sys.argv[sys.argv.index("--") + 1:]; state, spp = a[0], int(a[1])
sc = bpy.context.scene; ee = sc.eevee
ST.apply(state, flow=1.3); CM.set_pose(state); PF.apply(sc)
sc.render.resolution_percentage = 100; ee.taa_render_samples = spp; sc.render.use_persistent_data = True
sc.render.filepath = "D:/3d shorts/_temp/dam_build/prev/probe/prof3.png"
def R(tag):
    t = time.time(); bpy.ops.render.render(write_still=True); print(f"PROF {tag:30s} {time.time()-t:7.1f} s", flush=True)
R("warmup"); R("base")
v = (ee.volumetric_samples, ee.volumetric_shadow_samples, ee.volumetric_tile_size)
ee.volumetric_samples, ee.volumetric_shadow_samples, ee.volumetric_tile_size = 32, 4, "16"; R("vol 32/4/t16")
ee.volumetric_samples, ee.volumetric_shadow_samples, ee.volumetric_tile_size = v
h = bpy.data.objects.get("ATM_Haze"); h.hide_render = True; R("no haze"); h.hide_render = False
fg = ee.fast_gi_resolution; ee.fast_gi_resolution = "4"; R("fast gi res 4"); ee.fast_gi_resolution = fg
ro = ee.ray_tracing_options; rs = ro.resolution_scale; ro.resolution_scale = "4"; R("RT 1:4"); ro.resolution_scale = rs
ee.use_raytracing = False; R("no RT"); ee.use_raytracing = True
mb = sc.render.use_motion_blur; sc.render.use_motion_blur = False; R("no motion blur"); sc.render.use_motion_blur = mb
sp = ee.shadow_pool_size; ee.shadow_pool_size = "256"; R("shadow pool 256"); ee.shadow_pool_size = sp
for o in sc.objects:
    if o.name.startswith("FOL_") and o.name.split("_")[1] in ("Conifers", "BigFirs", "Broadleaf"): o.hide_render = True
R("no trees")
