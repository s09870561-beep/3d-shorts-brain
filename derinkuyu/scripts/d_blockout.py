"""Derinkuyu reel - BLOCKOUT (ANIMATION_PLAN.md v1.1). Re-runnable: wipes the scene and rebuilds.
Frame-locked to vo/VO_derinkuyu.wav (30 fps, f1-2088). Run inside Blender:
    exec(open(r"D:\\3d shorts\\derinkuyu\\scripts\\d_blockout.py").read())
"""
import bpy, math, json
from mathutils import Vector, Euler, Quaternion

ROOT = r"D:\3d shorts\derinkuyu"
FPS, F_END = 30, 2088
sc = bpy.context.scene

# ------------------------------------------------------------------ reset
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for coll in list(bpy.data.collections): bpy.data.collections.remove(coll)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves, bpy.data.actions):
    for d in list(blk):
        if d.users == 0: blk.remove(d)

# ------------------------------------------------------------------ scene settings
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F_END
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
try: sc.render.engine = "BLENDER_EEVEE"
except TypeError as e: print("engine:", e)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
try:
    sc.display_settings.display_device = "sRGB"
    sc.view_settings.view_transform = "AgX"
    looks = [i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items]
    sc.view_settings.look = next((l for l in looks if "Medium High" in l), "None")
except Exception as e: print("colour mgmt:", e)
sc.eevee.taa_render_samples = 32
try: sc.eevee.use_raytracing = True
except Exception: pass

def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
C_SET, C_CUT, C_CHR, C_LGT, C_FX = coll("SET"), coll("CUTTERS"), coll("CHARACTERS_standin"), coll("LIGHTS"), coll("FX")

def link(o, c):
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o)

def mat(name, rgb, rough=0.8, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1); return m

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

M_TUFF = mat("tuff_blockout", srgb("#C98A4E"), 0.9)
M_GRND = mat("ground_blockout", srgb("#B89A68"), 0.95)
M_CHIM = mat("chimney_blockout", srgb("#D8A878"), 0.9)
M_HOUSE = mat("house_old", srgb("#B07A52"), 0.9)
M_MODERN = mat("house_modern", srgb("#E6E1D8"), 0.6)
M_FAMILY = mat("family", srgb("#3D6FB6"), 0.6)
M_RAIDER = mat("raider", srgb("#B23A2E"), 0.6)
M_STONE = mat("stone_door", srgb("#9C8B78"), 0.85)
M_WATER = mat("water", srgb("#BFE3FF"), 0.05)
M_POISON = mat("poison", srgb("#7FBF3F"), 0.2)
M_ANIMAL = mat("animal", srgb("#EDE6DA"), 0.8)
M_FLAME = mat("flame", srgb("#FF9A3C"), 0.5, emit=8)
M_CUT = mat("cutter", (1, 0, 1), 1)

def ease_all(ob, kind="BEZIER"):
    ad = ob.animation_data
    if not ad or not ad.action: return
    try: curves = ad.action.fcurves
    except AttributeError:
        curves = [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in curves:
        for k in fc.keyframe_points:
            k.interpolation = kind; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"

def box(name, x0, x1, y0, y1, z0, z1, m, c=C_SET):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); link(o, c); return o

# ------------------------------------------------------------------ the tuff block (front face = cut plane y=0)
BLOCK = box("TuffBlock", -60, 60, 0, 60, -160, 0, M_TUFF)
mod = BLOCK.modifiers.new("Carve", "BOOLEAN"); mod.operation = "DIFFERENCE"
mod.operand_type = "COLLECTION"; mod.collection = C_CUT; mod.solver = "MANIFOLD"
# distant ground continuing behind the block top (slightly lower to avoid z-fighting)
box("GroundFar", -200, 200, 60, 400, -2, -0.02, M_GRND)

# ------------------------------------------------------------------ cutters (animated dig)
PASS_Y = (-1.0, 1.6)        # passages: 1.6 m deep into the rock
ROOM_Y = (-1.0, 6.0)        # rooms: 6 m deep
CUTTERS = []
def cutter(name, x0, x1, z0, z1, f0, f1, dig="+X", y=ROOM_Y, rot_y=0.0):
    """Box cutter that grows from its start face along `dig` between f0 and f1."""
    o = box("CUT_" + name, x0, x1, y[0], y[1], z0, z1, M_CUT, C_CUT)
    o.display_type = "WIRE"; o.hide_render = True
    ax = {"+X": 0, "-X": 0, "+Z": 2, "-Z": 2}[dig]
    # move origin to the start face
    start = Vector(o.location); half = (x1 - x0) / 2 if ax == 0 else (z1 - z0) / 2
    start[ax] += -half if dig[0] == "+" else half
    me = o.data
    for v in me.vertices: v.co = v.co + (Vector(o.location) - start)
    o.location = start
    if rot_y: o.rotation_euler = (0, math.radians(rot_y), 0)
    s_small = list(o.scale); s_small[ax] = 0.001
    if f0 > 1:
        o.scale = s_small; o.keyframe_insert("scale", frame=f0)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1)
        for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []):
            pass
        ease_all(o)
    CUTTERS.append((name, f0, f1)); return o

