exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math, random
random.seed(57)
WD = clear_coll("World")
FONT = bpy.data.fonts.get("seguibl") or bpy.data.fonts.load(r"C:\Windows\Fonts\seguibl.ttf")

# ---------------- materials
def noisy(name, base, var=0.08, rough=0.85, bump=0.2, scale=8):
    m = mat(name, base, rough)
    t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*[c * (1 - var) for c in base[:3]], 1); mx.inputs[7].default_value = (*[min(1, c * (1 + var)) for c in base[:3]], 1)
    t.links.new(nz.outputs['Fac'], mx.inputs[0]); t.links.new(mx.outputs[2], b.inputs['Base Color'])
    bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
    t.links.new(nz.outputs['Fac'], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

M_CONC = noisy("WallConcrete", (0.55, 0.54, 0.50), 0.12, 0.9, 0.35, 14)
M_PLAST_W = noisy("PlasterWest", (0.62, 0.50, 0.38), 0.1, 0.85, 0.2, 6)
M_PLAST_E = noisy("PlasterEast", (0.46, 0.44, 0.40), 0.14, 0.9, 0.3, 5)
M_PLAST_E2 = noisy("PlasterEast2", (0.52, 0.42, 0.33), 0.14, 0.9, 0.3, 5)
M_ROOF = noisy("RoofSlate", (0.16, 0.15, 0.15), 0.1, 0.7, 0.2, 20)
M_TRIM = mat("TrimDark", (0.12, 0.11, 0.10), 0.6)
M_GLASS_WARM = mat("WindowWarm", (0.2, 0.12, 0.05), 0.3, emit=(1.0, 0.62, 0.28), estr=6.0)
M_GLASS_DIM = mat("WindowDim", (0.04, 0.05, 0.07), 0.08)
M_GLASS_COOL = mat("WindowCool", (0.05, 0.07, 0.1), 0.3, emit=(0.55, 0.7, 1.0), estr=1.2)
M_WOOD = noisy("WoodOld", (0.30, 0.19, 0.10), 0.2, 0.8, 0.5, 30)
M_BRICK = mat("BasementBrick", (0.35, 0.15, 0.09), 0.9)
t = M_BRICK.node_tree; bk = t.nodes.new('ShaderNodeTexBrick'); b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
bk.inputs['Color1'].default_value = (0.38, 0.16, 0.09, 1); bk.inputs['Color2'].default_value = (0.28, 0.12, 0.07, 1); bk.inputs['Mortar'].default_value = (0.5, 0.47, 0.42, 1)
bk.inputs['Scale'].default_value = 1.0; bk.inputs['Brick Width'].default_value = 0.25; bk.inputs['Row Height'].default_value = 0.075; bk.inputs['Mortar Size'].default_value = 0.012
tcb = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tcb.outputs['Object'], bk.inputs['Vector']); t.links.new(bk.outputs['Color'], b.inputs['Base Color'])
M_STEEL = mat("SteelRust", (0.18, 0.12, 0.09), 0.6, 0.7)
M_LAMP = mat("LampSodium", (1, 0.7, 0.3), 0.3, emit=(1.0, 0.62, 0.25), estr=25)
M_SIGN = mat("SignGlow", (1, 0.9, 0.7), 0.3, emit=(1.0, 0.85, 0.55), estr=4)


def building(name, x0, x1, y0, depth, floors, fh, mat_wall, win_w=1.2, win_h=1.6, cols=None, lit=0.4, ground_shop=False):
    H = floors * fh
    o = box(name, x0, x1, y0, y0 + depth, 0, H, mat_wall, WD)
    box(name + "_Cornice", x0 - 0.15, x1 + 0.15, y0 - 0.2, y0 + depth, H - 0.25, H + 0.05, M_TRIM, WD)
    # pitched roof along X
    me = bpy.data.meshes.new(name + "_Roof"); bm = bmesh.new()
    p = [(x0 - .2, y0 - .3, H), (x1 + .2, y0 - .3, H), (x1 + .2, y0 + depth / 2, H + 3.2), (x0 - .2, y0 + depth / 2, H + 3.2),
         (x0 - .2, y0 + depth + .3, H), (x1 + .2, y0 + depth + .3, H)]
    v = [bm.verts.new(q) for q in p]
    bm.faces.new([v[0], v[1], v[2], v[3]]); bm.faces.new([v[3], v[2], v[5], v[4]])
    bm.faces.new([v[0], v[3], v[4]]); bm.faces.new([v[1], v[5], v[2]])
    bm.to_mesh(me); bm.free(); r = bpy.data.objects.new(name + "_Roof", me); WD.objects.link(r); me.materials.append(M_ROOF)
    sol = r.modifiers.new("s", 'SOLIDIFY'); sol.thickness = 0.15
    ncol = cols or max(2, int((x1 - x0) / 2.6))
    for f in range(floors):
        if f == 0 and ground_shop:
            continue
        for c in range(ncol):
            x = x0 + (c + 0.5) * (x1 - x0) / ncol
            z = f * fh + fh * 0.52
            m = M_GLASS_WARM if random.random() < lit else (M_GLASS_COOL if random.random() < 0.15 else M_GLASS_DIM)
            box(f"{name}_Win", x - win_w / 2, x + win_w / 2, y0 - 0.06, y0 + 0.05, z - win_h / 2, z + win_h / 2, m, WD)
            box(f"{name}_Sill", x - win_w / 2 - .1, x + win_w / 2 + .1, y0 - 0.16, y0 + 0.02, z - win_h / 2 - .1, z - win_h / 2, M_TRIM, WD)
    return o, H

