"""Backyard Fallout Shelter - BLOCKOUT (ANIMATION_PLAN.md v1.1). Re-runnable: wipes the scene and rebuilds.
Frame-locked to vo/bunker_vo_LOCKED.wav (30 fps, f1-2133).
Background:  blender -b --factory-startup --python b_blockout.py
Coordinates: cut face is the plane Y=0 (camera on -Y side), lawn surface Z=0, metres.
"""
import bpy, math
from mathutils import Vector, Euler, Quaternion

ROOT = r"D:\3d shorts\bunker"
FPS, F_END = 30, 2133
sc = bpy.context.scene

# ------------------------------------------------------------------ reset
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.curves,
            bpy.data.actions, bpy.data.particles):
    for d in list(blk):
        if d.users == 0: blk.remove(d)

sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F_END
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
try: sc.render.engine = "BLENDER_EEVEE"
except TypeError as e: print("engine:", e)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
try:
    sc.view_settings.view_transform = "AgX"
    looks = [i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items]
    sc.view_settings.look = next((l for l in looks if "Medium High" in l), "None")
except Exception as e: print("colour mgmt:", e)

def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c
C_SET, C_CUT, C_CHR, C_LGT, C_FX, C_PROP = (coll(n) for n in ("SET", "CUTTERS", "CHARACTERS_standin", "LIGHTS", "FX", "PROPS"))

def link(o, c):
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o)

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def mat(name, hexcol, rough=0.8, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = srgb(hexcol)
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    m.diffuse_color = (*rgb, 1); return m

M_SOIL = mat("soil_clay", "#A8643A", 0.95)
M_TOP = mat("topsoil", "#3A2618", 0.95)
M_LOAM = mat("loam", "#6E4A2E", 0.95)
M_LAWN = mat("lawn", "#5C9A35", 0.9)
M_HOUSE = mat("house", "#E6E1D8", 0.6)
M_ROOF = mat("roof", "#5A4A42", 0.7)
M_FENCE = mat("fence", "#B58B5E", 0.8)
M_TREE = mat("tree", "#3F7426", 0.9)
M_DAD = mat("dad", "#3D6FB6", 0.6)
M_MOM = mat("mom", "#B6466A", 0.6)
M_KID = mat("kid", "#E0A030", 0.6)
M_DOG = mat("dog", "#C8893E", 0.7)
M_NEIGH = mat("neighbour", "#6A8A4A", 0.6)
M_DOOR = [mat("door_teal", "#2F6F73", 0.7), mat("door_red", "#8E2F25", 0.7), mat("door_wood", "#8A6A48", 0.8)]
M_PIPE = mat("pipe", "#D8D8D2", 0.35)
M_WOOD = mat("wood", "#9A7448", 0.8)
M_PLASTIC = mat("liner", "#7F95A8", 0.3)
M_WATER = mat("water", "#BFE3FF", 0.05)
M_SHED = mat("shed", "#8E2F25", 0.7)
M_GRAIN = mat("grain", "#C9BC8A", 0.6, emit=1.5)
M_RAY = mat("ray", "#FFF2B0", 0.5, emit=6, alpha=0.6)
M_ARROW = mat("arrow", "#FFFFFF", 0.4, emit=2)
M_OUTLINE = mat("outline", "#F5B88A", 0.5, emit=6)
M_STAT = mat("stat", "#FFD23F", 0.5, emit=3)
M_FLAME = mat("flame", "#FF9A3C", 0.5, emit=12)
M_CLOUD = mat("cloud", "#D9CDB8", 0.9, emit=0.6)
M_CAN = mat("can", "#B23A2E", 0.4)
M_CUT = mat("cutter", "#FF00FF", 1)

# ------------------------------------------------------------------ helpers
def fcurves(ob_or_id):
    ad = ob_or_id.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.fcurves)
    except AttributeError:
        return [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]

def ease_all(ob, kind="BEZIER"):
    for fc in fcurves(ob):
        for k in fc.keyframe_points:
            k.interpolation = kind; k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"

def const_all(ob):
    for fc in fcurves(ob):
        for k in fc.keyframe_points: k.interpolation = "CONSTANT"

def box(name, x0, x1, y0, y1, z0, z1, m, c=C_SET):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); link(o, c); return o

def cyl(name, r, d, loc, rot, m, c=C_SET, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(m); link(o, c); return o

def set_origin(o, p):
    """Move object origin to world point p without moving the mesh."""
    p = Vector(p); off = p - o.location
    for v in o.data.vertices: v.co -= off
    o.location = p

def show(o, f_on, f_off=None, pop=4):
    """Scale-pop visibility (blockout entrance): 0 -> 1.05 -> 1 over `pop` frames, with optional exit."""
    o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=max(1, f_on - 1))
    o.scale = (1.05,) * 3; o.keyframe_insert("scale", frame=f_on + pop)
    o.scale = (1,) * 3; o.keyframe_insert("scale", frame=f_on + pop + 3)
    if f_off:
        o.keyframe_insert("scale", frame=f_off - 1)
        o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=f_off + 3)
    ease_all(o)

def path(o, keys):
    """keys: (frame, x, y, z[, visible])"""
    for k in keys:
        f, x, y, z = k[:4]
        o.location = (x, y, z); o.keyframe_insert("location", frame=f)
        if len(k) > 4:
            o.scale = (1, 1, 1) if k[4] else (0.001,) * 3; o.keyframe_insert("scale", frame=f)
    ease_all(o)

def path_rel(o, keys):
    """Like path(), but positions are offsets from the object's resting location (its origin as built)."""
    base = Vector(o.location)
    path(o, [(k[0], base.x + k[1], base.y + k[2], base.z + k[3], *k[4:]) for k in keys])

# ------------------------------------------------------------------ SET: soil block (front face = cut plane y=0)
SOIL = box("SoilBlock", -20, 20, 0, 14, -7, 0, M_SOIL)
# layer skins on the cut face (thin plates just in front of the face, also cut by the cutters)
TOPS = box("Layer_topsoil", -20, 20, -0.01, 14, -0.3, 0.0, M_TOP)
LOAM = box("Layer_loam", -20, 20, -0.01, 14, -1.5, -0.3, M_LOAM)
LAWN = box("Lawn", -20, 20, -0.0, 14, 0.0, 0.04, M_LAWN)
for o in (SOIL, TOPS, LOAM, LAWN):
    md = o.modifiers.new("Dig", "BOOLEAN"); md.operation = "DIFFERENCE"
    md.operand_type = "COLLECTION"; md.collection = C_CUT
    try: md.solver = "MANIFOLD"
    except TypeError: md.solver = "EXACT"
