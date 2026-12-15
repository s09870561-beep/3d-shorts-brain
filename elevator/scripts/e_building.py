"""Cutaway office tower + elevator shaft + car rig + pit + machine room.
Axes: x = screen left/right, y = depth (camera at -y looking +y), z = up. Cut plane at y = -SHAFT_Y."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data
SX = 1.75                      # shaft inner half-width
SY0, SY1 = -1.25, 1.25         # shaft inner y (front is the cut)
WT = 0.25                      # wall thickness
BX = 11.0                      # building half-width
BY1 = 8.0                      # back facade
TOP = N_FLOORS * FLOOR_H       # 36 m roof
CAR_X, CAR_Y = -0.35, 0.08
CAR_S = 1.28
CAR_OX = 0.145                 # BK car mesh is off-centre in x

B = clear_coll("Building")
SH = clear_coll("Shaft")
LD = clear_coll("Landings")

# ---------------------------------------------------------------- materials
def noisy(name, col, rough=0.85, amt=0.08, scale=6.0, bump=0.15, metal=0.0):
    m = D.materials.get(name) or D.materials.new(name)
    m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    o = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0], o.inputs[0])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    tc = t.nodes.new('ShaderNodeTexCoord')
    nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    t.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*[c * (1 - amt) for c in col], 1); mx.inputs[7].default_value = (*[min(1, c * (1 + amt)) for c in col], 1)
    t.links.new(nz.outputs['Fac'], mx.inputs[0]); t.links.new(mx.outputs[2], b.inputs['Base Color'])
    if bump:
        n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 60; t.links.new(tc.outputs['Object'], n2.inputs['Vector'])
        bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        t.links.new(n2.outputs['Fac'], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

M_CUT = noisy("E_CutFace", PAL["bone"], 0.85, 0.05, 4, 0.08)
M_SLABTOP = noisy("E_Carpet", (0.16, 0.18, 0.21), 0.95, 0.10, 30, 0.25)
M_CEIL = noisy("E_Ceiling", (0.82, 0.82, 0.80), 0.9, 0.03, 3, 0.0)
M_SHAFT = noisy("E_ShaftWall", PAL["shaft"], 0.9, 0.12, 3, 0.3)
M_PIT = noisy("E_PitConcrete", (0.20, 0.21, 0.22), 0.95, 0.15, 4, 0.4)
M_STEEL = mat("E_Steel", (0.62, 0.64, 0.66), 0.32, 1.0)
M_DARKSTEEL = mat("E_DarkSteel", (0.12, 0.13, 0.14), 0.45, 1.0)
M_GUN = mat("E_Gunmetal", PAL["gunmetal"], 0.5, 0.6)
M_CABLE = mat("E_Cable", (0.25, 0.26, 0.27), 0.35, 1.0)
M_YEL = mat("E_SafetyYellow", (0.9, 0.62, 0.02), 0.5)
M_NUM = mat("E_FloorNumber", (0.95, 0.95, 0.92), 0.6, emit=(1, 1, 1), estr=0.15)
M_LIGHT = mat("E_CeilLight", (1, 1, 1), 0.5, emit=(1.0, 0.97, 0.92), estr=6.0)
M_GLASS = mat("E_FacadeGlass", (0.55, 0.72, 0.85), 0.15, 0.0, alpha=0.28)
M_INWALL = noisy("E_InteriorWall", (0.86, 0.85, 0.82), 0.9, 0.03, 3, 0.0)

# ---------------------------------------------------------------- floors / slabs
for n in range(0, N_FLOORS + 1):
    z = n * FLOOR_H
    for side, (xa, xb) in (("L", (-BX, -SX - WT)), ("R", (SX + WT, BX))):
        box(f"Slab_{n:02d}_{side}", xa, xb, SY0, BY1, z - 0.32, z - 0.02, M_CUT, B)
        if n < N_FLOORS:
            box(f"Carpet_{n:02d}_{side}", xa, xb, SY0 + 0.02, BY1, z - 0.02, z, M_SLABTOP, B)
        if n > 0:
            # ceiling + light strips under the slab (visible from the floor below)
            box(f"Ceil_{n:02d}_{side}", xa, xb, SY0 + 0.02, BY1, z - 0.42, z - 0.32, M_CEIL, B)
            for k, xc in enumerate([xa + (xb - xa) * f for f in (0.25, 0.5, 0.75)]):
                box(f"Lamp_{n:02d}_{side}{k}", xc - 0.6, xc + 0.6, 1.0, 5.5, z - 0.45, z - 0.42, M_LIGHT, B)
# pit floor slab under the whole building
box("Ground_Slab", -BX, BX, SY0, BY1, -0.32 + 0.0 - 0.0, -0.02, M_CUT, B).name = "Ground_Lobby"
D.objects["Ground_Lobby"].location.z = 0  # lobby floor at z=0 (already covered by Slab_00) -> keep as base
D.objects.remove(D.objects["Ground_Lobby"], do_unlink=True)
box("Foundation_L", -BX, -SX - WT, SY0, BY1, PIT_Z - 1.2, -0.32, M_PIT, B)
box("Foundation_R", SX + WT, BX, SY0, BY1, PIT_Z - 1.2, -0.32, M_PIT, B)
box("Foundation_Pit", -SX - WT, SX + WT, SY0, BY1, PIT_Z - 1.2, PIT_Z - 0.3, M_PIT, B)
box("Foundation_Back", -SX - WT, SX + WT, SY1 + WT, BY1, PIT_Z - 0.3, -0.32, M_PIT, B)
# roof parapet
box("Roof_Parapet_L", -BX, -SX - WT, SY0, BY1, TOP, TOP + 0.9, M_CUT, B)
box("Roof_Parapet_R", SX + WT, BX, SY0, BY1, TOP, TOP + 0.9, M_CUT, B)
# columns at the cut + facade
for xc in (-BX + 0.25, -6.2, 6.2, BX - 0.25):
    box(f"Col_{xc:+.0f}", xc - 0.25, xc + 0.25, SY0, SY0 + 0.5, 0, TOP, M_CUT, B)
# back facade: mullions + glass
for n in range(N_FLOORS):
    z = n * FLOOR_H
    for side, (xa, xb) in (("L", (-BX, -SX - WT)), ("R", (SX + WT, BX))):
        box(f"Glass_{n:02d}_{side}", xa, xb, BY1 - 0.05, BY1, z, z + FLOOR_H - 0.32, M_GLASS, B)
        nm = int((xb - xa) / 1.5)
        for i in range(nm + 1):
            xm = xa + i * (xb - xa) / nm
            box(f"Mull_{n:02d}_{side}{i}", xm - 0.04, xm + 0.04, BY1 - 0.1, BY1 + 0.02, z, z + FLOOR_H - 0.32, M_GUN, B)
# outer side walls (end of building) so the cut reads as a solid box
box("EndWall_L", -BX - 0.3, -BX, SY0, BY1, PIT_Z - 1.2, TOP + 0.9, M_CUT, B)
box("EndWall_R", BX, BX + 0.3, SY0, BY1, PIT_Z - 1.2, TOP + 0.9, M_CUT, B)

# ---------------------------------------------------------------- shaft
MR0, MR1 = TOP, TOP + 4.2          # machine room z
box("Shaft_Wall_L", -SX - WT, -SX, SY0, SY1 + WT, PIT_Z, MR1, M_SHAFT, SH)
box("Shaft_Wall_R", SX, SX + WT, SY0, SY1 + WT, PIT_Z, MR1, M_SHAFT, SH)
box("Shaft_Wall_Back", -SX - WT, SX + WT, SY1, SY1 + WT, PIT_Z, MR1, M_SHAFT, SH)
# cut-face caps on the front edge of the shaft walls
box("Shaft_Cap_L", -SX - WT, -SX, SY0 - 0.01, SY0 + 0.01, PIT_Z, MR1, M_CUT, SH)
box("Shaft_Cap_R", SX, SX + WT, SY0 - 0.01, SY0 + 0.01, PIT_Z, MR1, M_CUT, SH)
box("Pit_Floor", -SX, SX, SY0, SY1, PIT_Z - 0.3, PIT_Z, M_PIT, SH)
# machine room shell (roof + floor slab with cable holes left implicit)
box("MR_Floor", -SX - WT, SX + WT, SY0, SY1 + WT, MR0 + 0.6, MR0 + 0.9, M_CUT, SH)
box("MR_Roof", -SX - WT - 0.6, SX + WT + 0.6, SY0, SY1 + WT, MR1, MR1 + 0.3, M_CUT, SH)
box("MR_Wall_L", -SX - WT - 0.6, -SX - WT, SY0, SY1 + WT, TOP + 0.9, MR1, M_CUT, SH)
box("MR_Wall_R", SX + WT, SX + WT + 0.6, SY0, SY1 + WT, TOP + 0.9, MR1, M_CUT, SH)

# guide rails (T-section) for car (left & right of car) and counterweight
def rail(name, x, y, facing):
    o1 = box(name + "_web", x - 0.012, x + 0.012, y - 0.06, y + 0.06, PIT_Z, MR0 + 0.6, M_STEEL, SH)
    xb = x - facing * 0.05
    o2 = box(name + "_base", xb - 0.01, xb + 0.01, y - 0.07, y + 0.07, PIT_Z, MR0 + 0.6, M_STEEL, SH)
    return o1, o2
CW_X = 1.28
rail("Rail_CarL", CAR_X - CAR_S * 0.81 - 0.1, CAR_Y - 0.15, -1)
rail("Rail_CarR", CAR_X + CAR_S * 0.81 + 0.1, CAR_Y - 0.15, +1)
rail("Rail_CW_F", CW_X, -0.55, 0); rail("Rail_CW_B", CW_X, 0.55, 0)
# rail brackets every 2.5 m
for i in range(int((MR0 - PIT_Z) / 2.5)):
    z = PIT_Z + 0.8 + i * 2.5
    box(f"Brk_L{i}", -SX, CAR_X - CAR_S * 0.81 - 0.08, CAR_Y - 0.22, CAR_Y - 0.08, z, z + 0.08, M_DARKSTEEL, SH)

# floor numbers painted on the back wall (right strip, behind counterweight) + left strip
FONT = D.fonts.load(r"C:\Windows\Fonts\ariblk.ttf", check_existing=True)
for n in range(0, N_FLOORS + 1):
    lab = "L" if n == 0 else str(n)
    for k, (xc, sz) in enumerate(((CW_X, 0.62),)):
        cu = D.curves.new(f"FloorNum_{n}_{k}", 'FONT'); cu.body = lab; cu.font = FONT; cu.size = sz
        cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.004
        ob = D.objects.new(f"FloorNum_{n:02d}_{k}", cu); SH.objects.link(ob)
        ob.location = (xc, SY1 - 0.01, n * FLOOR_H + 2.05); ob.rotation_euler = (math.radians(90), 0, 0)
        cu.materials.append(M_NUM)
    # floor level stripe (yellow/black edge marking at each landing sill)
    box(f"Sill_{n:02d}", -SX, SX, SY1 - 0.06, SY1, n * FLOOR_H - 0.02, n * FLOOR_H + 0.03, M_YEL, SH)

# pit spring buffers
def spring(name, x, y, z0, h, r=0.16, turns=7, wire=0.025):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = wire; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); N = turns * 24; sp.points.add(N - 1)
    for i in range(N):
        a = i / 24 * 2 * math.pi; sp.points[i].co = (x + r * math.cos(a), y + r * math.sin(a), z0 + h * i / (N - 1), 1)
    ob = D.objects.new(name, cu); SH.objects.link(ob); cu.materials.append(M_YEL); return ob
for i, xb in enumerate((CAR_X - 0.55, CAR_X + 0.55)):
    box(f"Buffer_Base{i}", xb - 0.25, xb + 0.25, CAR_Y - 0.25, CAR_Y + 0.25, PIT_Z, PIT_Z + 0.12, M_DARKSTEEL, SH)
    spring(f"Buffer_Spring{i}", xb, CAR_Y, PIT_Z + 0.12, 0.85)
    box(f"Buffer_Cap{i}", xb - 0.2, xb + 0.2, CAR_Y - 0.2, CAR_Y + 0.2, PIT_Z + 0.97, PIT_Z + 1.05, M_DARKSTEEL, SH)
spring("Buffer_Spring_CW", CW_X, 0, PIT_Z + 0.12, 0.6, r=0.14)

# ---------------------------------------------------------------- landing doors (from the BlenderKit elevator)
src = D.collections["ASSET_Elevator_BK"]
root = D.objects["elevator"]
root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0); root.scale = (1, 1, 1)
bpy.context.view_layer.update()
landing_src = [o for o in src.all_objects if o.name.startswith("floor_")]
# landing hardware in car-local space -> rotate 180 about z, scale, offset to shaft
Mcar = Matrix.Translation((CAR_X + CAR_OX, CAR_Y, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(CAR_S, 4)
for n in range(0, N_FLOORS):
    for o in landing_src:
        d = o.copy(); d.data = o.data  # linked mesh
        d.parent = None
        d.matrix_world = Matrix.Translation((0, 0, n * FLOOR_H)) @ Mcar @ (root.matrix_world.inverted() @ o.matrix_world)
        d.name = f"Land_{n:02d}_{o.name}"
        LD.objects.link(d)
        for c in d.constraints: d.constraints.remove(c)
        d.animation_data_clear()

# ---------------------------------------------------------------- car rig
CAR = coll("Car")
for o in list(CAR.objects):
    if o.name.startswith(("Car_", "CW_", "Counterweight", "SafetyGear_")):
        D.objects.remove(o, do_unlink=True)
rig = D.objects.get("CarRig") or D.objects.new("CarRig", None)
if rig.name not in CAR.objects: CAR.objects.link(rig)
rig.empty_display_type = 'ARROWS'; rig.empty_display_size = 1.2
rig.location = (CAR_X, CAR_Y, CAR_START_FLOOR * FLOOR_H)
car_parts = [o for o in src.all_objects if not o.name.startswith(("floor_", "elevator_Shaft"))]
for o in car_parts:
    if o.name not in CAR.objects: CAR.objects.link(o)
root.parent = rig
root.matrix_parent_inverse = Matrix.Identity(4)
root.location = (CAR_OX, 0, 0); root.rotation_euler = (0, 0, math.pi); root.scale = (CAR_S,) * 3
# cut away the car wall facing the camera (-y)
for n in ("elevator_car_wall_par_7", "elevator_car_wall_par_2", "elevator_car_part_4"):
    D.objects[n].hide_render = True; D.objects[n].hide_set(True)
# car exterior frame (crosshead + sling + safety-gear blocks) — simple steel members around the cabin
def child_box(name, *a, m=M_DARKSTEEL):
    o = box(name, *a, m, CAR); o.parent = rig; return o
hw = CAR_S * 0.82; hd = CAR_S * 0.62; ht = CAR_S * 2.17
child_box("Car_Crosshead", -hw - 0.08, hw + 0.08, -0.12, 0.12, ht + 0.02, ht + 0.22)
child_box("Car_Plank", -hw - 0.08, hw + 0.08, -0.12, 0.12, -0.22, -0.02)
child_box("Car_Stile_L", -hw - 0.08, -hw - 0.0, -0.12, 0.12, -0.22, ht + 0.22)
child_box("Car_Stile_R", hw, hw + 0.08, -0.12, 0.12, -0.22, ht + 0.22)
for s in (-1, 1):
    child_box(f"SafetyGear_{'L' if s < 0 else 'R'}", s * (hw + 0.08) - 0.06, s * (hw + 0.08) + 0.06, -0.2, -0.05, -0.3, 0.0, m=M_YEL)
# hitch plate where the ropes attach
child_box("Car_Hitch", -0.35, 0.15, -0.1, 0.1, ht + 0.22, ht + 0.3)

# counterweight
cwo = box("Counterweight", CW_X - 0.22, CW_X + 0.22, -0.45, 0.45, 0, 2.6, M_DARKSTEEL, CAR)
for i in range(9):
    box(f"CW_Plate{i}", CW_X - 0.23, CW_X + 0.23, -0.44, 0.44, 0.2 + i * 0.25, 0.2 + i * 0.25 + 0.03, M_GUN, CAR).parent = cwo
print("building done; car rig at", tuple(rig.location))