# Level Z ranges (floor, ceiling)
L1, L2, L3 = (-5.5, -2.5), (-14, -11), (-24, -20.5)
L4, L5, L6, L7, L8 = (-35, -31.5), (-47, -43.5), (-59, -55), (-72, -68.5), (-85, -81.5)

# B1 hook: entry ramp from the surface + first chamber
# entry ramp: sloped tunnel, floor from the surface (-13.5, 0) down to the chamber floor (-7.4, -5.5).
# Built in a slope-aligned local frame (local X = down the slope) so scaling X "digs" it from the top.
_A, _B = Vector((-13.5, 0.0, 0.0)), Vector((-7.4, 0.0, -5.5))
_L = (_B - _A).length; _ang = math.atan2(-(_B.z - _A.z), _B.x - _A.x)
bpy.ops.mesh.primitive_cube_add(size=1)
ramp = bpy.context.object; ramp.name = "CUT_entry_ramp"
for v in ramp.data.vertices:
    v.co = Vector((0.0 if v.co.x < 0 else _L + 0.6, PASS_Y[0] if v.co.y < 0 else PASS_Y[1], -0.4 if v.co.z < 0 else 2.4))
ramp.data.materials.append(M_CUT); link(ramp, C_CUT); ramp.display_type = "WIRE"; ramp.hide_render = True
ramp.location = _A; ramp.rotation_euler = (0, _ang, 0)
ramp.scale = (0.001, 1, 1); ramp.keyframe_insert("scale", frame=10)
ramp.scale = (1, 1, 1); ramp.keyframe_insert("scale", frame=45); ease_all(ramp)
CUTTERS.append(("entry_ramp", 10, 45))
cutter("hideout", -7.6, 0.0, *L1, 40, 92, "+X")
cutter("door_niche_L1", -8.2, -7.4, -5.5, -3.9, 175, 205, "+X", (1.6, 3.4))
# B7 more levels + stairs (dim voids at "level" f481)
cutter("L1_ext", 0.0, 8.0, *L1, 478, 500, "+X")
cutter("stair_L1_L2", -3.0, -1.5, L2[1], L1[0] + 0.01, 482, 500, "-Z", PASS_Y)
cutter("L2", -10.0, 6.0, *L2, 486, 512, "-X")
cutter("stair_L2_L3", 2.0, 3.5, L3[1], L2[0] + 0.01, 494, 512, "-Z", PASS_Y)
cutter("L3", -6.0, 10.0, *L3, 500, 528, "+X")
for i, (x, z) in enumerate([(-1.0, L2[0]), (2.0, L3[0])]):
    cutter(f"door_niche_L{i+2}", x - 0.4, x + 0.4, z, z + 1.6, 486 + 8 * i, 500 + 8 * i, "+X", (1.6, 3.4))
# B9 air shaft (L3 -> surface)
cutter("air_shaft", 4.0, 4.8, L3[1] - 0.01, 0.5, 680, 709, "+Z", PASS_Y)
# B11 "fifty of them": shafts pop in, staggered 2 frames
for i, (x, zb) in enumerate([(-9.5, L2[1]), (-5.5, L1[1]), (-0.8, L1[1]), (2.6, L1[1]), (6.8, L1[1]),
                             (-4.8, L3[1]), (8.8, L3[1]), (-8.6, L2[1]), (0.5, L2[1]), (5.4, L2[1])]):
    cutter(f"shaft_{i:02d}", x, x + 0.6, zb - 0.01, 0.5, 789 + 2 * i, 797 + 2 * i, "+Z", PASS_Y)
# B12 surface well (exists from start) ; B13 inside well
cutter("well_surface", 16.0, 17.2, -8.0, 0.5, 1, 1, "-Z", PASS_Y)
cutter("L3_to_well", 10.0, 17.2, -24.0, -22.0, 937, 975, "+X", PASS_Y)
cutter("well_deep", 16.0, 17.2, -27.0, -14.0, 977, 1000, "+Z", PASS_Y)
# B16 stables (top level, left)
cutter("stables", -19.0, -12.6, -6.0, -2.6, 1170, 1200, "-X")
# B17 deeper levels + stairs
for i, (name, (z0, z1), x0, x1, sx, f0) in enumerate([
        ("L4_kitchen", L4, -12, 6, -4.0, 1268), ("L5_wine", L5, -4, 12, 4.0, 1290), ("L6_chapel", L6, -8, 4, -6.0, 1312),
        ("L7", L7, -14, 2, 0.0, 1334), ("L8", L8, -6, 12, 6.0, 1356)]):
    above = [L3, L4, L5, L6, L7][i]
    cutter("stair_to_" + name, sx, sx + 1.5, z1, above[0] + 0.01, f0, f0 + 10, "-Z", PASS_Y)
    cutter(name, x0, x1, z0, z1, f0 + 6, f0 + 24, "+X" if i % 2 == 0 else "-X")
