"""One-process render profiler: compile once, then time variants. blender -b dam.blend --python _prof.py -- <state> <pct> <spp>"""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM
a = sys.argv[sys.argv.index("--") + 1:]
state, pct, spp = a[0], int(a[1]), int(a[2])
sc = bpy.context.scene; ee = sc.eevee
ST.apply(state, flow=1.3); CM.set_pose(state)
sc.render.resolution_percentage = pct; ee.taa_render_samples = spp; sc.render.use_persistent_data = True
sc.render.filepath = "D:/3d shorts/_temp/dam_build/prev/probe/prof.png"
def R(tag):
    t = time.time(); bpy.ops.render.render(write_still=True); print(f"PROF {tag:28s} {time.time()-t:7.1f} s", flush=True)
def hide(pref, v):
    for o in sc.objects:
        if o.name.startswith(pref) and not o.name.endswith("_src"): o.hide_render = v
R("warmup(compile)")
R("base")
hide("ATM_Haze", True); R("no haze"); hide("ATM_Haze", False)
vs, vss, vt = ee.volumetric_samples, ee.volumetric_shadow_samples, ee.volumetric_tile_size
ee.volumetric_samples = 32; ee.volumetric_shadow_samples = 4; ee.volumetric_tile_size = "16"; R("haze light-vol 32/4/t16")
ee.volumetric_samples, ee.volumetric_shadow_samples, ee.volumetric_tile_size = vs, vss, vt
hide("FOL_", True); R("no foliage"); hide("FOL_", False)
hide("WATER_", True); hide("FOAM_", True); R("no water/foam"); hide("WATER_", False); hide("FOAM_", False)
sm = ee.use_shadows; ee.use_shadows = False; R("no shadows"); ee.use_shadows = sm
rt = ee.use_raytracing; ee.use_raytracing = False; R("no raytracing"); ee.use_raytracing = rt