box("LawnFar", -80, 80, 14, 300, -0.5, 0.0, M_LAWN)
box("LawnSides", -80, -20, -20, 14, -0.5, 0.0, M_LAWN); box("LawnSidesR", 20, 80, -20, 14, -0.5, 0.0, M_LAWN)

# hook: the front slice of the yard that drops away (f16-40) to reveal the cutaway
SLICE = box("YardSlice", -20, 20, -3.0, 0.0, -7, 0.04, M_LAWN)
set_origin(SLICE, (0, -3.0, -7))
for f, rx, z in [(15, 0, 0), (26, -8, -1.5), (40, -28, -9)]:
    SLICE.rotation_euler = (math.radians(rx), 0, 0); SLICE.location.z = -7 + z
    SLICE.keyframe_insert("rotation_euler", frame=f); SLICE.keyframe_insert("location", frame=f)
for fc in fcurves(SLICE):
    for k in fc.keyframe_points: k.interpolation = "QUAD"; k.easing = "EASE_IN"
SLICE.keyframe_insert("scale", frame=40); SLICE.scale = (0.001,) * 3; SLICE.keyframe_insert("scale", frame=41)

# backdrop: house, porch, fence, trees, swing set, neighbour's house
box("House", -12, -3.5, 9, 17, 0, 5.5, M_HOUSE)
box("HouseRoof", -12.4, -3.1, 8.6, 17.4, 5.5, 6.4, M_ROOF)
box("Porch", -9, -5, 7.5, 9, 0, 0.35, M_WOOD)
box("Fence", -30, 30, 20, 20.08, 0, 1.8, M_FENCE)
box("FenceSide", 12, 12.08, 2, 20, 0, 1.8, M_FENCE)
box("NeighbourHouse", 14, 24, 24, 32, 0, 5.0, M_HOUSE)
for i, (x, y, h) in enumerate([(-16, 18, 7), (9, 23, 8), (26, 18, 6), (-22, 8, 6), (18, 10, 7)]):
    cyl(f"TreeTrunk_{i}", 0.2, h * 0.4, (x, y, h * 0.2), (0, 0, 0), M_WOOD)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=h * 0.32, location=(x, y, h * 0.62), subdivisions=2)
    t = bpy.context.object; t.name = f"TreeCrown_{i}"; t.data.materials.append(M_TREE); link(t, C_SET)
SWING = box("SwingFrame", 3.2, 5.2, 6.4, 6.5, 0, 2.2, M_WOOD)
SEAT = box("SwingSeat", 4.0, 4.4, 6.3, 6.6, 0.55, 0.6, M_WOOD, C_PROP)
set_origin(SEAT, (4.2, 6.45, 2.2))
for f, a in [(1, 18), (12, -18), (24, 18), (36, -18), (48, 18), (60, -12), (70, 4), (80, 0)]:   # swing stops after the blast
    SEAT.rotation_euler = (math.radians(a), 0, 0); SEAT.keyframe_insert("rotation_euler", frame=f)
ease_all(SEAT)

# distant mushroom cloud (small, far; no destruction) - rises after the flash at f56, fades into the haze
CLOUD = bpy.data.objects.new("MushroomCloud", None); C_FX.objects.link(CLOUD); CLOUD.location = (55, 420, 0)
stem = cyl("Cloud_stem", 6, 50, (55, 420, 25), (0, 0, 0), M_CLOUD, C_FX); stem.parent = CLOUD; stem.location = (0, 0, 25)
bpy.ops.mesh.primitive_uv_sphere_add(radius=22, location=(0, 0, 55)); cap = bpy.context.object
cap.name = "Cloud_cap"; cap.scale = (1, 1, 0.55); cap.data.materials.append(M_CLOUD); link(cap, C_FX); cap.parent = CLOUD
CLOUD.scale = (0.001,) * 3; CLOUD.keyframe_insert("scale", frame=56)
CLOUD.scale = (0.5, 0.5, 0.35); CLOUD.keyframe_insert("scale", frame=60)
CLOUD.scale = (1, 1, 1); CLOUD.keyframe_insert("scale", frame=120)
CLOUD.keyframe_insert("scale", frame=280); CLOUD.scale = (0.001,) * 3; CLOUD.keyframe_insert("scale", frame=310)
ease_all(CLOUD)

# ------------------------------------------------------------------ CUTTERS (animated digs)
def cutter(name, x0, x1, y0, y1, z0, z1, f0, f1, dig="-Z"):
    """Box cutter that grows from its start face along `dig` between f0 and f1 (f0<=1: present from the start)."""
    o = box("CUT_" + name, x0, x1, y0, y1, z0, z1, M_CUT, C_CUT)
    o.display_type = "WIRE"; o.hide_render = True
    ax = {"+X": 0, "-X": 0, "+Z": 2, "-Z": 2}[dig]
    start = Vector(o.location); half = (x1 - x0) / 2 if ax == 0 else (z1 - z0) / 2
    start[ax] += -half if dig[0] == "+" else half
    set_origin(o, start)
    if f0 > 1:
        s = [1, 1, 1]; s[ax] = 0.001; o.scale = s; o.keyframe_insert("scale", frame=f0)
        o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1); ease_all(o)
    return o

TY = (-1.0, 1.2)                                   # trench / shafts run from in front of the face to 1.2 m behind it
cutter("trench", -2.0, 2.5, *TY, -1.9, 0.1, 16, 50, "-Z")              # B1 "trench" @f16
cutter("dogleg_shaft", -4.5, -3.7, -1.0, 1.0, -1.9, 0.1, 517, 540, "-Z")  # B6 "dig" @f517
cutter("dogleg_passage", -3.7, -1.99, -1.0, 1.0, -1.9, -0.75, 538, 560, "+X")  # turn carves in on "sharp turn" @f545
cutter("water_pit", 5.0, 6.0, -1.0, 1.0, -1.0, 0.1, 1582, 1598, "-Z")     # B20 "pit" @f1588

