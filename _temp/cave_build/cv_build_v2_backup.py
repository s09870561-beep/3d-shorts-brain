"""Rebuild D:\\3d shorts\\cave\\cave.blend from scratch.
blender -b --factory-startup --python cv_build.py"""
import bpy, os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
for m in [k for k in sys.modules if k.startswith("cv_")]: del sys.modules[m]
import cv_common as C, cv_set as S, cv_mats as MT, cv_light as LT, cv_cam as CM, cv_states as ST
from mathutils import Vector, Matrix
import bmesh

T0 = time.time()
def log(*a): print(f"[{time.time()-T0:6.1f}s]", *a, flush=True)

TS = json.load(open(r"D:\3d shorts\_temp\cave_timestamps.json", encoding="utf-8"))
N = TS["N"]
OUT = os.path.join(C.CAVE, "cave.blend")

# clean factory scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
scene = bpy.context.scene; scene.name = "CAVE"
for n in C.COLLS: C.coll(n)

rock, P, Y = S.build_rock(None); log("rock", len(rock.data.polygons))
M = MT.all_materials(rock); rock.data.materials.append(M["rock"])
layers = S.build_soil_snow(M["soil"], M["snow"], P, Y); log("soil + snow", [o.name for o in layers])
cut = S.build_cutters(M["rock"])
C.apply_boolean(rock, cut)
log("chamber boolean", len(rock.data.polygons))
S.tag_interior(rock)
rock.data.set_sharp_from_angle(angle=math.radians(50))
for o_ in [rock] + layers:                     # planar cut face (and back cap): flat shading, no smeared smooth normals
    for p_ in o_.data.polygons:
        if abs(p_.normal.y) > 0.995: p_.use_smooth = False
live = S.live_cutters(M["rock"])
order = (["CUT_HearthRecess", "CUT_Trench", "CUT_Intake", "CUT_Flue", "CUT_FlueNotch"] + [k for k in live if k.startswith("CUT_Niche")]
         + [k for k in live if k.startswith("CUT_Crack")])
S.add_live_booleans(rock, [live[k] for k in order])
for o_ in layers:
    if o_.name.endswith("Plateau"): S.add_live_booleans(o_, [live["CUT_Flue"]])
log("live cutters", order)

S.build_arch(M["arch"])
S.build_wall(M["stone_wall"], M["oak"], M["iron"], M["glass"], M["lintel"])
S.build_hearth(M["hearth"], M["oak"], M["iron"], M["char"])
S.build_chimney_cap(M["hearth"])
S.build_floor(M["boards"], M["rug"])
S.build_fire(M["flame"], M["ember"], M["char"])
S.build_kettle(M["iron"]); log("structures")

A = S.append_asset_collections() if os.path.exists(os.path.join(C.PH, "cave_assets.blend")) else {}
log("assets", sorted(A))
nt = S.place_foliage(A); props = S.place_props(A)
alc, fw = S.build_firewood_alcove(A, M["hearth"])
log("foliage", nt, "props", list(props), "| firewood rows", fw.get("rows"), "bottom contact gap", fw.get("bottom_contact_gap"))

# lighting / world / FX
LT.world()
Mw, L = S.wall_matrix()
wc = Mw @ Vector((0.28, (S.WIN_S[0] + S.WIN_S[1]) / 2, (S.WIN_Z[0] + S.WIN_Z[1]) / 2))
wn = (Mw.to_3x3() @ Vector((1, 0, 0))).normalized()
niches = [(x + 0.15, S.back_wall_y(x, z + 0.2) + 0.08, z + 0.26) for (x, z, w) in S.NICHES]
LT.lights(None, (S.HX, S.HY + 0.18), niches, tuple(wc), tuple(wn))
LT.light_blocker(); LT.volumes(); LT.blizzard(); log("lights/fx")

# chunky 3D "10 FEET" callout on the cut face (thermal beat): bold extruded #FFE066 + dark outline + thick bracket
FONT = next((f for f in ("C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/ariblk.ttf") if os.path.exists(f)), None)
def ovl_text(name, mat, off, ext, y):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = "10 FEET"; cu.size = 0.62; cu.extrude = ext; cu.offset = off
    cu.bevel_depth = 0.008; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.materials.append(mat)
    if FONT: cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    o = bpy.data.objects.new(name, cu); C.coll("07_FX_Overlays").objects.link(o)
    o.location = (-0.80, y, (S.CROWN + S.ZTOP0) / 2); o.rotation_euler = (math.radians(90), 0, 0); o.visible_shadow = False
    return o
