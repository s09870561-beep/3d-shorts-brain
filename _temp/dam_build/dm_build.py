"""Reel #5 'How to Invent a Dam' - Gate 2 set build. Wipes and rebuilds D:/3d shorts/dam/dam.blend from scratch.
blender -b --factory-startup --python dm_build.py"""
import bpy, sys, os, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
T0 = time.time()
def log(*a): print(f"[{time.time()-T0:6.1f}s]", *a, flush=True)

import dm_common as C, dm_layout as L, dm_mats as MT, dm_terrain as TR, dm_hero as HE, dm_water as WA
import dm_village as VI, dm_dress as DR, dm_light as LI, dm_states as ST, dm_cam as CM

OUT = os.path.join(C.DAM, "dam.blend")
N = json.load(open(r"D:/3d shorts/_temp/dam_timestamps.json", encoding="utf-8"))["N"]

for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
sc = bpy.context.scene
for k, v in (("lvl_res", -10.0), ("riv_off", 0.5), ("night", 0.0), ("flow", 0.0)): sc[k] = v
for c in C.COLLS + ["05_Water", "05_Water_Jet", "06_Village", "07_Cameras"]: C.coll(c)

M = MT.build_all(); log("materials", len(M))
t, f = TR.build(); t.data.materials.append(M["terrain"]); f.data.materials.append(M["cut"]); log("terrain")
for _o in TR.pit_lid(): _o.data.materials.append(M["cut"] if "Face" in _o.name else M["terrain"])   # B1-B6 meadow over the pit
TR.chute_lid().data.materials.append(M["terrain"])                                                    # B1-B3 hillside over the chute
H = HE.build(M); log("hero")
W, zfree = WA.build(M); WA.jet_fx(M); log("water")
vobjs, centers = VI.build(M); log("village", len(vobjs))
A = DR.append_assets(); DR.retint(); DR.wet_boulders(); log("assets", len(A))
# fir_sapling_medium twigs: alpha-tested SHADOW pass on 81 x 0.4-0.7M-face firs exceeds the 2 s Windows GPU timeout (TDR -> nvlddmkm reset).
# Opaque card shadows until TdrDelay is raised (set_tdr.ps1); flip FIR_DAPPLED_SHADOW to True afterwards.
FIR_DAPPLED_SHADOW = True    # TdrDelay raised to 60 s on 2026-12-03
for _m in bpy.data.materials:
    if _m.name.startswith("fir_sapling_medium_twigs"): _m.use_transparent_shadow = FIR_DAPPLED_SHADOW
F, info = DR.build(A); log("dress")
bould, gaps = DR.hero_boulders(info, M); WA.boulder_foam(M, zfree, bould); clay = DR.clay_fill(M)
import dm_fx as FXB
RIM = L.CLAY_RIM - 0.03; sc["clay_rim"] = RIM
FXB.build(M, zfree, bould, gaps, RIM, WA.section); log("story fx", round(RIM, 3))
lamps = DR.street_lamps(info, M); log("hero boulders + lamps")
DR.prune_unused_assets(); log("prune")
LI.world(); LI.lights(H["dam_lamps"], lamps, centers); LI.render_settings(sc, N); LI.compositor(sc); log("light + render")
CM.rig(); CM.set_pose("river_valley"); ST.apply("river_valley", flow=0.0)
for o in bpy.data.objects:                       # anchors / instance sources never render
    if o.name.endswith("_src"): o.hide_render = True
stats = {"objects": len(bpy.data.objects), "meshes": len(bpy.data.meshes), "materials": len(bpy.data.materials),
         "images": len(bpy.data.images), "faces_own": sum(len(m.polygons) for m in bpy.data.meshes)}
log("STATS", stats)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
log("SAVED", OUT)