# ------------------------------------------------------------------ PROPS: roof doors + mound, plug, pipe, pump, pit, shed, bunks...
DOOR_X = [(-1.2, -0.275), (-0.275, 0.65), (0.65, 1.575), (1.575, 2.5)]
DOOR_LAND = [220, 226, 232, 238]                   # "doors" @f222: slaps on a 6-frame stagger
DOORS = []
for i, ((x0, x1), fl) in enumerate(zip(DOOR_X, DOOR_LAND)):
    d = box(f"Door_{i}", x0 + 0.02, x1 - 0.02, 0.0, 1.6, 0.0, 0.05, M_DOOR[i % 3], C_PROP)
    cx = (x0 + x1) / 2
    # anticipation + arc: starts up and behind (lawn), tilts back, flies on an arc, slaps down with a small bounce
    for f, loc, rx in [(fl - 14, (cx - 1.0, 4.5, 1.6), 0), (fl - 10, (cx - 1.0, 4.6, 1.5), 14),
                       (fl - 4, (cx - 0.3, 2.0, 1.8), -40), (fl, (cx, 0.0, 0.0), 0),
                       (fl + 3, (cx, 0.0, 0.06), 0), (fl + 6, (cx, 0.0, 0.0), 0)]:
        d.location = (loc[0], loc[1] + 0.8, loc[2] + 0.025)   # origin is the door's centre
        d.rotation_euler = (math.radians(rx), 0, 0)
        d.keyframe_insert("location", frame=f); d.keyframe_insert("rotation_euler", frame=f)
    d.scale = (0.001,) * 3; d.keyframe_insert("scale", frame=fl - 15); d.scale = (1, 1, 1); d.keyframe_insert("scale", frame=fl - 13)
    ease_all(d); DOORS.append(d)

def mound(name, x0, x1, f0, f1, top_inset=0.45, depth=2.0, h=1.0):
    """Earth mound (trapezoid in X), front face flush with the cut plane; grows up between f0 and f1."""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        top = v.co.z > 0
        x = (x1 - top_inset if v.co.x > 0 else x0 + top_inset) if top else (x1 if v.co.x > 0 else x0)
        v.co = Vector((x, 0.0 if v.co.y < 0 else depth, (0.05 + h) if top else 0.05))
    o.data.materials.append(M_LOAM); link(o, C_PROP)
    o.location = (0, 0, 0.05); set_origin(o, (0, 0, 0.05))
    o.scale = (1, 1, 0.001); o.keyframe_insert("scale", frame=f0); o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1)
    ease_all(o)
    o.hide_render = True; o.keyframe_insert("hide_render", frame=1)          # invisible (not a flat sheet) until it grows
    o.hide_render = False; o.keyframe_insert("hide_render", frame=f0)
    return o
MOUND = mound("Mound", -1.5, 2.8, 256, 300)                     # "pile" @f258 ... "them" @f296
# B6: the straight opening gets plugged as the dogleg carves ("sharp turn" @f545)
PLUG = box("Door_plug", -1.98, -1.22, 0.0, 1.6, 0.0, 0.05, M_DOOR[2], C_PROP)
path_rel(PLUG, [(538, -1.0, 3.2, 1.4, False), (539, -1.0, 3.2, 1.4, True), (547, 0, 0, 0, True), (550, 0, 0, 0.04, True), (553, 0, 0, 0, True)])
MOUND2 = mound("Mound_plug", -2.4, -1.1, 550, 566, top_inset=0.3)
# entrance steps (dogleg shaft) - simple blocks
for i in range(4):
    box(f"Step_{i}", -4.5, -3.7, 0.1, 1.0, -1.9 + i * 0.45, -1.9 + i * 0.45 + 0.08, M_WOOD, C_PROP)

# air pipe: up through the mound, 180-degree bend, mouth facing down (inverted J)
PIPE_X, PIPE_Y = 2.2, 0.08
# vertical segment spans z -0.05 .. 1.85; origin at the bottom so scaling Z extrudes it up ("pipe" @f854, surface @f870)
pipe_v = cyl("Pipe_vertical", 0.075, 1.9, (PIPE_X, PIPE_Y, -0.05 + 0.95), (0, 0, 0), M_PIPE, C_PROP, 16)
set_origin(pipe_v, (PIPE_X, PIPE_Y, -0.05))
pipe_v.scale = (1, 1, 0.001); pipe_v.keyframe_insert("scale", frame=852)
pipe_v.scale = (1, 1, 1); pipe_v.keyframe_insert("scale", frame=876); ease_all(pipe_v)
bcu = bpy.data.curves.new("Pipe_bend", "CURVE"); bcu.dimensions = "3D"
bcu.bevel_depth = 0.075; bcu.bevel_resolution = 4; bcu.materials.append(M_PIPE)
bsp = bcu.splines.new("POLY"); N = 16; bsp.points.add(N)
for i in range(N + 1):                      # 180 deg arc over the top: riser (x=PIPE_X) -> mouth (x=PIPE_X+0.3)
    a = math.pi - math.pi * i / N
    bsp.points[i].co = (PIPE_X + 0.15 + 0.15 * math.cos(a), PIPE_Y, 1.85 + 0.15 * math.sin(a), 1)
bend = bpy.data.objects.new("Pipe_bend", bcu); C_PROP.objects.link(bend)
bcu.bevel_factor_mapping_end = "SPLINE"; bcu.use_fill_caps = True
bcu.bevel_factor_end = 0.0; bcu.keyframe_insert("bevel_factor_end", frame=886)     # "bend" @f888 .. "down" @f905
bcu.bevel_factor_end = 1.0; bcu.keyframe_insert("bevel_factor_end", frame=900); ease_all(bcu)
bend.scale = (0.001,) * 3; bend.keyframe_insert("scale", frame=885); bend.scale = (1, 1, 1); bend.keyframe_insert("scale", frame=886)
mouth = cyl("Pipe_mouth", 0.075, 0.3, (PIPE_X + 0.3, PIPE_Y, 1.70), (0, 0, 0), M_PIPE, C_PROP, 16)
show(mouth, 900, pop=3)
MOUTH = Vector((PIPE_X + 0.3, PIPE_Y, 1.55))

# hand air pump: wooden frame hung from the roof beam, swings along the trench
PUMP = box("Pump_frame", 1.3, 2.0, 0.25, 0.3, -0.85, -0.15, M_WOOD, C_PROP)
set_origin(PUMP, (1.65, 0.27, -0.05))
for i in range(4):
    fl = box(f"Pump_flap_{i}", 1.32 + i * 0.17, 1.47 + i * 0.17, 0.27, 0.29, -0.8, -0.2, M_PLASTIC, C_PROP)
    fl.parent = PUMP; fl.matrix_parent_inverse = PUMP.matrix_world.inverted()
    show(fl, 973 + 2 * i, pop=3)                                        # "flaps" @f973, 2-frame stagger
PUMP.scale = (0.001,) * 3; PUMP.keyframe_insert("scale", frame=940); PUMP.scale = (1, 1, 1); PUMP.keyframe_insert("scale", frame=948)
PUMP.location = (1.65, -1.6, 0.6); PUMP.keyframe_insert("location", frame=940)
PUMP.location = (1.65, 0.27, -0.05); PUMP.keyframe_insert("location", frame=948)
a = 25
for f in range(986, 1100, 10):                                           # "back and forth" @f986
    PUMP.rotation_euler = (0, math.radians(a), 0); PUMP.keyframe_insert("rotation_euler", frame=f); a = -a