ovl_text("OVL_10FT_Text", M["ovl_yellow"], 0.0, 0.07, -0.16)
ovl_text("OVL_10FT_TextOutline", M["ovl_dark"], 0.05, 0.05, -0.10)
def bracket(name, mat, grow, y0, y1):
    bm = bmesh.new(); xa = -1.72; w = 0.06 + grow
    C.box_bm(bm, xa - w, xa + w, y0, y1, S.CROWN + 0.30 - grow, S.ZTOP0 - 0.30 + grow)
    for z0, sgn in ((S.CROWN, 1), (S.ZTOP0, -1)):
        C.box_bm(bm, xa - 0.30 - grow, xa + 0.30 + grow, y0, y1, z0 - 0.05 - grow, z0 + 0.05 + grow)
        tip, base = z0 + sgn * (0.07 - grow), z0 + sgn * (0.36 + grow)
        for yy in (y0, y1):
            pass
        vs = [bm.verts.new((xa, y0, tip)), bm.verts.new((xa - 0.17 - grow, y0, base)), bm.verts.new((xa + 0.17 + grow, y0, base)),
              bm.verts.new((xa, y1, tip)), bm.verts.new((xa - 0.17 - grow, y1, base)), bm.verts.new((xa + 0.17 + grow, y1, base))]
        for f in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)): bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = C.obj_from_bm(name, bm, "07_FX_Overlays", mat); o.visible_shadow = False
    return o
bracket("OVL_10FT_Arrow", M["ovl_yellow"], 0.0, -0.20, -0.13)
bracket("OVL_10FT_ArrowOutline", M["ovl_dark"], 0.03, -0.12, -0.09)

# camera rig, render settings, audio sync, markers
CM.rig(); CM.set_pose("hook")
eng = LT.render_settings(scene, N)
se = scene.sequence_editor_create()
coll_strips = se.strips if hasattr(se, "strips") else se.sequences
for s in list(coll_strips): coll_strips.remove(s)
snd = coll_strips.new_sound("AUDIO_SYNC", TS["audio"], 1, 1)
scene.timeline_markers.clear()
for k, c in enumerate(TS["chains"]):
    scene.timeline_markers.new(f"S{k+1:02d}_{c['name'].replace(' ', '')}", frame=c["problem"]["frame_start"])
    scene.timeline_markers.new(f"S{k+1:02d}_fix", frame=c["fix"]["frame_start"])
for p in TS["peach_terms"]: scene.timeline_markers.new("PEACH_" + p["text"].upper().replace(" ", "_"), frame=p["frame_start"])
scene.timeline_markers.new("STAT_10FEET", frame=TS["stat_yellow"]["frame_start"])
scene.timeline_markers.new("SILENCE_in", frame=TS["dead_silence_kill_you"]["frame_start"])
scene.timeline_markers.new("SILENCE_out", frame=TS["dead_silence_kill_you"]["frame_end_inclusive"] + 1)
scene.timeline_markers.new("S08_Payoff", frame=TS["payoff"]["outside"]["frame_start"])
scene.timeline_markers.new("HOME_end", frame=TS["end_of_home_frame"])
scene.timeline_markers.new("LOOP_N", frame=N)
scene["N"] = N
ST.apply("hook")
scene.frame_set(1)
# hide helper geometry in the viewport
for o in bpy.data.collections["02_Cutters"].objects: o.hide_set(True)
for n in ("VOL_Blizzard_Left", "VOL_Blizzard_Top", "VOL_Interior_Haze", "VOL_CarbonMonoxide", "FX_SunBlocker", "AREA_Plaster_Bounce"):
    o = bpy.data.objects.get(n)
    if o: o.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
r = scene.render
log(f"saved {OUT} | engine {eng} | {r.resolution_x}x{r.resolution_y}@{r.resolution_percentage}% fps {r.fps} | frames {scene.frame_start}-{scene.frame_end} "
    f"| taa {scene.eevee.taa_render_samples} vol {scene.eevee.volumetric_samples} tile {scene.eevee.volumetric_tile_size} "
    f"| rt {scene.eevee.ray_tracing_options.resolution_scale} | mb {r.use_motion_blur} {r.motion_blur_shutter} | overwrite {r.use_overwrite} "
    f"placeholder {r.use_placeholder} | {r.filepath} | {scene.view_settings.view_transform} / {scene.view_settings.look} | objects {len(bpy.data.objects)}")
