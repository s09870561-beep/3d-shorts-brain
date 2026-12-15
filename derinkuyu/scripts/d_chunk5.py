"""CHUNK 5 (B18-B20, f1492-1812): narrow tunnel outline -> raider crawls through, one at a time, toward the defender under a
single lamp -> 8 km tunnel to the next city -> goat refuses to go down the carved steps while a villager pulls its rope.
Runs after d_chunk4.py (shared namespace)."""
import bpy, math, os, json
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- B18 "not narrow and low by mistake": outline the crouch-height tunnel
outline_rect("Outline_narrow", 6.0, 14.0, L2[0], L2[0] + 1.2, 1500, 1532, 1566, width=0.2)

# ---------------------------------------------------------------- B19 crawler + waiting raider + defender with spear
cr = bpy.data.objects["Raider_crawler"]; cr.animation_data_clear()
path(cr, [(1, 7.4, 0.8, L2[0], False), (1570, 7.4, 0.8, L2[0], False), (1574, 7.4, 0.8, L2[0], True), (1656, 13.4, 0.8, L2[0], True),
          (1700, 13.4, 0.8, L2[0], True), (1704, 13.4, 0.8, L2[0], False)])
cast("Raider_crawler", "raider", f1=1720, specials=((1572, 1704, "raider|crawl", 1, None, 1.6),),
     yaw={f: 0.0 for f in range(1570, 1721)})
wt = person("Raider_waiting", M_RAIDER)
path(wt, [(1, 4.6, 1.2, L2[0], False), (1566, 4.6, 1.2, L2[0], False), (1570, 4.6, 1.2, L2[0], True), (1700, 4.6, 1.2, L2[0], True),
          (1704, 4.6, 1.2, L2[0], False)])
cast("Raider_waiting", "raider", f1=1720, yaw={f: 0.0 for f in range(1, 1721)})
df = bpy.data.objects["Defender"]; df.animation_data_clear()
path(df, [(1, 15.7, 0.9, L2[0], False), (1560, 15.7, 0.9, L2[0], False), (1566, 15.7, 0.9, L2[0], True), (1700, 15.7, 0.9, L2[0], True),
          (1704, 15.7, 0.9, L2[0], False)])
_, df_rig = cast("Defender", "man", f1=1720, specials=((1566, 1704, "man|idle", 1, None, 1.0),), yaw={f: 180.0 for f in range(1, 1721)})
SPEAR = r"D:\3d shorts\assets\derinkuyu\props\prop_spear.blend"
if os.path.exists(SPEAR):
    sp_ = load_prop("PROP_spear", C_CAST)
    hand = next(b.name for b in df_rig.data.bones if b.name.split(":")[-1].rsplit("_", 1)[0] == "RightHand")
    attach(sp_, df_rig, hand, 1580, lambda hw: Matrix.Translation(hw.to_translation() + Vector((-0.12, -0.38, 0.32))))   # butt on the floor, in front of him
# strongest contrast of the video: dim the L2 room glow while the raider crawls; the defender's lamp does the work
for j in (0, 1):
    g = bpy.data.lights.get(f"Glow_L2_{j}")
    if g:
        for f, e in [(1560, 450), (1572, 40), (1700, 40), (1712, 450)]: g.energy = e; g.keyframe_insert("energy", frame=f)

# ---------------------------------------------------------------- B20 8 km tunnel to the next city (cutter digs -X from f1689)
outline_rect("Outline_8km", -60.0, -10.0, -13.6, -12.2, 1702, 1738, 1762, width=0.24)
stats = json.load(open(ROOT + r"\vo\stats.json"))
stats = [s_ for s_ in stats if s_["text"] != "8 KM"] + [{"text": "8 KM", "f0": 1721, "f1": 1760}]
json.dump(stats, open(ROOT + r"\vo\stats.json", "w"), indent=1)

# ---------------------------------------------------------------- B20 carved steps in the L1 -> L2 stair hole (cutaway geometry)
for i in range(6):
    st = box(f"Step_L1L2_{i}", -3.0 + 0.25 * i, -1.5, 0.02, 1.6, L2[1], L1[0] - 0.5 * (i + 1), M_TUFF_R)
step_top = lambda x: L1[0] - 0.5 * (int(max(0, min(5, (x + 3.0) / 0.25))) + 1)

# goat (Sketchfab, rigged, idle loops) planted at the top step edge, leaning back on "refuses" (f1775)
with bpy.data.libraries.load(r"D:\3d shorts\assets\derinkuyu\characters\animal_goat.blend", link=False) as (s_, d_):
    d_.objects = list(s_.objects); d_.actions = [a for a in s_.actions if a not in bpy.data.actions]