PUMP.rotation_euler = (0, 0, 0); PUMP.keyframe_insert("rotation_euler", frame=1110)
ease_all(PUMP)

# water pit: liner, rising water, cover board
LINER = box("Pit_liner", 5.02, 5.98, 0.0, 0.98, -0.98, 0.02, M_PLASTIC, C_PROP); show(LINER, 1610, pop=5)
WATER = box("Pit_water", 5.04, 5.96, 0.0, 0.96, -0.97, -0.95, M_WATER, C_PROP)
set_origin(WATER, (5.5, 0.48, -0.97)); WATER.scale = (1, 1, 0.001); WATER.keyframe_insert("scale", frame=1630)
WATER.scale = (1, 1, 40); WATER.keyframe_insert("scale", frame=1646); show_w = WATER
WATER.keyframe_insert("scale", frame=1660); ease_all(WATER)
BOARD = box("Pit_board", 4.9, 6.1, 0.0, 1.1, 0.02, 0.07, M_WOOD, C_PROP)
path_rel(BOARD, [(1646, 1.4, 0, 0, False), (1647, 1.4, 0, 0, True), (1656, 0, 0, 0, True), (1659, 0, 0, 0.03, True), (1662, 0, 0, 0, True)])

# garden shed: hangs, wobbles (anticipation), drops over the entrance on "shed" @f1509 with a bounce
SHED = box("GardenShed", -5.2, -3.0, 0.0, 2.5, 0.0, 2.3, M_SHED, C_PROP)
box("GardenShed_roof", -5.4, -2.8, -0.15, 2.65, 2.3, 2.6, M_ROOF, C_PROP).parent = SHED
for f, z, rz, vis in [(1495, 7.0, 0, False), (1496, 7.0, 0, True), (1499, 7.2, 4, True), (1502, 7.0, -3, True),
                      (1508, 0.0, 0, True), (1511, 0.18, 0, True), (1514, 0.0, 0, True)]:
    SHED.location.z = 1.15 + z; SHED.rotation_euler = (0, 0, math.radians(rz)); SHED.scale = (1, 1, 1) if vis else (0.001,) * 3
    SHED.keyframe_insert("location", frame=f); SHED.keyframe_insert("rotation_euler", frame=f); SHED.keyframe_insert("scale", frame=f)
ease_all(SHED)

# B24: bunk beds (fly in on arcs and settle), shelf + beans (can by can), crate with the oil jar
BUNK = box("BunkBed_lower", -1.9, -0.1, 0.45, 1.15, -1.55, -1.45, M_WOOD, C_PROP)
BUNK2 = box("BunkBed_upper", -1.9, -0.1, 0.45, 1.15, -0.75, -0.65, M_WOOD, C_PROP)
for b, f in ((BUNK, 1873), (BUNK2, 1878)):
    path_rel(b, [(f - 8, 0, -2.5, 1.2, False), (f - 7, 0, -2.5, 1.2, True), (f - 2, 0, -0.8, 0.8, True), (f + 2, 0, 0, 0, True),
             (f + 4, 0, 0, 0.05, True), (f + 6, 0, 0, 0, True)])
