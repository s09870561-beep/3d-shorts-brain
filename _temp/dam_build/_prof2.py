"""Fast one-process profiler: blender -b dam.blend --python _prof2.py -- <state> <pct> <spp>"""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM
a = sys.argv[sys.argv.index("--") + 1:]
state, pct, spp = a[0], int(a[1]), int(a[2])
sc = bpy.context.scene; ee = sc.eevee
ST.apply(state, flow=1.3); CM.set_pose(state)
sc.render.resolution_percentage = pct; ee.taa_render_samples = spp; sc.render.use_persistent_data = True
sc.render.filepath = "D:/3d shorts/_temp/dam_build/prev/probe/prof2.png"
def R(tag):
    t = time.time(); bpy.ops.render.render(write_still=True); print(f"PROF {tag:30s} {time.time()-t:7.1f} s", flush=True)
def hide(pref, v):
    for o in sc.objects:
        if o.name.startswith(pref) and not o.name.endswith("_src"): o.hide_render = v
def alpha_mesh(o):
    for s in o.material_slots:
        m = s.material
        if not (m and m.use_nodes): continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b and b.inputs["Alpha"].is_linked and not o.name.startswith(("WATER_", "FOAM_", "FX_", "OVL_", "ATM_")): return True
    return False
leafy = [o for o in bpy.data.objects if o.type == "MESH" and alpha_mesh(o)]
print("PROF leafy", len(leafy), sum(len(o.data.polygons) for o in leafy), flush=True)
shl = [o.name for o in sc.objects if o.type == "LIGHT" and not o.hide_render and o.data.use_shadow]
print("PROF shadow lights", shl, flush=True)
R("warmup(compile)")
R("base")
hide("ATM_Haze", True); R("no haze"); hide("ATM_Haze", False)
rim = bpy.data.objects.get("LT_SkyRim")
if rim and not rim.hide_render:
    rim.data.use_shadow = False; R("rim shadow off"); rim.data.use_shadow = True
ts = [(m, m.use_transparent_shadow) for m in bpy.data.materials]
for m, _ in ts: m.use_transparent_shadow = False
R("opaque shadows (no alpha)")
for m, v in ts: m.use_transparent_shadow = v
vs = [(o, o.visible_shadow) for o in leafy]
for o, _ in vs: o.visible_shadow = False
R("leaves cast no shadow")
for o, v in vs: o.visible_shadow = v
sp = ee.shadow_pool_size; ee.shadow_pool_size = "1024"; R("shadow pool 1024"); ee.shadow_pool_size = sp
sm = ee.use_shadows; ee.use_shadows = False; R("no shadows"); ee.use_shadows = sm
v3 = ee.volumetric_samples, ee.volumetric_shadow_samples, ee.volumetric_tile_size
ee.volumetric_samples = 32; ee.volumetric_shadow_samples = 4; ee.volumetric_tile_size = "16"; R("vol 32/4/t16")