cutter("chapel_cross", -3.0, -1.0, L6[1] - 0.01, L6[1] + 1.6, 1330, 1340, "+Z")
cutter("narrow_tunnel", 6.0, 14.0, L2[0], L2[0] + 1.2, 1380, 1400, "+X", PASS_Y)
cutter("defender_room", 14.0, 18.0, *L2, 1395, 1410, "+X")
# B20 tunnel to the next city (runs off the left edge)
cutter("tunnel_8km", -60.0, -10.0, -13.6, -12.2, 1689, 1740, "-X", PASS_Y)
# B21 cellar of the modern house + the wall break
cutter("cellar_1963", 9.0, 13.0, *L1, 1890, 1905, "+X")
cutter("wall_break", 8.0, 9.0, -5.3, -3.0, 1941, 1947, "+X", PASS_Y)

# ------------------------------------------------------------------ props
def cyl(name, r, d, loc, rot, m, c=C_SET, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); link(o, c); return o

DOOR_R = 0.8
def stone_door(name, x, zfloor, f_roll, f_end, show_from):
    d = cyl(name, DOOR_R, 0.45, (x, 2.6, zfloor + DOOR_R), (0, math.radians(90), 0), M_STONE)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)   # wheel axis = world X; pivot stays at the wheel centre
    d.rotation_mode = "XYZ"
    d.scale = (0.001,) * 3; d.keyframe_insert("scale", frame=show_from - 1)
    d.scale = (1, 1, 1); d.keyframe_insert("scale", frame=show_from + 6)
    d.location.y = 2.6; d.rotation_euler.x = 0; d.keyframe_insert("location", frame=f_roll); d.keyframe_insert("rotation_euler", frame=f_roll)
    d.location.y = 0.8; d.rotation_euler.x = -(2.6 - 0.8) / DOOR_R; d.keyframe_insert("location", frame=f_end); d.keyframe_insert("rotation_euler", frame=f_end)
    ease_all(d); return d

stone_door("Door_L1", -7.8, L1[0], 221, 250, 205)      # carved f175-205, rolls on "rolls" (f221)
# B4: one person rolls it shut again (re-key: open at f300, shut by f360)
d1 = bpy.data.objects["Door_L1"]
d1.location.y = 2.6; d1.rotation_euler.x = 0; d1.keyframe_insert("location", frame=300); d1.keyframe_insert("rotation_euler", frame=300)
d1.location.y = 0.8; d1.rotation_euler.x = -(1.8) / DOOR_R; d1.keyframe_insert("location", frame=358); d1.keyframe_insert("rotation_euler", frame=358)
ease_all(d1)
stone_door("Door_L2", -1.0, L2[0], 520, 547, 500)
stone_door("Door_L3", 2.0, L3[0], 530, 555, 508)

# surface: fairy chimneys + old village + modern houses (time-lapse swap) + well ring
for i, (x, y, h) in enumerate([(-30, 25, 14), (-22, 40, 18), (24, 30, 15), (34, 45, 20), (-40, 55, 12), (8, 50, 16), (45, 22, 11)]):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=h * 0.28, radius2=h * 0.05, depth=h, location=(x, y, h / 2))
    o = bpy.context.object; o.name = f"FairyChimney_{i}"; o.data.materials.append(M_CHIM); link(o, C_SET)
OLD, NEW = [], []
for i, (x, y) in enumerate([(-4, 8), (2, 12), (9, 7), (11, 3), (-8, 14), (20, 10)]):
    OLD.append(box(f"HouseOld_{i}", x - 2, x + 2, y - 2, y + 2, 0, 3, M_HOUSE))
    NEW.append(box(f"HouseNew_{i}", x - 2.5, x + 2.5, y - 2.5, y + 2.5, 0, 5, M_MODERN))
for i, (o, n) in enumerate(zip(OLD, NEW)):
    f = 1872 + 5 * i
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f); o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=f + 6)
    n.scale = (0.001,) * 3; n.keyframe_insert("scale", frame=f + 4); n.scale = (1, 1, 1); n.keyframe_insert("scale", frame=f + 12)
    ease_all(o); ease_all(n)
cyl("WellRing", 0.9, 0.8, (16.6, 1.2, 0.4), (0, 0, 0), M_STONE)