SHELF = box("Shelf", 2.05, 2.45, 0.85, 1.15, -1.9, -0.5, M_WOOD, C_PROP); show(SHELF, 1897, pop=4)
for i in range(6):
    c = cyl(f"BeanCan_{i}", 0.05, 0.11, (2.12 + (i % 3) * 0.13, 1.0, -1.25 + (i // 3) * 0.4), (0, 0, 0), M_CAN, C_PROP, 12)
    show(c, 1906 + 2 * i, pop=3)                                            # "canned beans" @f1910
CRATE = box("Crate", 0.35, 0.85, 0.55, 1.05, -1.9, -1.5, M_WOOD, C_PROP)
JAR = cyl("OilJar", 0.07, 0.16, (0.6, 0.8, -1.42), (0, 0, 0), M_PLASTIC, C_PROP, 16); show(JAR, 1297, pop=3)   # "jar" @f1299

# ------------------------------------------------------------------ CHARACTERS (capsule stand-ins; rigged models replace them)
def person(name, m, h=1.75):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.2 * h / 1.75, depth=h * 0.8, location=(0, 0, h * 0.4))
    body = bpy.context.object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15 * h / 1.75, location=(0, 0, h - 0.15 * h / 1.75), segments=16, ring_count=8)
    head = bpy.context.object
    for o in (body, head): o.select_set(True)
    bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
    o = bpy.context.object; o.name = name; o.data.materials.clear(); o.data.materials.append(m); link(o, C_CHR); return o

FLOOR = -1.9
DAD, MOM, KID = person("Dad", M_DAD), person("Mom", M_MOM, 1.65), person("Kid", M_KID, 1.15)
DOG = box("Dog", -0.35, 0.35, -0.13, 0.13, 0.0, 0.55, M_DOG, C_CHR); set_origin(DOG, (0, 0, 0))
NEIGH = person("Neighbour", M_NEIGH, 1.8)
SHOVEL = box("Shovel", -0.03, 0.03, -0.03, 0.03, 0.0, 1.2, M_WOOD, C_PROP); set_origin(SHOVEL, (0, 0, 0))
# B1: dad digs at the trench's left end; family by the porch / swing runs and jumps in (f60-92); kid last; dog peeks then hops
path(DAD, [(1, -1.6, 0.7, 0), (55, -1.6, 0.7, 0), (66, -1.3, 0.6, -0.4), (74, -1.2, 0.6, FLOOR), (1160, -1.2, 0.6, FLOOR),
           (1180, -0.9, 0.55, FLOOR), (1930, -0.9, 0.55, FLOOR), (1950, -1.75, 0.6, FLOOR), (1985, -1.75, 0.6, FLOOR), (1994, -1.35, 0.6, FLOOR)])
path(SHOVEL, [(1, -1.25, 0.55, 0.9), (6, -1.2, 0.5, 1.4), (9, -1.4, 0.55, 0.05), (16, -1.3, 0.55, 0.5),
              (55, -1.3, 0.55, 0.5), (60, -1.3, 0.55, 0.5, False), (514, -2.6, 0.5, -1.0, False), (515, -2.6, 0.5, -1.0, True),
              (520, -2.9, 0.5, -1.3, True), (526, -2.6, 0.5, -1.0, True), (534, -3.0, 0.5, -1.4, True), (561, -3.0, 0.5, -1.4, False)])
path(MOM, [(1, -6.0, 7.2, 0.35), (58, -6.0, 7.2, 0.35), (72, -2.2, 3.0, 0), (80, -0.4, 0.7, 0), (86, -0.2, 0.7, FLOOR), (1930, -0.2, 0.7, FLOOR), (1950, 1.0, 0.75, FLOOR)])
path(KID, [(1, 4.2, 6.45, 0.6), (58, 4.2, 6.45, 0.6), (64, 4.0, 5.6, 0), (82, 0.6, 1.4, 0), (88, 0.6, 0.6, 0.2), (93, 0.12, 0.6, FLOOR),
           (1520, 0.12, 0.6, FLOOR), (1528, 0.2, 0.5, FLOOR), (1870, 0.2, 0.5, FLOOR), (1880, 0.8, 0.5, FLOOR)])
path(DOG, [(1, -2.3, 0.4, 0), (60, -2.3, 0.4, 0), (70, 1.2, 1.5, 0), (90, 1.3, 0.4, 0.05), (96, 1.3, 0.4, 0.35), (102, 1.2, 0.5, FLOOR),
           (1936, 1.2, 0.5, FLOOR), (1946, 0.2, 0.75, -1.2), (1952, -0.6, 0.8, -1.45), (1988, -0.6, 0.8, -1.45)])
# B1 shovel bite @f9: dad bobs; B9 everyone packed together (mom fans) - capsule bob only in blockout
# neighbour: B17 walks past with coffee (f1370), stops at the hole (f1418), shrugs at the shed and walks on (f1512)
#            B25 callback: passes again at dusk, eyes the shed, door creaks, hurries off (f2040-2110)
path(NEIGH, [(1, 9.0, 3.0, 0, False), (1366, 9.0, 3.0, 0, False), (1367, 9.0, 3.0, 0, True), (1418, -2.7, 1.7, 0),
             (1512, -2.7, 1.7, 0), (1560, -11.0, 4.0, 0), (1561, -11.0, 4.0, 0, False),
             (2036, -12.0, 3.5, 0, False), (2037, -12.0, 3.5, 0, True), (2066, -6.2, 3.0, 0), (2090, -6.2, 3.0, 0),
             (2112, -13.0, 5.0, 0), (2113, -13.0, 5.0, 0, False)])

# ------------------------------------------------------------------ FX: fallout grains (particles, die on contact), rays, arrows
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.5, 12)); EM = bpy.context.object; EM.name = "Fallout_emitter"
EM.scale = (26, 14, 1); link(EM, C_FX); EM.hide_render = True
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.045, subdivisions=1); GR = bpy.context.object; GR.name = "Grain"
GR.data.materials.append(M_GRAIN); link(GR, C_FX); GR.location = (0, 0, -50)
ps = EM.modifiers.new("Fallout", "PARTICLE_SYSTEM").particle_system; pp = ps.settings; pp.name = "FalloutGrains"
pp.count = 9000; pp.frame_start = 112; pp.frame_end = 1960; pp.lifetime = 150; pp.emit_from = "FACE"
pp.normal_factor = 0; pp.object_align_factor[2] = -1.4; pp.factor_random = 0.3
pp.effector_weights.gravity = 0.06; pp.render_type = "OBJECT"; pp.instance_object = GR
pp.particle_size = 1.0; pp.size_random = 0.5; pp.use_rotations = True
for o in (SOIL, LAWN, MOUND, MOUND2, SHED, *DOORS, PLUG, BOARD):
    o.modifiers.new("Collision", "COLLISION"); o.collision.use_particle_kill = True

def ray(name, top, bottom, f0, f1, f_off, r=0.012):
    """Emissive ray that shoots from top to bottom (f0-f1) and fades out at f_off."""
    L = (Vector(top) - Vector(bottom)).length
    o = cyl(name, r, L, Vector(top), (0, 0, 0), M_RAY, C_FX, 8)
    o.rotation_euler = (Vector(bottom) - Vector(top)).to_track_quat("-Z", "Y").to_euler()
    for v in o.data.vertices: v.co.z -= L / 2
    o.scale = (1, 1, 0.001); o.keyframe_insert("scale", frame=f0)
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1)
    o.keyframe_insert("scale", frame=f_off - 4); o.scale = (0.001, 0.001, 1); o.keyframe_insert("scale", frame=f_off)
    ease_all(o); return o
# B4: rays from grains on the mound die inside 1 m of dirt (never reach the doors)
for i, x in enumerate([-0.8, -0.1, 0.6, 1.3, 2.0, 2.5]):
    ray(f"Ray_mound_{i}", (x, -0.02, 1.05), (x + 0.05, -0.02, 0.15 + 0.05 * (i % 3)), 312 + 4 * i, 330 + 4 * i, 372)
# B5: straight entrance - rays shine straight down onto the trench floor next to the family
for i, x in enumerate([-1.9, -1.65, -1.4]):
    ray(f"Ray_straight_{i}", (x, 0.3, 3.0), (x + 0.1, 0.3, FLOOR + 0.02), 448 + 6 * i, 470 + 6 * i, 545)
# B7: dogleg - rays go straight down the shaft and stop at the bend; none turn the corner
for i, x in enumerate([-4.35, -4.1, -3.85]):
    ray(f"Ray_dogleg_{i}", (x, 0.3, 3.0), (x, 0.3, FLOOR + 0.02), 586 + 6 * i, 606 + 6 * i, 664)

# B12: air arrows - along a path: down into the bent pipe mouth, down the pipe, through the trench, out the dogleg
bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0)); AIRP = bpy.context.object; AIRP.name = "AirPath"; link(AIRP, C_FX)
pts = [(MOUTH.x, -0.15, 1.0), (MOUTH.x, -0.15, 1.6), (PIPE_X + 0.15, -0.15, 2.0), (PIPE_X, -0.15, 1.4), (PIPE_X, -0.15, -0.3),
       (1.2, -0.15, -1.1), (-1.5, -0.15, -1.2), (-3.0, -0.15, -1.45), (-4.1, -0.15, -1.2), (-4.1, -0.15, 0.6)]
sp = AIRP.data.splines[0]; sp.bezier_points.add(len(pts) - 2)
for bp, p in zip(sp.bezier_points, pts):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
AIRP.data.use_path = True; AIRP.data.path_duration = 100; AIRP.hide_render = True
for i in range(10):
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.09, depth=0.22); ar = bpy.context.object; ar.name = f"AirArrow_{i}"
    ar.data.materials.append(M_ARROW); link(ar, C_FX)
    for v in ar.data.vertices: v.co = Vector((v.co.z, v.co.y, -v.co.x))      # point along +X (follow axis)
    con = ar.constraints.new("FOLLOW_PATH"); con.target = AIRP; con.use_curve_follow = True; con.use_fixed_location = True
    con.forward_axis = "FORWARD_X"
    con.offset_factor = 0.0; con.keyframe_insert("offset_factor", frame=1018 + 4 * i)
    con.offset_factor = 1.0; con.keyframe_insert("offset_factor", frame=1078 + 4 * i)
    for fc in fcurves(ar):
        for k in fc.keyframe_points: k.interpolation = "LINEAR"
    show(ar, 1018 + 4 * i, 1078 + 4 * i, pop=2)

