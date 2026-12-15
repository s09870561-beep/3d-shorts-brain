"""PROPS v1: houses, picket fence, swing set (seats split onto pivots), shovel. Replaces blockout boxes.
exec'd from b_blockout.py (uses its globals: sc, C_SET, C_PROP, fcurves, ease_all ...)."""
import bpy, math
from mathutils import Vector, Matrix

A = r"D:\3d shorts\assets\bunker"

def append_roots(path, names, coll):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o is not None]
    for o in objs: coll.objects.link(o)
    return {n: bpy.data.objects[n] for n in names}

def world_bbox(root):
    pts = [o.matrix_world @ Vector(c) for o in [root] + list(root.children_recursive) if o.type == "MESH" for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx

def place(root, x, y, rot_z=0.0, ground=0.0):
    """Put root so its world bbox is centred on (x, y) and sits on z=ground. rot_z is added to the import yaw."""
    if root.rotation_mode != "XYZ":
        e = root.rotation_quaternion.to_euler("XYZ") if root.rotation_mode == "QUATERNION" else root.rotation_euler.copy()
        root.rotation_mode = "XYZ"; root.rotation_euler = e
    if "base_yaw" not in root: root["base_yaw"] = root.rotation_euler.z
    root.rotation_euler.z = root["base_yaw"] + math.radians(rot_z); bpy.context.view_layer.update()
    mn, mx = world_bbox(root)
    root.location += Vector((x - (mn.x + mx.x) / 2, y - (mn.y + mx.y) / 2, ground - mn.z))
    bpy.context.view_layer.update()

for n in ("House", "HouseRoof", "Porch", "Fence", "FenceSide", "NeighbourHouse", "SwingFrame", "SwingSeat", "Shovel"):
    o = bpy.data.objects.get(n)
    if o: o.hide_render = o.hide_viewport = True
for o in bpy.data.objects:
    if o.name.startswith(("TreeTrunk_", "TreeCrown_")): o.hide_render = o.hide_viewport = True

R1 = append_roots(A + r"\bunker_props.blend", ["PROP_house_ours", "PROP_house_neighbour"], C_SET)
R2 = append_roots(A + r"\bunker_props_b.blend", ["PROP_shovel", "PROP_fence_picket", "PROP_swingset"], C_PROP)
HOUSE, NHOUSE = R1["PROP_house_ours"], R1["PROP_house_neighbour"]
place(HOUSE, -10.0, 13.5, rot_z=0)       # deck faces the lawn (camera side)
place(NHOUSE, 17.0, 27.0, rot_z=0)

# picket fence: back line along X at y=20, side line along Y at x=12 (full-hierarchy duplicates)
def dup_tree(root):
    m = {}
    for o in [root] + list(root.children_recursive):
        c = o.copy(); C_SET.objects.link(c); m[o] = c
    for o, c in m.items():
        if o.parent in m: c.parent = m[o.parent]
    return m[root]
FENCE = R2["PROP_fence_picket"]
# choose the yaw that lays the fence's long side along X
ext = {}
for rz in (0, 90):
    place(FENCE, 0, 0, rot_z=rz); mn, mx = world_bbox(FENCE); ext[rz] = (mx.x - mn.x, mx.y - mn.y)
ROT_X = max(ext, key=lambda r: ext[r][0]); ROT_Y = 90 - ROT_X
seg = ext[ROT_X][0] * 0.98
FENCES = []
for i in range(int(60 / seg)):
    f = FENCE if i == 0 else dup_tree(FENCE)
    f["base_yaw"] = FENCE["base_yaw"]
    place(f, -30 + seg / 2 + i * seg, 20.0, rot_z=ROT_X); FENCES.append(f)
for y in (5.0, 11.0, 17.0):
    f = dup_tree(FENCE); f["base_yaw"] = FENCE["base_yaw"]; place(f, 12.0, y, rot_z=ROT_Y); FENCES.append(f)

# swing set at (3.4, 4.6); split seats+chains from the frame so they can swing
SW = R2["PROP_swingset"]; place(SW, 3.4, 4.6, rot_z=0)
SW_MESH = next(o for o in SW.children_recursive if o.type == "MESH")
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active = SW_MESH; SW_MESH.select_set(True)
before = set(bpy.data.objects)
try:
    with bpy.context.temp_override(active_object=SW_MESH, object=SW_MESH, selected_objects=[SW_MESH], selected_editable_objects=[SW_MESH]):
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
except Exception as e: print("swing separate:", e)
parts = [SW_MESH] + [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
bpy.context.view_layer.update()
mn_all, mx_all = world_bbox(SW)
bar_z = mx_all.z - 0.08
PIVOTS = {}
for p in parts:
    pts = [p.matrix_world @ Vector(c) for c in p.bound_box]
    pmn = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
    pmx = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
    w = pmx.x - pmn.x
    hanging = (w < 0.7 and pmx.z < bar_z + 0.02 and pmn.z > 0.25 and (pmx.y - pmn.y) < 0.6)
    if not hanging: continue
    side = "L" if (pmn.x + pmx.x) / 2 < SW.location.x + (mn_all.x + mx_all.x) / 2 - SW.location.x else "R"
    if side not in PIVOTS:
        e = bpy.data.objects.new(f"SwingPivot_{side}", None); C_PROP.objects.link(e)
        e.location = Vector(((pmn.x + pmx.x) / 2, (mn_all.y + mx_all.y) / 2, bar_z)); PIVOTS[side] = e
    mw = p.matrix_world.copy(); p.parent = PIVOTS[side]; p.matrix_world = mw
def join(objs, name):
    objs = [o for o in objs if o.type == "MESH"]
    if len(objs) < 2:
        if objs: objs[0].name = name
        return objs[0] if objs else None
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
        bpy.ops.object.join()
    objs[0].name = name; return objs[0]
for side, e in PIVOTS.items():
    j = join(list(e.children), f"Swing_{side}_seat"); 
rest = [o for o in SW.children_recursive if o.type == "MESH" and o.parent not in PIVOTS.values()]
join(rest, "Swing_frame")
print("swing pivots:", {k: (round(v.location.x, 2), [c.name for c in v.children]) for k, v in PIVOTS.items()})

# shovel: origin at the top of the D-grip (handle axis = object Z)
SH = R2["PROP_shovel"]; SH_MESH = [o for o in SH.children_recursive if o.type == "MESH"]
mn, mx = world_bbox(SH)
top = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z))
SHOVEL = bpy.data.objects.new("SHOVEL_rig", None); C_PROP.objects.link(SHOVEL); SHOVEL.location = top
mw = SH.matrix_world.copy(); SH.parent = SHOVEL; SH.matrix_world = mw
SHOVEL_LEN = mx.z - mn.z
print("fence extents", {k: tuple(round(v, 2) for v in e) for k, e in ext.items()})
print("PROPS v1: houses, fence x", len(FENCES), "swing", list(PIVOTS), "shovel len", round(SHOVEL_LEN, 2))