# water in the deep well (rises B13) + poison in the surface well (B12)
water = box("Water_deep", 16.0, 17.2, 0.0, 1.6, -27.0, -26.9, M_WATER, C_FX)
water.location.z = 0; water.keyframe_insert("location", frame=998)
water.location.z = 2.5; water.keyframe_insert("location", frame=1045); ease_all(water)
poison = box("Poison_surface", 16.0, 17.2, 0.0, 1.6, -8.0, -7.9, M_POISON, C_FX)
poison.scale = (1, 1, 0.001); poison.keyframe_insert("scale", frame=889)
poison.scale = (1, 1, 1); poison.location.z = 0; poison.keyframe_insert("scale", frame=920)
pz = poison.location.z; poison.keyframe_insert("location", frame=889); poison.location.z = 1.2; poison.keyframe_insert("location", frame=920); ease_all(poison)

# ------------------------------------------------------------------ character stand-ins (capsules; real rigs replace them)
def person(name, m, h=1.75, lying=False):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.22, depth=h - 0.35, location=(0, 0, (h - 0.35) / 2))
    body = bpy.context.object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(0, 0, h - 0.17), segments=16, ring_count=8)
    head = bpy.context.object
    for o in (body, head): o.select_set(True)
    bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
    o = bpy.context.object; o.name = name; o.data.materials.clear(); o.data.materials.append(m); link(o, C_CHR)
    if lying: o.rotation_euler = (0, math.radians(80), 0)
    return o

def path(o, keys):
    """keys: (frame, x, y, z[, visible])"""
    for k in keys:
        f, x, y, z = k[:4]
        o.location = (x, y, z); o.keyframe_insert("location", frame=f)
        if len(k) > 4:
            o.scale = (1, 1, 1) if k[4] else (0.001,) * 3; o.keyframe_insert("scale", frame=f)
    ease_all(o)

# family: surface near ramp -> down the ramp -> into the hideout -> back into the dark
for i in range(3):
    p = person(f"Family_{i}", M_FAMILY, 1.75 if i < 2 else 1.2)
    path(p, [(1, -13.5 - i * 0.9, 0.8, 0), (40, -12.5 - i * 0.6, 0.8, 0), (90, -6.5 + i * 0.9, 0.8, L1[0]),
             (150, -2.0 + i * 1.1, 1.5, L1[0]), (1834, -2.0 + i * 1.1, 1.5, L1[0], True), (1840, -2.0 + i * 1.1, 1.5, L1[0], False)])
# raiders: on the ridge -> walk down the ramp -> stopped at the door
for i in range(3):
    r = person(f"Raider_{i}", M_RAIDER)
    path(r, [(1, -17 - i, 6, 0, False), (60, -17 - i, 6, 0, True), (120, -14 - i, 1.5, 0), (157, -10.5 - i * 0.8, 0.8, -2.6),
             (250, -9.0 - i * 0.8, 0.8, L1[0]), (470, -9.0 - i * 0.8, 0.8, L1[0], True), (476, -9.0 - i * 0.8, 0.8, L1[0], False)])
pusher = person("Villager_pusher", M_FAMILY)
path(pusher, [(1, -5.5, 1.2, L1[0], False), (284, -5.5, 1.2, L1[0], False), (290, -5.5, 1.2, L1[0], True),
              (320, -7.0, 1.2, L1[0]), (360, -7.0, 1.0, L1[0]), (470, -7.0, 1.0, L1[0], True), (476, -7.0, 1.0, L1[0], False)])
# B12 poisoner on the surface; B15/16 animals
poisoner = person("Raider_poisoner", M_RAIDER)
path(poisoner, [(860, 18.6, 1.0, 0, False), (866, 18.6, 1.0, 0, True), (940, 18.6, 1.0, 0, True), (946, 18.6, 1.0, 0, False)])
for i in range(3):
    a = box(f"Animal_{i}", -0.45, 0.45, -0.2, 0.2, 0, 0.9 if i < 2 else 1.3, M_ANIMAL, C_CHR)
    path(a, [(1090, -12 - i * 1.3, 2.0, 0, False), (1096, -12 - i * 1.3, 2.0, 0, True), (1190, -12.5 - i * 0.8, 0.8, 0),
             (1239, -15.5 - i * 1.0, 1.5, L1[0])])
leader = person("Villager_leader", M_FAMILY)
path(leader, [(1, -11.0, 0.8, 0, False), (1094, -11.0, 0.8, 0, False), (1100, -11.0, 0.8, 0, True),
              (1180, -11.0, 0.8, 0), (1235, -14.0, 1.2, L1[0], True)])