# outlines: dogleg (B8 @f689), pump (B13 @f1119), pipe bend (B21 @f1700)
def outline(name, pts, f0, f1, closed=False):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.02
    s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = closed
    o = bpy.data.objects.new(name, cu); C_FX.objects.link(o); cu.materials.append(M_OUTLINE)
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=f0)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=f1)
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f1 + 30); o.scale = (0.001,) * 3; o.keyframe_insert("scale", frame=f1 + 36)
    ease_all(cu); ease_all(o)
    o.scale = (1, 1, 1); o.keyframe_insert("scale", frame=f0)
    return o
Y_O = -0.05
outline("Outline_dogleg", [(-4.55, Y_O, 0.1), (-4.55, Y_O, -1.95), (-1.95, Y_O, -1.95), (-1.95, Y_O, -0.7),
                           (-3.65, Y_O, -0.7), (-3.65, Y_O, 0.1)], 670, 700)
outline("Outline_pump", [(1.28, Y_O, -0.13), (2.02, Y_O, -0.13), (2.02, Y_O, -0.87), (1.28, Y_O, -0.87), (1.28, Y_O, -0.13)], 1110, 1132)
outline("Outline_bend", [(PIPE_X - 0.12, Y_O, 1.5), (PIPE_X - 0.12, Y_O, 1.85), (PIPE_X + 0.02, Y_O, 2.02),
                         (PIPE_X + 0.28, Y_O, 2.02), (PIPE_X + 0.42, Y_O, 1.85), (PIPE_X + 0.42, Y_O, 1.45)], 1695, 1722)

# stats: "1 M" dimension (B3 "one meter" @f263), "DAY 2" chalk on the wall (B14)
def text(name, body, loc, size, m, f_on, f_off):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.extrude = 0.01
    o = bpy.data.objects.new(name, cu); C_FX.objects.link(o); cu.materials.append(m)
    o.location = loc; o.rotation_euler = (math.radians(90), 0, 0); show(o, f_on, f_off, pop=5); return o
text("Stat_1M", "1 M", (3.55, -0.1, 0.4), 0.42, M_STAT, 264, 335)
dim = box("Dim_line", 3.05, 3.08, -0.1, -0.07, 0.05, 1.05, M_STAT, C_FX); show(dim, 262, 335, pop=6)
text("Chalk_DAY2", "DAY 2", (-0.2, 1.18, -0.9), 0.14, mat("chalk", "#EDEDE6", 0.9, emit=0.3), 1226, 1320)

# ------------------------------------------------------------------ LIGHTS (colour script, see ANIMATION_PLAN section 0.2)
sun_d = bpy.data.lights.new("Sun", "SUN"); sun_d.angle = math.radians(1.5)
sun = bpy.data.objects.new("Sun", sun_d); C_LGT.objects.link(sun)
sun.rotation_euler = Euler((math.radians(45), 0, math.radians(-30)))
for f, e, col in [(1, 4.0, "#FFF1DC"), (55, 4.0, "#FFF1DC"), (56, 40.0, "#FFFFFF"), (58, 4.0, "#FFF1DC"),
                  (120, 2.6, "#F2E0A8"), (300, 2.6, "#F2E0A8"), (330, 2.2, "#E8E0D0"),
                  (1150, 2.2, "#E8E0D0"), (1162, 0.03, "#E8E0D0"), (1365, 0.03, "#E8E0D0"), (1385, 2.6, "#F2E0A8"),
                  (1980, 2.6, "#F2E0A8"), (2060, 1.2, "#FFB070")]:
    sun_d.energy = e; sun_d.color = srgb(col); sun_d.keyframe_insert("energy", frame=f); sun_d.keyframe_insert("color", frame=f)
sun.keyframe_insert("rotation_euler", frame=1980); sun.rotation_euler.x = math.radians(82); sun.keyframe_insert("rotation_euler", frame=2060)
ease_all(sun); ease_all(sun_d)
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
for f, col, s in [(1, "#8DB8E0", 1.0), (110, "#8DB8E0", 1.0), (170, "#C9BC8A", 0.7), (1150, "#C9BC8A", 0.7),
                  (1162, "#C9BC8A", 0.02), (1365, "#C9BC8A", 0.02), (1385, "#C9BC8A", 0.7), (1990, "#C9BC8A", 0.7),
                  (2060, "#2B3A55", 0.45)]:
    bg.inputs[0].default_value = (*srgb(col), 1); bg.inputs[1].default_value = s
    bg.inputs[0].keyframe_insert("default_value", frame=f); bg.inputs[1].keyframe_insert("default_value", frame=f)

def light(name, kind, loc, col, sched, **kw):
    ld = bpy.data.lights.new(name, kind); ld.color = srgb(col)
    for k, v in kw.items(): setattr(ld, k, v)
    o = bpy.data.objects.new(name, ld); o.location = loc; C_LGT.objects.link(o)
    for f, e in sched: ld.energy = e; ld.keyframe_insert("energy", frame=f)
    return o
# trench interior fill (cool) before the heat; amber heat B9; fresh after the pump
light("Trench_fill", "AREA", (0.25, -0.6, -0.6), "#DDE6F0", [(1, 0), (74, 0), (90, 60), (730, 60), (790, 0), (1040, 0), (1060, 60), (1150, 60), (1162, 0)],
      size=3.0)
light("Heat_amber", "POINT", (0.3, 0.6, -0.7), "#FFA040", [(1, 0), (760, 0), (800, 120), (1030, 120), (1060, 0)])
fl_spot = light("Flashlight", "SPOT", (-0.95, 0.5, -0.65), "#FFF6E0",
                [(1, 0), (1140, 0), (1145, 150), (1200, 150), (1202, 20), (1204, 140), (1206, 10), (1208, 90), (1211, 0)],
                spot_size=math.radians(35))