# ---------------- WEST: bakery + neighbours on Bernauer Strasse
bak, H = building("Bakery", -42, -25, 1.2, 12, 4, 3.4, M_PLAST_W, lit=0.55, ground_shop=True)
for x in (-39.6, -35.0, -28.6):
    box("Bakery_Shopwin", x - 1.6, x + 1.6, 1.13, 1.25, 0.6, 2.9, M_GLASS_WARM, WD)
box("Bakery_Door", -32.6, -31.2, 1.13, 1.25, 0.0, 2.6, M_WOOD, WD)
box("Bakery_SignBoard", -40.5, -26.5, 1.0, 1.15, 3.0, 3.75, M_TRIM, WD)
txt = bpy.data.curves.new("SignText", 'FONT'); txt.body = "BÄCKEREI"; txt.font = FONT; txt.size = 0.62; txt.align_x = 'CENTER'; txt.extrude = 0.02
so = bpy.data.objects.new("Bakery_Sign", txt); WD.objects.link(so); so.location = (-33.5, 0.98, 3.17); so.rotation_euler = (math.radians(90), 0, 0); txt.materials.append(M_SIGN)
building("WestHouse_A", -60, -42.4, 1.2, 12, 5, 3.3, M_PLAST_E2, lit=0.45)
building("WestHouse_B", -78, -60.4, 1.2, 12, 4, 3.5, M_PLAST_W, lit=0.4)
# basement interior: brick back wall + side walls, ceiling beams, floor
box("Basement_Back", -40, -26.5, 8.6, 9.0, -3.4, 0, M_BRICK, WD)
box("Basement_WallL", -40.0, -39.6, 0.0, 9, -3.4, 0, M_BRICK, WD)
box("Basement_WallR", -26.9, -26.5, 0.0, 9, -3.4, 0, M_BRICK, WD)
box("Basement_Floor", -40, -26.5, 0.0, 9, -3.45, -3.38, M_CONC, WD)
for x in range(-39, -26, 2):
    box("Basement_Joist", x - .12, x + .12, 0.0, 9, -0.45, -0.18, M_WOOD, WD)
# street lamps west (imported later)

# ---------------- THE WALL + DEATH STRIP (runs along Y)
for y in [i * 1.22 for i in range(0, 34)]:
    box("Wall_Panel", -2.9, -2.6, y, y + 1.2, 0, 3.55, M_CONC, WD, bevel=0.02)
    box("Wall_Foot", -2.6, -1.4, y, y + 1.2, 0, 0.18, M_CONC, WD)
pipe = bpy.data.meshes.new("Wall_Pipe")
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.33, radius2=0.33, depth=41.5); bm.to_mesh(me := pipe); bm.free()
po = bpy.data.objects.new("Wall_Pipe", pipe); WD.objects.link(po); po.location = (-2.75, 20.75, 3.85); po.rotation_euler = (math.radians(90), 0, 0); pipe.materials.append(M_CONC)
# patrol road + lamps along the strip
box("PatrolRoad", 7.5, 11.0, 0, 45, 0.0, 0.05, M_CONC, WD)
for y in (2.0, 10.0, 18.0, 26.0, 34.0):
    box("StripLamp_Pole", 4.4, 4.6, y, y + 0.2, 0, 6.5, M_STEEL, WD)
    box("StripLamp_Arm", 4.5, 6.0, y, y + 0.2, 6.3, 6.45, M_STEEL, WD)
    box("StripLamp_Head", 5.6, 6.4, y - 0.1, y + 0.3, 6.1, 6.32, M_LAMP, WD)
    ld = bpy.data.lights.new("StripLampLight", 'SPOT'); ld.energy = 900; ld.color = (1, 0.65, 0.3); ld.spot_size = math.radians(110); ld.spot_blend = 0.6
    lo = bpy.data.objects.new("StripLampLight", ld); WD.objects.link(lo); lo.location = (6.0, y + 0.1, 6.0)
