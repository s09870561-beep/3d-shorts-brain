"""CHUNK 6 (B21-B22, f1820-2088): everyone leaves (lamps out level by level) -> forgotten (time-lapse, village -> modern
houses) -> 1963: a man in his cellar swings a pickaxe, the wall breaks, daylight pours into the dark tunnel ->
"Congratulations": lamps relight level by level, the city comes alive again, golden-hour pull-out. Runs after d_chunk5.py."""
import bpy, math, random
from mathutils import Vector, Matrix
random.seed(66)

# ---------------------------------------------------------------- the 1963 man (realistic "Peter"), cellar of a modern house
mm = bpy.data.objects["ModernMan"]; mm.animation_data_clear()
path(mm, [(1, 11.6, 1.4, L1[0], False), (1898, 11.6, 1.4, L1[0], False), (1902, 11.6, 1.4, L1[0], True), (1914, 10.1, 1.2, L1[0], True),
          (2088, 10.1, 1.2, L1[0], True)])
_, mm_rig = cast("ModernMan", "modern", f1=2088,
                 specials=((1915, 1932, "modern|hammer", 1, None, 1.0), (1933, 1950, "modern|hammer", 1, None, 1.0),
                           (1951, 2088, "modern|breathing_idle", 1, None, 1.0)),
                 yaw={f: 180.0 for f in range(1914, 2089)})
with bpy.data.libraries.load(r"D:\3d shorts\assets\derinkuyu\props\prop_pickaxe.blend", link=False) as (s_, d_):
    d_.objects = [n for n in s_.objects if n.startswith("PROP_pickaxe")][:1]
pk2 = d_.objects[0]; pk2.name = "PROP_pickaxe_1963"; C_CAST.objects.link(pk2)
hand = next(b.name for b in mm_rig.data.bones if b.name.split(":")[-1].rsplit("_", 1)[0] == "RightHand")
attach(pk2, mm_rig, hand, 1914, pick_place)
for f, s_ in [(1, 0.0001), (1901, 0.0001), (1902, 1.0)]:
    pk2.scale = (s_,) * 3; pk2.keyframe_insert("scale", frame=f)
# a bare bulb in the cellar (warm white, 1960s) so he reads in the dark
bl = bpy.data.lights.new("Cellar_bulb", "POINT"); bl.color = (1.0, 0.85, 0.65); bl.shadow_soft_size = 0.05
blo = bpy.data.objects.new("Cellar_bulb", bl); blo.location = (11.2, 1.6, L1[1] - 0.3); C_LGT.objects.link(blo)
for f, e in [(1, 0), (1900, 0), (1904, 120), (2088, 120)]: bl.energy = e; bl.keyframe_insert("energy", frame=f)
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.06, location=(11.2, 1.6, L1[1] - 0.3))
bb = bpy.context.object; bb.name = "Cellar_bulb_glass"; link(bb, C_FX); bb.data.materials.append(mat("bulb", srgb("#FFE2B0"), 0.2, emit=12))
for f, s_ in [(1, 0.0001), (1900, 0.0001), (1904, 1.0)]: bb.scale = (s_,) * 3; bb.keyframe_insert("scale", frame=f)

# ---------------------------------------------------------------- the wall breaks (pickaxe impacts f1928 + f1944): chunks, dust, daylight
burst("Wall_hit1", (8.9, 0.9, L1[0] + 1.2), 1928, 40, M_TUFF, 0.07, 2.5, life=20)
em = burst("Wall_break_chunks", (8.6, 0.9, L1[0] + 1.3), 1943, 90, M_TUFF, 0.16, 5.0, life=40)
em.particle_systems[0].settings.normal_factor = 5.0
for k in range(6):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(8.0 - k * 0.5, 0.9, L1[0] + 1.0 + (k % 3) * 0.5))
    pf = bpy.context.object; pf.name = f"WallDust_{k}"; pf.data.materials.append(M_DUST); link(pf, C_FX)
    f0 = 1943 + k
    for f, s_, dx in [(1, 0.01, 0), (f0, 0.01, 0), (f0 + 10, 1.0, -0.8), (f0 + 40, 1.6, -1.8), (f0 + 70, 0.01, -2.4)]:
        pf.scale = (s_,) * 3; pf.location.x = 8.0 - k * 0.5 + dx; pf.keyframe_insert("scale", frame=f); pf.keyframe_insert("location", frame=f)
    ease_all(pf)