fl_spot.rotation_euler = (math.radians(70), 0, math.radians(-90))
const_all(fl_spot.data)
light("OilFlame", "POINT", (0.6, 0.8, -1.25), "#FF9A3C", [(1, 0), (1313, 0), (1317, 40), (2133, 40)], shadow_soft_size=0.03)
flame = cyl("OilFlame_mesh", 0.02, 0.06, (0.6, 0.8, -1.3), (0, 0, 0), M_FLAME, C_FX, 8); show(flame, 1315, pop=3)
light("Flash_nuke", "SUN", (0, 0, 10), "#FFFFFF", [(1, 0), (55, 0), (56, 30), (58, 0)])
# dog's eye glints in the dark (B14)
eyes = cyl("DogEyes", 0.015, 0.02, (1.05, 0.38, -1.42), (math.radians(90), 0, 0), mat("eyeglint", "#FFFFFF", 0.2, emit=8), C_FX, 8)
show(eyes, 1215, 1252, pop=2)

# ------------------------------------------------------------------ CAMERA (look-at target T, framing height H; leads the VO)
cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 28; cam_d.sensor_fit = "AUTO"; cam_d.sensor_width = 36
cam_d.clip_start = 0.02; cam_d.clip_end = 2000
cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 8.0
cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_mode = "XYZ"
focus = bpy.data.objects.new("CamFocus", None); sc.collection.objects.link(focus); cam_d.dof.focus_object = focus
_prev = [None]
def K(f, tx=0.0, tz=0.0, H=6.0, yaw=0.0, pitch=10.0, roll=0.0, ty=0.0, fstop=None, pos=None, lens=None, T=None):
    T = Vector(T) if T else Vector((tx, ty, tz))
    if lens: cam_d.lens = lens; cam_d.keyframe_insert("lens", frame=f)
    tanh = math.tan(math.atan(18 / cam_d.lens))
    if pos is None:
        d = (H / 2) / tanh
        dirv = Vector((math.sin(math.radians(yaw)) * math.cos(math.radians(pitch)),
                       -math.cos(math.radians(yaw)) * math.cos(math.radians(pitch)), math.sin(math.radians(pitch))))
        P = T + dirv * d
    else: P = Vector(pos)
    q = (T - P).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll))
    e = q.to_euler("XYZ", _prev[0]) if _prev[0] else q.to_euler("XYZ"); _prev[0] = e
    cam.location = P; cam.rotation_euler = e
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    focus.location = T; focus.keyframe_insert("location", frame=f)
    if fstop: cam_d.dof.aperture_fstop = fstop; cam_d.dof.keyframe_insert("aperture_fstop", frame=f)