# tank traps (Czech hedgehogs)
def hedgehog(x, y):
    for rx, rz in ((54.7, 45), (54.7, 165), (54.7, 285)):
        b_ = box("TankTrap", -0.08, 0.08, -0.08, 0.08, -1.0, 1.0, M_STEEL, WD)
        b_.location = (x, y, 0.62); b_.rotation_euler = (math.radians(rx), 0, math.radians(rz))
for y in (1.6, 4.4, 7.2, 10.0, 12.8):
    hedgehog(1.6, y); hedgehog(14.5, y + 1.3)
# watchtower
box("Tower_Shaft", 11.6, 13.6, 5.0, 7.0, 0, 9.0, M_CONC, WD, 0.03)
box("Tower_Cabin", 11.0, 14.2, 4.4, 7.6, 9.0, 11.2, M_CONC, WD, 0.03)
for (x0, x1, y0, y1) in ((10.98, 11.02, 4.8, 7.2), (14.18, 14.22, 4.8, 7.2), (11.4, 13.8, 4.38, 4.42)):
    box("Tower_Glass", x0, x1, y0, y1, 9.6, 10.7, M_GLASS_WARM, WD)
box("Tower_Roof", 10.8, 14.4, 4.2, 7.8, 11.2, 11.45, M_TRIM, WD)
box("Tower_Search", 12.3, 12.9, 4.0, 4.4, 11.45, 11.9, M_LAMP, WD)
# hinterland wall
for y in [i * 1.5 for i in range(0, 28)]:
    box("HinterWall", 20.9, 21.2, y, y + 1.48, 0, 2.9, M_PLAST_E, WD)

# ---------------- EAST: backyard + outhouse + tenement
ten, HE = building("Tenement_East", 40.0, 64.0, 9.0, 12, 5, 3.2, M_PLAST_E, lit=0.35)
building("Tenement_East2", 22.0, 39.6, 14.0, 10, 4, 3.2, M_PLAST_E2, lit=0.25)
# family window (where 'your family' waits) - extra bright, hero window
box("FamilyWindow", 47.0, 48.6, 8.93, 9.02, 7.4, 9.2, M_GLASS_WARM, WD)
# outhouse (Plumpsklo) over the exit shaft
OH = coll("Outhouse", WD)
ox0, ox1, oy0, oy1 = 35.0, 37.5, 0.9, 3.3
box("Outhouse_Back", ox0, ox1, oy1 - 0.08, oy1, 0, 2.4, M_WOOD, OH)
box("Outhouse_L", ox0, ox0 + 0.08, oy0, oy1, 0, 2.4, M_WOOD, OH)
box("Outhouse_R", ox1 - 0.08, ox1, oy0, oy1, 0, 2.4, M_WOOD, OH)
rf = box("Outhouse_Roof", ox0 - 0.2, ox1 + 0.2, oy0 - 0.25, oy1 + 0.2, 2.4, 2.55, M_WOOD, OH); rf.rotation_euler.x = math.radians(-6)
box("Outhouse_Seat", ox0 + 0.08, ox1 - 0.08, oy1 - 0.9, oy1 - 0.08, 0, 0.55, M_WOOD, OH)
door = box("Outhouse_Door", 0, 2.34, -0.06, 0.0, 0.02, 2.3, M_WOOD, OH)
door.location = (ox0 + 0.08, oy0, 0)    # hinge at left edge -> rotate around Z to open
heart = bpy.data.curves.new("HeartCut", 'FONT'); heart.body = "♥"; heart.font = bpy.data.fonts.load(r"C:\Windows\Fonts\seguisym.ttf") if os.path.exists(r"C:\Windows\Fonts\seguisym.ttf") else FONT
heart.size = 0.35; heart.align_x = 'CENTER'
ho = bpy.data.objects.new("Outhouse_Heart", heart); OH.objects.link(ho); ho.parent = door; ho.location = (1.17, -0.07, 1.85); ho.rotation_euler = (math.radians(90), 0, 0)
heart.materials.append(M_GLASS_WARM)
# east yard lamp + washing line posts
box("Yard_Pole", 28.0, 28.12, 2.0, 2.12, 0, 4.0, M_WOOD, WD)
bpy.ops.wm.save_mainfile()
print("world ok", len(WD.all_objects))
