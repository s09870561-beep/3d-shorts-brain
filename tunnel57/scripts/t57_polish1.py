exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math, random
from mathutils import Vector
random.seed(5)
O = bpy.data.objects
sc = bpy.context.scene

# 1. outlines follow their parent's visibility (drivers)
for o in O:
    if o.name.endswith("_ol") and o.parent:
        for p in ("hide_render", "hide_viewport"):
            try:
                o.driver_remove(p)
            except Exception:
                pass
            d = o.driver_add(p).driver; d.type = 'SCRIPTED'
            v = d.variables.new(); v.name = "h"; v.targets[0].id = o.parent; v.targets[0].data_path = p
            d.expression = "h"

# 2. deeper / wider ground + slabs
def stretch(name, xmin=None, xmax=None, zmin=None, ymax=None):
    me = O[name].data
    for v in me.vertices:
        if xmin is not None and v.co.x < -10: v.co.x = xmin
        if xmax is not None and v.co.x > 10: v.co.x = xmax
        if zmin is not None and v.co.z < -10: v.co.z = zmin
        if ymax is not None and v.co.y > 10: v.co.y = ymax
    me.update()
stretch("Ground", -160, 170, -90, 90)
stretch("Street_West", -160, None, None, 90)
stretch("Yard_East", None, 170, None, 90)
stretch("DeathStrip", None, None, None, 90)

# skyline: rows of background buildings (both sides) to fill the horizon
SK = clear_coll("Skyline")
pl = [bpy.data.materials[m] for m in ("PlasterWest", "PlasterEast", "PlasterEast2")]
win_w = bpy.data.materials["WindowWarm"]; win_d = bpy.data.materials["WindowDim"]; roof = bpy.data.materials["RoofSlate"]
def block(x0, x1, y0, h):
    b = box("BG_Block", x0, x1, y0, y0 + 10, 0, h, random.choice(pl), SK)
    box("BG_Roof", x0 - 0.2, x1 + 0.2, y0 - 0.2, y0 + 10, h, h + 0.4, roof, SK)
    for z in [2.0 + 3.2 * i for i in range(int(h / 3.2) - 1)]:
        for x in [x0 + 1.4 + 2.6 * j for j in range(int((x1 - x0 - 1.5) / 2.6))]:
            if random.random() < 0.55:
                box("BG_Win", x - 0.55, x + 0.55, y0 - 0.05, y0 + 0.02, z - 0.75, z + 0.75, win_w if random.random() < 0.45 else win_d, SK)
for row, y in enumerate((28, 46, 66)):
    x = -150
    while x < 160:
        w = random.uniform(12, 22)
        if not (-6 < x < 22 and row == 0):
            block(x, x + w - 0.6, y + random.uniform(-2, 2), random.uniform(12, 22) + row * 4)
        x += w
# TV tower silhouette far away (Fernsehturm motif, East)
tvm = bpy.data.materials["TrimDark"]
box("TV_Shaft", 59, 61, 120, 122, 0, 90, tvm, SK)
me = bpy.data.meshes.new("TV_Ball"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=5); bm.to_mesh(me); bm.free(); me.materials.append(tvm)
tb = bpy.data.objects.new("TV_Ball", me); SK.objects.link(tb); tb.location = (60, 121, 92)
box("TV_Spire", 59.7, 60.3, 120.7, 121.3, 96, 118, tvm, SK)

# 3. mood grade: deeper dusk
sc.view_settings.exposure = -0.35
for n, c in (("PlasterWest", (0.48, 0.38, 0.29)), ("PlasterEast", (0.36, 0.35, 0.33)), ("PlasterEast2", (0.42, 0.34, 0.27))):
    mx = next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == 'MIX')
    mx.inputs[6].default_value = (*[v * 0.9 for v in c], 1); mx.inputs[7].default_value = (*[min(1, v * 1.1) for v in c], 1)
ds = bpy.data.materials["sand_03"].node_tree
mul = [n for n in ds.nodes if n.type == 'MIX' and n.blend_type == 'MULTIPLY']
if mul: mul[0].inputs[7].default_value = (0.8, 0.7, 0.58, 1)
bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
fc = [f for f in fcurves(sc.world.node_tree) if 'Strength' in f.data_path or 'default_value' in f.data_path]
for f_ in fc:
    for k in f_.keyframe_points:
        k.co[1] *= 0.75; k.handle_left[1] *= 0.75; k.handle_right[1] *= 0.75

# 4. family as silhouettes in a big warm window
fw = O["FamilyWindow"]; me = fw.data
for v in me.vertices:
    v.co.x = 46.3 if v.co.x < 47.8 else 49.3
    v.co.z = 7.0 if v.co.z < 8.3 else 9.9
sil = mat("Silhouette", (0.02, 0.015, 0.012), 0.9)
for i in range(3):
    root = O[f"Family{i}"]; root.location.y = 8.86; root.location.x = 47.2 + i * 0.75
    for ch in root.children_recursive:
        if ch.type == 'MESH':
            ch.data.materials.clear(); ch.data.materials.append(sil)
fr = box("FamilyWindow_Frame", 46.15, 49.45, 8.8, 8.95, 6.85, 7.0, bpy.data.materials["TrimDark"], O["FamilyWindow"].users_collection[0])
box("FamilyWindow_Bar", 47.75, 47.85, 8.84, 8.9, 7.0, 9.9, bpy.data.materials["TrimDark"], O["FamilyWindow"].users_collection[0])
lamp = bpy.data.lights.new("FamilyLamp", 'POINT'); lamp.energy = 120; lamp.color = (1, 0.65, 0.35)
lo = bpy.data.objects.new("FamilyLamp", lamp); coll("World").objects.link(lo); lo.location = (47.8, 9.6, 9.0)

# 5. subtler searchlight beam
bm_ = bpy.data.materials["BeamFake"]; b = next(n for n in bm_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Alpha'].default_value = 0.035; b.inputs['Emission Strength'].default_value = 0.6

# 6. bigger finale title, higher in frame
tt = O["Title_Tunnel57"]; tt.data.size = 9.0; tt.location = (2.0, -4.0, 13.5)
ol = O.get("Title_Tunnel57_ol")
if ol: ol.data.size = 9.0; ol.data.offset = 0.5
sc.frame_set(1)
bpy.ops.wm.save_mainfile()
print("polish1 ok")