# B17 crowd: little people pop into every room on "twenty thousand" (f1433)
import random; random.seed(7)
rooms = [(L1, -7, 7), (L2, -9, 5), (L3, -5, 9), (L4, -11, 5), (L5, -3, 11), (L6, -7, 3), (L7, -13, 1), (L8, -5, 11)]
for i in range(56):
    (zf, _), xa, xb = rooms[i % len(rooms)]
    p = person(f"Crowd_{i:02d}", M_FAMILY if i % 3 else M_HOUSE, 1.6)
    x = random.uniform(xa, xb); y = random.uniform(1.0, 4.5); f = 1428 + (i % 14)
    fl = 1834 + (i % 8) * 5          # "Then everyone leaves" (f1835): rooms empty level by level with the lamps
    path(p, [(f - 1, x, y, zf, False), (f + 4, x, y, zf, True), (fl, x, y, zf, True), (fl + 5, x, y, zf, False)])
# B19 crawling raider + defender ; B20 goat ; B21 modern man
crawler = person("Raider_crawler", M_RAIDER, lying=True)
path(crawler, [(1570, 6.0, 0.8, L2[0] + 0.25, False), (1574, 6.2, 0.8, L2[0] + 0.25, True), (1650, 12.6, 0.8, L2[0] + 0.25, True)])
defender = person("Defender", M_FAMILY)
path(defender, [(1560, 16.0, 1.2, L2[0], False), (1566, 16.0, 1.2, L2[0], True)])
goat = box("Goat", -0.4, 0.4, -0.18, 0.18, 0, 0.8, M_ANIMAL, C_CHR)
path(goat, [(1750, -2.6, 0.8, L1[0], False), (1756, -2.6, 0.8, L1[0], True)])
man = person("ModernMan", M_MODERN)
path(man, [(1900, 11.5, 1.2, L1[0], False), (1906, 11.5, 1.2, L1[0], True), (1925, 9.8, 1.0, L1[0], True)])

# ------------------------------------------------------------------ lights
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.energy = 4.0; sun_d.angle = math.radians(1.5); sun_d.color = (1.0, 0.93, 0.84)
sun = bpy.data.objects.new("Sun", sun_d); C_LGT.objects.link(sun)
sun.rotation_euler = Euler((math.radians(40), 0, math.radians(-25)))   # elevation 50 deg, from front-left
# golden hour at the end
sun.keyframe_insert("rotation_euler", frame=1960); sun.rotation_euler.x = math.radians(72); sun.keyframe_insert("rotation_euler", frame=2040)
sun_d.keyframe_insert("energy", frame=1860); sun_d.color = (1.0, 0.93, 0.84); sun_d.keyframe_insert("color", frame=1960)
sun_d.color = (1.0, 0.72, 0.45); sun_d.keyframe_insert("color", frame=2040)
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (*srgb("#8DB8E0"), 1); bg.inputs[1].default_value = 0.8
# time-lapse: sky strobes day/night x3 (f1869-1905), then dusk
for f, s in [(1868, 0.8), (1874, 0.05), (1880, 0.8), (1886, 0.05), (1892, 0.8), (1898, 0.05), (1905, 0.8), (1975, 0.8), (2040, 0.35)]:
    bg.inputs[1].default_value = s; bg.inputs[1].keyframe_insert("default_value", frame=f)
bg.inputs[0].default_value = (*srgb("#8DB8E0"), 1); bg.inputs[0].keyframe_insert("default_value", frame=1975)
bg.inputs[0].default_value = (*srgb("#2B3A55"), 1); bg.inputs[0].keyframe_insert("default_value", frame=2040)

LAMPS = []
def lamp(name, x, z, schedule, y=1.0):
    """schedule: list of (frame, energy_W)"""
    ld = bpy.data.lights.new(name, "POINT"); ld.color = (1.0, 0.62, 0.32); ld.shadow_soft_size = 0.05
    o = bpy.data.objects.new(name, ld); o.location = (x, y, z); C_LGT.objects.link(o)
    fl = cyl(name + "_flame", 0.06, 0.16, (x, y, z - 0.05), (0, 0, 0), M_FLAME, C_FX, 8)
    for f, e in schedule:
        ld.energy = e; ld.keyframe_insert("energy", frame=f)
        fl.scale = (1, 1, 1) if e > 0 else (0.001,) * 3; fl.keyframe_insert("scale", frame=f)
    LAMPS.append(o); return o

# deep levels go dark when "the air runs out" (f603-641), relight one by one after the shaft (f730-755),
# go out level by level when everyone leaves (f1840-1880), all on for "Congratulations" (f1980-2020)
def sched(on_f, k, extra_die=True):
    s = [(1, 0), (on_f, 0), (on_f + 4, 30)]
    if extra_die and on_f < 640: s += [(603, 30), (641, 4), (645, 0), (730 + 4 * k, 0), (736 + 4 * k, 30)]
    s += [(1840 + 5 * k, 30), (1846 + 5 * k, 0), (1980 + 4 * k, 0), (1986 + 4 * k, 30)]
    return s