groot = None
for o in d_.objects:
    if o is None: continue
    C_CAST.objects.link(o)
    if o.parent is None and o.type == "EMPTY": groot = o
garm = next(o for o in d_.objects if o and o.type == "ARMATURE" and o.animation_data)
gidle = next(a for a in bpy.data.actions if a.name.startswith("DeformationSystem") and "IDLE_02" in a.name)
garm.animation_data.action = gidle
try: garm.animation_data.action_slot = gidle.slots[0]
except Exception: pass
gctl = bpy.data.objects.new("AN_goat", None); C_CAST.objects.link(gctl)
groot.parent = gctl; groot.location = (0, 0, 0)
GOAT_YAW = math.radians(90.0)                                 # rest faces -Y (camera) -> turn to face the stairs (+X)
for f, s_, lean in [(1, 0.0001, 0), (1750, 0.0001, 0), (1756, 1.0, 0), (1772, 1.0, 0), (1782, 1.0, -14), (1800, 1.0, -10),
                    (1812, 1.0, -12), (1834, 1.0, 0), (1840, 0.0001, 0)]:
    gctl.location = (-3.55, 0.8, L1[0]); gctl.scale = (s_,) * 3
    gctl.rotation_euler = (math.radians(-lean), 0, GOAT_YAW)        # lean back = pitch about its own side axis
    gctl.keyframe_insert("location", frame=f); gctl.keyframe_insert("scale", frame=f); gctl.keyframe_insert("rotation_euler", frame=f)
ease_all(gctl)
bpy.data.objects["Goat"].hide_render = True; bpy.data.objects["Goat"].hide_viewport = True

# villager on the second step pulling the rope (pull_rope clip), facing the goat (-X)
gp = person("Goat_puller", M_FAMILY)
path(gp, [(1, -2.35, 0.8, step_top(-2.35), False), (1746, -2.35, 0.8, step_top(-2.35), False),
          (1750, -2.35, 0.8, step_top(-2.35), True), (1834, -2.35, 0.8, step_top(-2.35), True), (1840, -2.35, 0.8, step_top(-2.35), False)])
cast("Goat_puller", "man", f1=1840, specials=((1750, 1834, "man|pull_rope", 1, None, 0.9),), yaw={f: 180.0 for f in range(1, 1841)})
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.016, depth=1.0)
gr = bpy.context.object; gr.name = "GoatRope"; link(gr, C_FX); gr.data.materials.append(M_ROPE)
a_, b_ = Vector((-2.55, 0.8, step_top(-2.35) + 1.0)), Vector((-3.2, 0.8, L1[0] + 0.62))
gr.location = (a_ + b_) / 2; gr.rotation_euler = (b_ - a_).to_track_quat("Z", "Y").to_euler(); gr.scale = (1, 1, (b_ - a_).length)
for f, s_ in [(1, 0.0001), (1755, 0.0001), (1756, 1.0), (1834, 1.0), (1835, 0.0001)]:
    gr.scale = (s_, s_, (b_ - a_).length * (1 if s_ > 0.5 else 0.0001)); gr.keyframe_insert("scale", frame=f)
for fc in fcurves(gr.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
# lamp inside the narrow tunnel so the crawl reads
lamp("Lamp_narrow", 12.4, L2[0] + 1.0, [(1, 0), (1566, 0), (1570, 25), (1700, 25), (1704, 0)], y=0.7)
# the level-1 crowd steps aside for the goat moment (hide those within reach of the stairs)
for o in [o for o in bpy.data.objects if o.name.startswith("CrowdP_")]:
    sc.frame_set(1760); w_ = o.matrix_world.translation
    if abs(w_.z - L1[0]) < 0.6 and -7.0 < w_.x < 1.5:
        s0 = o.scale.copy()
        for f, k_ in [(1738, 1.0), (1742, 0.0001), (1834, 0.0001), (1836, 1.0)]:
            o.scale = s0 * k_; o.keyframe_insert("scale", frame=f)
# crisp shutter on the two fast moves (L2 room -> tunnel, defender -> 8 km tunnel)
for fc in fcurves(sc.animation_data.action):
    if "motion_blur_shutter" in fc.data_path:
        for f, sh in [(1486, 0.5), (1490, 0.12), (1508, 0.12), (1512, 0.5), (1680, 0.5), (1684, 0.12), (1746, 0.12), (1750, 0.5)]:
            fc.keyframe_points.insert(f, sh).interpolation = "CONSTANT"
print("CHUNK 5: narrow outline, crawler + waiting raider + defender", "(spear)" if os.path.exists(SPEAR) else "(no spear yet)",
      "| 8 km outline + stat | steps + goat + puller + rope")
