"""Rebuild D:\\3d shorts\\dam\\dam.blend (Gate 2 set: diorama, hero assemblies, materials, lights, LOCKED render settings).
blender -b --factory-startup --python dm_build.py"""
import bpy, os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for m in [k for k in sys.modules if k.startswith("dm_")]: del sys.modules[m]
import dm_common as C, dm_terrain as T, dm_mats as MT, dm_hero as HR, dm_light as LT, dm_states as ST, dm_cam as CM

T0 = time.time()
def log(*a): print(f"[{time.time()-T0:6.1f}s]", *a, flush=True)

TS_PATH = r"D:\3d shorts\_temp\dam_timestamps.json"
N = json.load(open(TS_PATH))["N"] if os.path.exists(TS_PATH) else 1680      # placeholder until the VO is locked
OUT = os.path.join(C.DAM, "dam.blend")

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)
sc = bpy.context.scene; sc.name = "DAM"
for n in C.COLLS: C.coll(n)
sc["twi"] = 0.0; sc["flow"] = 0.0

M = MT.all_materials(); log("materials", len(M))
tn = T.build_terrain("TERRAIN_Natural", "nat", M["top"], M["strata"])
ts = T.build_terrain("TERRAIN_Spill", "spill", M["top"], M["strata"])
log("terrain", len(tn.data.polygons), len(ts.data.polygons))
cl = lambda v: (lambda x: v)
T.build_water("WATER_River", T.X0, T.X1, T.river_level, "nat", M["water"], ymax=4.0, cap_left=True, cap_right=True)
T.build_water("WATER_Pond", T.X0, -0.55, cl(T.CLAY_LEVEL), "nat", M["water"], ymax=9.0, cap_left=True)
T.build_water("WATER_Res_Thin", T.X0, T.THIN_X[0], cl(T.RES_LEVEL), "spill", M["water"], ymax=T.Y1, cap_left=True)
T.build_water("WATER_Res_Grav", T.X0, 0.0, cl(T.RES_LEVEL), "spill", M["water"], ymax=T.Y1, cap_left=True)
T.build_water("WATER_Down", 0.0, T.X1, T.river_level, "spill", M["water"], ymax=4.0, cap_right=True)
T.build_spill_water("WATER_Spill", M["water"])
for nm, fv in (("WATER_River", 1.0), ("WATER_Down", 1.0), ("WATER_Spill", 1.0), ("WATER_Pond", 0.12), ("WATER_Res_Thin", 0.08), ("WATER_Res_Grav", 0.08)):
    bpy.data.objects[nm]["foamy"] = fv
log("water")

HR.boulders(M); HR.clay_plugs(M)
HR.foam_patches(M, [(0.85, 1.07, 0.26), (1.55, 1.12, 0.20), (0.85, 1.96, 0.26), (1.50, 2.02, 0.18), (0.80, 0.16, 0.16), (2.3, 1.5, 0.16)], "FOAM_B")
HR.spillway(M); HR.thin_wall(M); HR.gravity_dam(M)
HR.pressure_arrows(M, T.THIN_X[0], "OVL_Pressure_Thin"); HR.pressure_arrows(M, 0.0, "OVL_Pressure_Grav")
HR.penstock(M); HR.sluice_gate(M); HR.jet(M); HR.pelton(M)
term = HR.generator(M); HR.power_line(M, term); HR.bridge(M)
for k, (x, y, r, s) in enumerate(HR.HOUSES): HR.house(M, k, x, y, r, s)
log("hero assemblies + village")
trees = HR.foliage(); HR.retint_kenney()
kn = {me.name: len([1 for p in me.polygons for _ in range(len(p.vertices) - 2)]) for me in bpy.data.meshes if me.name.startswith("KN_")}
log("foliage", len(trees), "pines | kenney tris", kn)

# anchors for later beats
for nm, loc in (("ANCHOR_DamSite", (0, 2, 0)), ("ANCHOR_Turbine", tuple(HR.WHEEL)), ("ANCHOR_Village", (12, 4.8, 0))):
    C.empty(nm, "08_Asset_Anchors", loc)

LT.world(); LT.lights()
eng = LT.render_settings(sc, N, raytrace=os.environ.get("DAM_RT", "1") == "1")
LT.compositor(sc)
CM.rig(); ST.apply("gravity"); CM.set_pose("gravity")
sc.frame_set(1)

tris = sum(len(o.data.loop_triangles) if o.type == "MESH" and not o.data.loop_triangles.__len__() == 0 else 0 for o in bpy.data.objects)
for o in bpy.data.objects:
    if o.type == "MESH": o.data.calc_loop_triangles()
tris = sum(len(o.data.loop_triangles) for o in bpy.data.objects if o.type == "MESH")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
r = sc.render
log(f"saved {OUT} | engine {eng} | {r.resolution_x}x{r.resolution_y}@{r.resolution_percentage}% fps {r.fps} | frames 1-{sc.frame_end} "
    f"| taa {sc.eevee.taa_render_samples} | rt {sc.eevee.use_raytracing} | mb {r.use_motion_blur} {r.motion_blur_shutter} "
    f"| persistent {r.use_persistent_data} | overwrite {r.use_overwrite} placeholder {r.use_placeholder} | {r.filepath} "
    f"| {sc.view_settings.view_transform} / {sc.view_settings.look} | objects {len(bpy.data.objects)} | tris {tris}")