lamp_spots = [(-4.0, L1[0] + 2.2, 150), (4.0, L1[0] + 2.2, 500), (-6.0, L2[0] + 2.2, 512), (2.0, L2[0] + 2.2, 512),
              (-2.0, L3[0] + 2.2, 528), (6.0, L3[0] + 2.2, 528), (-15.5, -3.4, 1200), (-6.0, L4[0] + 2.2, 1292),
              (4.0, L5[0] + 2.2, 1314), (-2.0, L6[0] + 2.4, 1336), (-8.0, L7[0] + 2.2, 1358), (3.0, L8[0] + 2.2, 1380),
              (16.0, L2[0] + 2.2, 1566)]
for k, (x, z, on_f) in enumerate(lamp_spots): lamp(f"Lamp_{k:02d}", x, z, sched(on_f, k))
# daylight beam down the new air shaft (B9)
beam_d = bpy.data.lights.new("ShaftBeam", "SPOT"); beam_d.spot_size = math.radians(12); beam_d.color = (1, 0.95, 0.88)
beam = bpy.data.objects.new("ShaftBeam", beam_d); beam.location = (4.4, 0.8, 2.0); C_LGT.objects.link(beam)
for f, e in [(1, 0), (707, 0), (712, 4000), (860, 4000), (870, 0)]:
    beam_d.energy = e; beam_d.keyframe_insert("energy", frame=f)
# daylight through the broken wall (B21)
brk_d = bpy.data.lights.new("WallBreakLight", "AREA"); brk_d.size = 2; brk_d.color = (1, 0.95, 0.88)
brk = bpy.data.objects.new("WallBreakLight", brk_d); brk.location = (11.5, 1.0, -3.6); brk.rotation_euler = (0, math.radians(-90), 0)
C_LGT.objects.link(brk)
for f, e in [(1, 0), (1942, 0), (1948, 600), (1975, 600), (1985, 0)]:
    brk_d.energy = e; brk_d.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ camera (look-at target T on the face, framing height H)
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 28; cam_d.sensor_fit = "AUTO"; cam_d.sensor_width = 36
cam_d.clip_start = 0.05; cam_d.clip_end = 1500
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 8.0
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.rotation_mode = "XYZ"
focus = bpy.data.objects.new("CamFocus", None); sc.collection.objects.link(focus); cam_d.dof.focus_object = focus
TANH = math.tan(math.atan(18 / 28))          # half vertical fov (portrait, 28 mm on 36 mm)
_prev_eul = [None]
def cam_key(f, tx, tz, H, yaw=0.0, pitch=6.0, roll=0.0, ty=0.0, fstop=None, pos=None):
    T = Vector((tx, ty, tz))
    if pos is None:
        d = (H / 2) / TANH
        dirv = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                       -math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)),
                       math.sin(math.radians(pitch))))
        P = T + dirv * d
    else:
        P = Vector(pos)
    q = (T - P).to_track_quat("-Z", "Y")
    q = q @ Quaternion((0, 0, 1), math.radians(roll))
    e = q.to_euler("XYZ", _prev_eul[0]) if _prev_eul[0] else q.to_euler("XYZ")
    _prev_eul[0] = e
    cam.location = P; cam.rotation_euler = e
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    focus.location = T; focus.keyframe_insert("location", frame=f)
    if fstop: cam_d.dof.aperture_fstop = fstop; cam_d.dof.keyframe_insert("aperture_fstop", frame=f)