# B1 HOOK: low dolly at grass height behind the shovel; bite @f9 (shake); crane up + pull back as the slice drops;
#          flash @f56 with the cloud; back onto the trench as the family jumps in
K(1, pos=(-0.55, -1.25, 0.22), T=(-1.45, 0.65, 1.15), fstop=2.8, lens=24)
K(8, pos=(-0.6, -1.1, 0.24), T=(-1.45, 0.65, 1.0))
K(10, pos=(-0.62, -1.06, 0.28), T=(-1.45, 0.65, 0.9), roll=1.5)
K(12, pos=(-0.6, -1.04, 0.24), T=(-1.45, 0.65, 0.9), roll=-1.0)
K(14, pos=(-0.62, -1.0, 0.26), T=(-1.45, 0.65, 0.85))
K(40, -0.3, -0.6, 7.5, yaw=-10, pitch=18, roll=4, fstop=5.6, lens=28)
K(56, 0.0, 0.2, 9.0, yaw=-6, pitch=14, roll=2)
K(74, -0.3, -0.7, 7.5, yaw=-4, pitch=14, roll=0)
K(100, 0.0, -1.0, 6.4, yaw=-2, pitch=12)
# B2 pull out + rise to see the sky full of grains (leads by 8 f), back in on "lands right on you"
K(130, 0.0, 1.2, 10.5, yaw=4, pitch=10, roll=-4, fstop=8)
K(160, 0.0, 1.8, 11.5, yaw=5, pitch=8, roll=-3)
K(200, -0.2, -0.9, 5.8, yaw=2, pitch=12, roll=0, fstop=4)
# B3 push on the roof as the doors land, orbit to show the mound depth
K(236, 0.4, -0.3, 5.0, yaw=0, pitch=20)
K(262, 0.6, 0.0, 5.0, yaw=4, pitch=18)
K(302, 0.7, -0.2, 5.6, yaw=24, pitch=15, roll=2)
# B4 slow push through the mound layers, short hold
K(350, 0.6, -0.4, 4.4, yaw=18, pitch=11, roll=1)
K(375, 0.6, -0.45, 4.3, yaw=17, pitch=11, roll=1)
# B5 orbit to look down the straight opening, push along the rays
K(430, -1.6, -0.6, 4.6, yaw=-24, pitch=28, roll=-2)
K(490, -1.5, -1.3, 3.4, yaw=-18, pitch=26)
# B6 pull out with roll as dad digs sideways; small push on the turn
K(540, -2.6, -0.9, 6.6, yaw=-8, pitch=14, roll=4, fstop=5.6)
K(562, -2.9, -1.0, 6.0, yaw=-6, pitch=13, roll=2)
# B7 truck along the L, push on the bend
K(620, -3.3, -0.9, 5.0, yaw=0, pitch=8, roll=0)
K(662, -3.8, -1.4, 3.6, yaw=4, pitch=8)
# B8 outline, push then hold (micro drift)
K(700, -3.5, -1.1, 3.4, yaw=4, pitch=8)
K(722, -3.5, -1.1, 3.32, yaw=4, pitch=8)
# B9 PASS-THROUGH into the trench at eye level, dutch 5 deg; slow push on the sweaty family
K(770, pos=(-1.6, -1.15, -0.85), T=(0.3, 0.75, -1.25), roll=5, fstop=2.8)
K(830, pos=(-1.3, -0.95, -0.9), T=(0.3, 0.75, -1.3), roll=3)
# B10 pedestal up with the pipe (with push + roll, not a plain tilt), hold on the bend
K(868, PIPE_X, 0.5, 4.2, yaw=-10, pitch=10, roll=-4, fstop=5.6)
K(892, PIPE_X + 0.1, 1.5, 3.0, yaw=-8, pitch=10, roll=-2)
K(914, PIPE_X + 0.1, 1.55, 2.9, yaw=-8, pitch=10, roll=-1)
# B11 down through the mound with a pull-out, push in on the swinging frame (rack focus)
K(952, 1.5, -0.8, 4.6, yaw=6, pitch=8, roll=0)
K(1004, 1.7, -0.6, 2.9, yaw=8, pitch=6, fstop=3.5)
# B12 pull out to the whole airflow loop, truck left along the arrows
K(1058, -0.6, 0.0, 8.6, yaw=0, pitch=10, fstop=8)
K(1094, -1.6, -0.2, 8.0, yaw=-3, pitch=10)
# B13 push to the pump, hold
K(1124, 1.65, -0.5, 3.0, yaw=6, pitch=6, fstop=4)
K(1148, 1.65, -0.5, 2.9, yaw=6, pitch=6)
# B14 darkness: eye level on the flashlight, slow push, hold in the dark (drift)
K(1172, pos=(-1.6, 0.1, -1.0), T=(-0.6, 0.7, -1.2), fstop=2.8, lens=35)
K(1210, pos=(-1.4, 0.15, -1.02), T=(-0.4, 0.7, -1.25))
K(1250, pos=(-1.3, 0.16, -1.03), T=(-0.3, 0.7, -1.3))
# B15 push to the jar (50 mm), pull back as the light spreads; B16 slow orbit (time-lapse)
K(1312, pos=(0.45, -0.75, -1.3), T=(0.6, 0.8, -1.4), lens=50, fstop=2.8)
K(1324, pos=(0.35, -1.05, -1.2), T=(0.55, 0.8, -1.4))
K(1362, pos=(1.25, -0.95, -1.15), T=(0.55, 0.8, -1.4))
# B17 up through the ground to the surface (pass-through), pan right with the neighbour
K(1396, -2.2, 0.8, 4.6, yaw=4, pitch=12, roll=4, lens=28, fstop=5.6)
K(1420, -2.9, 0.8, 4.4, yaw=2, pitch=14, roll=1)
K(1444, -3.4, 0.6, 4.2, yaw=0, pitch=16)
# B18 pull up and back for the shed drop, shake on the landing
K(1500, -3.4, 0.9, 9.5, yaw=-4, pitch=14)
K(1509, -3.4, 0.85, 9.45, yaw=-4, pitch=14, roll=1.2)
K(1512, -3.4, 0.92, 9.45, yaw=-4, pitch=14, roll=-0.8)
K(1520, -3.3, 0.9, 9.6, yaw=-4, pitch=14, roll=0)
# B19 down to the kid with the empty cup (push + roll)
K(1566, 0.4, -1.2, 3.0, yaw=3, pitch=6, roll=3, fstop=3.5)
# B20 pan right to the pit, push in
K(1596, 5.5, -0.4, 4.6, yaw=0, pitch=12, roll=0, fstop=5.6)
K(1660, 5.5, -0.5, 3.4, yaw=2, pitch=12)
# B21 whip back to the pipe bend (50 mm), hold
K(1682, 3.6, 0.8, 6.0, yaw=0, pitch=8, lens=35)
K(1702, PIPE_X + 0.15, 1.75, 1.7, yaw=10, pitch=6, lens=50, fstop=2.8)
K(1730, PIPE_X + 0.15, 1.75, 1.62, yaw=10, pitch=6)
# B22 slow orbit around the falling grains
K(1796, PIPE_X + 0.2, 1.7, 1.65, yaw=38, pitch=6)
# B23 DIVE: under the mouth looking up, into the pipe, down the pipe, pop out of the ceiling into the shelter
K(1828, pos=(MOUTH.x, -0.35, 1.05), T=(MOUTH.x, PIPE_Y, 1.55), lens=24)
K(1840, pos=(MOUTH.x, PIPE_Y, 1.45), T=(MOUTH.x, PIPE_Y, 1.9))
K(1848, pos=(PIPE_X + 0.15, PIPE_Y, 1.95), T=(PIPE_X - 0.1, PIPE_Y, 1.85))
K(1856, pos=(PIPE_X, PIPE_Y, 1.5), T=(PIPE_X, PIPE_Y, 0.0))
K(1866, pos=(PIPE_X, PIPE_Y, -0.2), T=(PIPE_X - 0.2, PIPE_Y + 0.3, -1.6))
K(1880, pos=(1.6, -0.6, -0.7), T=(0.0, 0.8, -1.3), lens=28, fstop=4)
# B24 truck along the room, quick push on the dog on the bottom bunk
K(1938, 0.2, -1.0, 3.2, yaw=-6, pitch=8)
K(1988, pos=(-0.35, -1.45, -1.1), T=(-0.6, 0.8, -1.35), lens=35, fstop=2.8)
# B25 big pull up and back to the full cutaway at dusk, ease into the hold (thumbnail frame)
K(2080, 0.6, -0.6, 13.0, yaw=0, pitch=12, roll=-2, lens=28, fstop=8)
K(2133, 0.6, -0.6, 12.6, yaw=0, pitch=12, roll=0)
ease_all(cam); ease_all(focus); ease_all(cam_d)
# rack focus to the distant cloud on "nuclear" (f56-70), back to the trench
focus.location = (55, 420, 40); focus.keyframe_insert("location", frame=58); focus.keyframe_insert("location", frame=66)
ease_all(focus)

# ------------------------------------------------------------------ production layers (chunk by chunk)
SCRIPTS = ROOT + r"\scripts"
import os as _os
_LAYERS = _os.environ.get("LAYERS", "b_look.py,b_props.py,b_cast.py,b_chunk1.py,b_polish1.py").split(",")
for _s in [x for x in _LAYERS if x]:
    print(">>> RUN", _s, flush=True); exec(open(SCRIPTS + "\\" + _s, encoding="utf-8").read())

# ------------------------------------------------------------------ VO + beat markers
se = sc.sequence_editor_create()
for s in list(se.strips): se.strips.remove(s)
se.strips.new_sound("VO", ROOT + r"\vo\bunker_vo_LOCKED_v2.wav", channel=1, frame_start=1)
sc.timeline_markers.clear()
for i, f in enumerate([1, 101, 201, 303, 376, 491, 563, 663, 726, 833, 917, 1006, 1097, 1151, 1251, 1324, 1366, 1443,
                       1521, 1570, 1663, 1731, 1798, 1871, 2001]):
    sc.timeline_markers.new(f"B{i + 1}", frame=f)

exec(open(ROOT + chr(92) + "scripts" + chr(92) + "b_retime.py", encoding="utf-8").read())   # map the authoring timeline onto the locked v2 VO

# bake the fallout particles (needed for per-chunk background renders)
sc.frame_set(1)
try:
    for _ps in [x for n in ("Fallout_emitter", "Fallout_close") if bpy.data.objects.get(n) for x in bpy.data.objects[n].particle_systems]:
        with bpy.context.temp_override(scene=sc, point_cache=_ps.point_cache):
            bpy.ops.ptcache.bake(bake=True)
    print("particles baked")
except Exception as e:
    print("particle bake failed:", e)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + r"\bunker.blend")
print("saved", ROOT + r"\bunker.blend")