# daylight beam through the hole (volume) on top of the existing WallBreakLight
M_BEAM2 = dust_mat("wall_beam_haze", "#FFF0D8", 0.06)
bv = box("WallBeamVolume", 2.0, 8.6, 0.2, 1.5, L1[0] + 0.4, L1[0] + 2.4, M_BEAM2, C_FX)
for f, s_ in [(1, 0.0001), (1942, 0.0001), (1948, 1.0), (1978, 1.0), (1990, 0.0001)]:
    bv.scale = (s_, 1, 1); bv.keyframe_insert("scale", frame=f)

# ---------------------------------------------------------------- "Congratulations": the city comes alive again (f1984+)
for o in [o for o in bpy.data.objects if o.name.startswith("Crowd_") and o.animation_data]:
    i = int(o.name.split("_")[1]); f_back = 1986 + (i % 8) * 3
    for fc in fcurves(o.animation_data.action):
        if fc.data_path == "scale":
            fc.keyframe_points.insert(f_back - 1, 0.001).interpolation = "CONSTANT"
            fc.keyframe_points.insert(f_back + 4, 1.0).interpolation = "CONSTANT"
for o in [o for o in bpy.data.objects if o.name.startswith("CrowdL2_")]:
    for fc in fcurves(o.animation_data.action):
        if fc.data_path == "scale":
            v = max(k.co[1] for k in fc.keyframe_points)
            fc.keyframe_points.insert(1992, 0.0001); fc.keyframe_points.insert(1997, v)
# the family returns to the hideout chamber for the final shot
for n in ("Family_0", "Family_1", "Family_2"):
    cap = bpy.data.objects[n]
    for fc in fcurves(cap.animation_data.action):
        if fc.data_path == "scale":
            fc.keyframe_points.insert(1984, 0.001).interpolation = "CONSTANT"; fc.keyframe_points.insert(1988, 1.0).interpolation = "CONSTANT"
# modern houses: local stone (Cappadocian), lower + varied, with dark glass windows on the camera side
M_GLASS = mat("window_glass", srgb("#1E2A33"), 0.05)
for i, o in enumerate([o for o in bpy.data.objects if o.name.startswith("HouseNew_")]):
    o.data.materials.clear(); o.data.materials.append(M_CHIM_R)
    h = (3.2, 3.8, 3.0, 4.2, 3.4, 3.6)[i % 6]
    for v in o.data.vertices:
        if v.co.z > 0.1: v.co.z = h
    bmn = min(v.co.y for v in o.data.vertices); xs = [v.co.x for v in o.data.vertices]; xc = (min(xs) + max(xs)) / 2
    for j, dx in enumerate((-1.1, 0.9)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(xc + dx, bmn - 0.02, h * 0.55))
        w = bpy.context.object; w.name = f"{o.name}_win{j}"; w.scale = (0.7, 0.06, 0.8); link(w, C_SET); w.data.materials.append(M_GLASS)
        w.parent = o; w.matrix_parent_inverse = o.matrix_world.inverted()
    lt = bpy.data.objects.new(f"{o.name}_lamp", bpy.data.lights.new(f"{o.name}_lamp", "POINT")); lt.data.color = (1, 0.8, 0.55)
    lt.location = (xc, bmn + 1.2, h * 0.5); C_LGT.objects.link(lt)
    for f, e in [(1, 0), (1900, 0), (1910, 60), (2088, 60)]: lt.data.energy = e; lt.data.keyframe_insert("energy", frame=f)
# crisp shutter on the final rise
for fc in fcurves(sc.animation_data.action):
    if "motion_blur_shutter" in fc.data_path:
        for f, sh in [(1816, 0.5), (1820, 0.12), (1912, 0.12), (1916, 0.5), (1958, 0.5), (1962, 0.12), (2044, 0.12), (2048, 0.5)]:
            fc.keyframe_points.insert(f, sh).interpolation = "CONSTANT"
# cleanup: unnamed helper spheres left at the origin by primitive ops (no material) -> remove
for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(("Icosphere", "Sphere", "Cube", "Cylinder", "Cone"))
          and not any(m for m in o.data.materials) and o.parent is None]:
    print("removed stray", o.name); bpy.data.objects.remove(o, do_unlink=True)
print("CHUNK 6: 1963 man + pickaxe + bulb, wall break chunks/dust/beam, city comes alive for the finale")