K = cam_key
# B1 hook: frame 1 already moving; push-in then down into the chamber (combined, not a plain tilt)
K(1, -9.0, -1.0, 17, yaw=-6, pitch=9, fstop=8)
K(60, -8.0, -2.6, 13.5, yaw=-3, pitch=8, roll=1)
K(102, -5.5, -4.2, 11.0, yaw=0, pitch=10, roll=2)
# B2 truck with the raiders coming down the ramp (lead 6 f)
K(150, -9.5, -3.2, 10.5, yaw=4, pitch=8, roll=-2)
# B3 push toward the door (starts 12 f before "So")
K(214, -7.7, -4.5, 6.6, yaw=50, pitch=6, roll=0, fstop=4)     # side-on from inside: see the wheel's face
K(253, -7.6, -4.6, 6.0, yaw=55, pitch=6)
# B4 orbit around the door, then hold
K(300, -6.5, -4.4, 9.2, yaw=32, pitch=7, roll=2)      # ease back: ghost horse beside the door for scale
K(330, -7.4, -4.5, 6.6, yaw=38, pitch=7, roll=3)
K(366, -7.4, -4.5, 6.5, yaw=36, pitch=7, roll=3)
# B5 truck to the outside (the raider who can't move it)
K(421, -8.6, -4.4, 6.6, yaw=-50, pitch=6, roll=0)      # outside view: the raider can't move it
# B6 push in on the door, hold
K(445, -8.0, -4.7, 5.0, yaw=-52, pitch=5)                # see the disc face for the outline
K(465, -8.0, -4.7, 4.9, yaw=-53, pitch=5)
# B7 fast pull-out to show the levels below, then down with roll (lead 12 f)
K(530, -2.0, -11.5, 27, yaw=0, pitch=6, roll=4, fstop=8)
K(560, 0.0, -14.5, 25, yaw=3, pitch=5, roll=4)
# B8 PASS-THROUGH: fly into the rock face, through the solid between L2 and L3, out inside L3
K(588, 0.0, -17.5, 6, pos=(0.0, -2.0, -17.5), roll=2)
K(600, 0.0, -17.6, 6, ty=12, pos=(0.0, 0.8, -17.6))                    # inside the rock (dark)
K(614, 0.0, -22.5, 6, pos=(0.0, -3.4, -22.1))                         # out of the rock, in front of L3 (cutaway view)
K(654, 0.0, -22.5, 6, pos=(0.0, -2.6, -22.1))                         # slow push toward the lamps
# B9 pull back out of the face while rising with the shaft cut (pull + vertical, not a plain tilt)
K(690, 4.4, -16.0, 22, yaw=0, pitch=5, roll=-3)
K(720, 4.4, -10.0, 24, yaw=2, pitch=6, roll=0)
# B10 hold then gentle pull
K(740, 4.4, -10.0, 24, yaw=2, pitch=6)
K(755, 4.0, -10.0, 25.5, yaw=2, pitch=6)
# B11 pull wide for the fifty shafts, hold
K(830, 0.0, -10.0, 36, yaw=0, pitch=6)
K(860, 0.0, -10.0, 35.5, yaw=0, pitch=6)
# B12 rise to the surface well + push (lead 12 f)
K(885, 16.0, -1.5, 13, yaw=-12, pitch=12, roll=2)
K(918, 16.6, -2.5, 9.5, yaw=-10, pitch=16)
# B13 DIVE: into the surface well shaft, straight down through the rock, out at the deep well
K(940, 15.4, -6.0, 6, pos=(13.6, -5.2, -1.0), roll=4)        # dive in front of the face: poisoned well
K(962, 15.4, -14.0, 6, ty=0.8, pos=(13.6, -5.2, -9.0), roll=6)          # the solid rock between the wells
K(978, 15.6, -23.0, 6, ty=0.8, pos=(14.2, -5.0, -17.5), roll=3)         # arriving at the new deep well
K(996, 16.6, -22.0, 10, yaw=-6, pitch=4, roll=0, fstop=4)                 # ease out at the deep well
K(1045, 16.4, -22.0, 9.0, yaw=-6, pitch=4)
# B14 pull so both wells are in frame
K(1096, 15.0, -15.0, 27, yaw=-4, pitch=6, fstop=8)
# B15 up to the animals at the surface + hold
K(1118, -29.4, 0.2, 10.5, yaw=-10, pitch=24, roll=2, ty=2.0)     # eased transfer from the wells (crisp: low shutter)
K(1135, -29.4, 0.2, 10.0, yaw=-8, pitch=24, roll=3, ty=2.0)
K(1150, -29.6, 0.4, 9.4, yaw=-10, pitch=24, roll=3, ty=2.4)
K(1176, -30.4, 0.8, 8.2, yaw=-14, pitch=22, roll=2, ty=3.6)      # 7) push toward the raider eyeing the animals
K(1205, -25.0, -1.4, 11, yaw=2, pitch=14, roll=1, ty=1.5)     # follow them down the ramp
K(1250, -17.6, -4.6, 10, yaw=8, pitch=6, roll=0)       # into the stables
K(1266, -17.0, -5.0, 11.5, yaw=6, pitch=6, roll=0)     # brief settle
K(1296, -4.0, -31.5, 17, yaw=6, pitch=6, roll=-2)      # 2) push-in: KITCHEN (word f1309)
K(1316, -3.6, -32.2, 15.5, yaw=4, pitch=6, roll=-2)
K(1334, 3.6, -44.0, 16, yaw=-3, pitch=6, roll=0)       # WINE PRESS (word f1330)
K(1348, 3.8, -44.4, 15, yaw=-4, pitch=6, roll=0)
K(1362, -2.0, -56.0, 16, yaw=4, pitch=6, roll=1)       # CHAPEL (word f1357)
K(1374, -2.0, -56.4, 15, yaw=4, pitch=6, roll=1)
K(1402, 0.0, -46.0, 106, yaw=0, pitch=5, roll=0)       # pull out: the whole 85 m city (word f1395)
K(1422, 0.0, -46.0, 104, yaw=0, pitch=5, roll=0)
K(1446, -2.0, -12.6, 15, yaw=2, pitch=6, roll=-2)      # 1) "twenty thousand" (f1433): into a packed, glowing L2 room
K(1481, -1.8, -12.6, 14, yaw=2, pitch=6, roll=-2)
# B18 push into the narrow tunnel (lead 12 f)
K(1506, 9.8, -13.0, 11, yaw=6, pitch=4, roll=1, fstop=5.6)     # frame the whole narrow tunnel as its outline draws
K(1569, 9.0, -13.2, 8, yaw=8, pitch=4, roll=2, fstop=4)
# B19 low glide at raider eye level, hold on the defender
K(1645, 13.6, -13.1, 6.4, yaw=4, pitch=2, roll=0, fstop=4)
K(1676, 14.4, -12.9, 7.2, yaw=2, pitch=2)          # crawler and defender both in frame
# B20 pull out + move left with the 8 km tunnel, then quick push to the goat
K(1740, -12.0, -12.5, 30, yaw=-4, pitch=5, roll=4, fstop=8)
K(1775, -2.9, -5.2, 4.4, yaw=10, pitch=6, roll=0, fstop=3.5)
K(1812, -2.9, -5.2, 4.2, yaw=10, pitch=6)
# B21 pull out as the lamps go out, then push toward the cellar wall
K(1865, 0.0, -20.0, 42, yaw=0, pitch=6, fstop=8)
K(1905, 4.0, -6.0, 18, yaw=0, pitch=6, roll=-2)
K(1916, 10.0, -4.0, 8.0, yaw=-8, pitch=5)                # the 1963 man in his bulb-lit cellar
K(1941, 8.6, -4.2, 9.5, yaw=-4, pitch=5)
K(1944, 8.7, -4.0, 9.3, yaw=-4, pitch=5, roll=1.5)      # small shake on the wall break
K(1947, 8.5, -4.3, 9.3, yaw=-4, pitch=5, roll=-1.0)
K(1964, 8.6, -4.2, 9.0, yaw=-4, pitch=5)
# B22 big pull-out (starts 6 f before "Congratulations") then ease into the hold
K(2040, 0.0, -40.0, 106, yaw=0, pitch=6, roll=-2, fstop=8)
K(2088, 0.0, -40.0, 104, yaw=0, pitch=6, roll=0)
ease_all(cam); ease_all(focus)

# ------------------------------------------------------------------ HOOK v2 (f1-157)
exec(open(ROOT + r"\scripts\d_hook.py").read())
# ------------------------------------------------------------------ LOOK v1 (materials, HDRI, fairy chimneys)
exec(open(ROOT + r"\scripts\d_look.py").read())
# ------------------------------------------------------------------ CAST (rigged characters replace the capsules)
exec(open(ROOT + r"\scripts\d_chars.py").read())
# ------------------------------------------------------------------ CHUNK 1 (B3-B7): stone door look, ghost horse, outline
exec(open(ROOT + r"\scripts\d_chunk1.py").read())
# ------------------------------------------------------------------ CHUNK 2 (B8-B11): lamps, darkness, air shaft
exec(open(ROOT + r"\scripts\d_chunk2.py").read())
# ------------------------------------------------------------------ CHUNK 3 (B12-B14): poisoned well, well from inside
exec(open(ROOT + r"\scripts\d_chunk3.py").read())
# ------------------------------------------------------------------ CHUNK 4 (B15-B17): stables, levels, 85 m, crowd
exec(open(ROOT + r"\scripts\d_chunk4.py").read())
# ------------------------------------------------------------------ CHUNK 5 (B18-B20): narrow tunnel, crawl, 8 km, goat
exec(open(ROOT + r"\scripts\d_chunk5.py").read())
# ------------------------------------------------------------------ CHUNK 6 (B21-B22): forgotten, 1963 wall break, finale
exec(open(ROOT + r"\scripts\d_chunk6.py").read())

# ------------------------------------------------------------------ VO + beat markers
se = sc.sequence_editor_create()
for s in list(se.strips): se.strips.remove(s)
se.strips.new_sound("VO", ROOT + r"\vo\VO_derinkuyu.wav", channel=1, frame_start=1)
sc.timeline_markers.clear()
for name, f in [("B1", 1), ("B2", 104), ("B3", 163), ("B4", 258), ("B5", 368), ("B6", 425), ("B7", 474), ("B8", 574),
                ("B9", 658), ("B10", 725), ("B11", 765), ("B12", 864), ("B13", 922), ("B14", 1051), ("B15", 1099),
                ("B16", 1156), ("B17", 1246), ("B18", 1492), ("B19", 1574), ("B20", 1681), ("B21", 1820), ("B22", 1980)]:
    sc.timeline_markers.new(name, frame=f)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + r"\derinkuyu.blend")
print("BUILT: objects", len(bpy.data.objects), "| cutters", len(CUTTERS), "| lamps", len(LAMPS), "| saved", bpy.data.filepath)
