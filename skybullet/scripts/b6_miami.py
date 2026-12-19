# 1919 Miami vertical-fire tower (Hatcher's Notebook): ~10 ft platform on piles in a calm inlet, machine gun in a frame
# pointing straight up, thin armour-plate shield over the men, a pail of water beside the gun, rowboat alongside, a lower platform.
# Built far out to sea at MO so it never meets the city; own calm turquoise water disc + pine shoreline.
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix
D = bpy.data; rng = np.random.default_rng(19)
MO = V((0.0, 20000.0, -18.55))          # water level at the tower
S2 = D.collections["02_Sets"]
for o in [o for o in D.objects if o.name.startswith("MI_")]: D.objects.remove(o)

def mat(name):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes.new, nt.links.new
def box(name, c, s, mat_, rot=0.0, coll=S2, bevel=.012):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); coll.objects.link(o); o.location = MO + V(c); o.scale = s; o.rotation_euler = (0, 0, rot)
    if bevel: b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    me.materials.append(mat_); return o
def cyl(name, c, r, h, mat_, coll=S2, seg=12):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h); me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); coll.objects.link(o); o.location = MO + V(c); me.materials.append(mat_)
    for p in me.polygons: p.use_smooth = True
    return o

# ---- materials
def wood(name, c0, c1, rough=(.6, .88)):
    m, nt, N, L = mat(name); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 9, 9); L(tc.outputs["Object"], mp.inputs[0])
    wv = N("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.6; wv.inputs["Distortion"].default_value = 7; wv.inputs["Detail"].default_value = 4; L(mp.outputs[0], wv.inputs["Vector"])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30; L(tc.outputs["Object"], nz.inputs["Vector"])
    mx = N("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; L(wv.outputs["Fac"], mx.inputs[0]); mx.inputs[1].default_value = .7; L(nz.outputs["Fac"], mx.inputs[2])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].color = (*c1, 1); L(mx.outputs[0], cr.inputs[0]); L(cr.outputs[0], bs.inputs["Base Color"])
    rg = N("ShaderNodeMapRange"); rg.inputs[3].default_value = rough[0]; rg.inputs[4].default_value = rough[1]; L(nz.outputs["Fac"], rg.inputs[0]); L(rg.outputs[0], bs.inputs["Roughness"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .2; L(mx.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"]); return m
M_PINE = wood("M_MI_Pine", (.70, .55, .36), (.50, .34, .19))
M_PILE = wood("M_MI_Pile", (.36, .29, .22), (.20, .16, .12), (.75, .92))
m, nt, N, L = mat("M_MI_Steel"); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
bs.inputs["Base Color"].default_value = (.20, .21, .21, 1); bs.inputs["Metallic"].default_value = .85
nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 8; nz.inputs["Detail"].default_value = 8; rg = N("ShaderNodeMapRange"); rg.inputs[3].default_value = .42; rg.inputs[4].default_value = .78
L(nz.outputs["Fac"], rg.inputs[0]); L(rg.outputs[0], bs.inputs["Roughness"]); M_STEEL = m
m, nt, N, L = mat("M_MI_Water"); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
bs.inputs["Base Color"].default_value = (.05, .28, .30, 1); bs.inputs["Roughness"].default_value = .05; bs.inputs["IOR"].default_value = 1.33
tc = N("ShaderNodeTexCoord"); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .6; nz.inputs["Detail"].default_value = 6; L(tc.outputs["Object"], nz.inputs["Vector"])
nz2 = N("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 7; nz2.inputs["Detail"].default_value = 4; L(tc.outputs["Object"], nz2.inputs["Vector"])
ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L(nz2.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = .3; L(nz.outputs["Fac"], ad.inputs[2])
bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .12; bp.inputs["Distance"].default_value = .05; L(ad.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], bs.inputs["Normal"]); M_WATER = m
m, nt, N, L = mat("M_MI_Sand"); out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0]); bs.inputs["Base Color"].default_value = (.76, .68, .52, 1); bs.inputs["Roughness"].default_value = .95; M_SAND = m

# ---- water disc (5 km) + shoreline ring with pines 1.2-1.8 km away (north and west), open water east
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=96, radius=6000); me = D.meshes.new("MI_water"); bm.to_mesh(me); bm.free()
w = D.objects.new("MI_water", me); S2.objects.link(w); w.location = MO; me.materials.append(M_WATER)
sv, sf = [], []
for i in range(181):
    a = math.radians(70 + i)                       # an arc of shore from NE through N and W to SW
    r0 = 650 + 120 * math.sin(i / 13) + 60 * math.sin(i / 4.1); r1 = r0 + 900
    sv += [(math.cos(a) * r0, math.sin(a) * r0, .25), (math.cos(a) * r1, math.sin(a) * r1, 1.2)]
for i in range(180): sf.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
me = D.meshes.new("MI_shore"); me.from_pydata(sv, [], sf); sh = D.objects.new("MI_shore", me); S2.objects.link(sh); sh.location = MO; me.materials.append(M_SAND)
pts = []
for i in range(2600):
    a = math.radians(rng.uniform(72, 250)); i_ = (math.degrees(a) - 70); r0 = 650 + 120 * math.sin(i_ / 13) + 60 * math.sin(i_ / 4.1)
    r = r0 + rng.uniform(25, 700); pts.append((MO.x + math.cos(a) * r, MO.y + math.sin(a) * r, MO.z + 1.0))
me = D.meshes.new("MI_pines"); me.from_pydata(pts, [], []); tp = D.objects.new("MI_pines", me); S2.objects.link(tp)
gb = D.node_groups.get("GN_Trees_big")
if gb: D.node_groups.remove(gb)
gb = D.node_groups["GN_Trees"].copy(); gb.name = "GN_Trees_big"
rs = next(n for n in gb.nodes if n.bl_idname == "FunctionNodeRandomValue" and n.data_type == "FLOAT")
[i for i in rs.inputs if i.name == "Min" and i.type == "VALUE"][0].default_value = 1.6; [i for i in rs.inputs if i.name == "Max" and i.type == "VALUE"][0].default_value = 2.8
md = tp.modifiers.new("trees", "NODES"); md.node_group = gb

# ---- tower: 4 piles, lower platform (+1.1 m), upper 10-ft deck (+3.0 m), gun frame, armour plate (+5.0 m)
P = 1.42
for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    cyl("MI_pile%d" % k, (sx * P, sy * P, 1.2), .13, 5.6, M_PILE)
    cyl("MI_post%d" % k, (sx * 1.15, sy * 1.15, 4.0), .06, 2.0, M_PINE)            # plate posts
for k, d in enumerate((-1, 1)):
    box("MI_brace%d" % k, (0, d * P, 1.6), (2 * P, .08, .16), M_PILE, bevel=.006)
box("MI_lower", (P + .9, 0, 1.1), (1.8, 2.4, .08), M_PINE)                            # lower landing on the east side
for i in range(8):
    box("MI_deck%d" % i, (0, -1.43 + i * .41, 3.0), (3.05, .39, .06), M_PINE, bevel=.005)
for k, (x, y, sx, sy) in enumerate(((0, 1.5, 3.05, .07), (0, -1.5, 3.05, .07), (1.5, 0, .07, 3.05))):
    box("MI_rail%d" % k, (x, y, 3.55), (sx, sy, .06), M_PINE, bevel=.004)
# ladder from the lower landing up to the deck
for k in range(2):
    box("MI_lad%d" % k, (P + .25, -.3 + k * .6, 2.05), (.05, .05, 1.9), M_PINE, bevel=0)
for k in range(6):
    box("MI_rung%d" % k, (P + .25, 0, 1.25 + k * .32), (.04, .6, .035), M_PINE, bevel=0)
# gun frame: a timber box the tripod sits in
box("MI_frame", (-.35, .25, 3.33), (.9, .9, .6), M_PINE, bevel=.01)
# armour plate: 2.5 m square, 6 mm, with a hole for the barrel
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.25)
me = D.meshes.new("MI_plate"); bm.to_mesh(me); bm.free()
pl = D.objects.new("MI_plate", me); S2.objects.link(pl); pl.location = MO + V((0, 0, 5.0)); me.materials.append(M_STEEL)
so = pl.modifiers.new("solid", "SOLIDIFY"); so.thickness = .008
bo = pl.modifiers.new("hole", "BOOLEAN"); hc = cyl("MI_holecut", (-.35, .25, 5.0), .12, .5, M_STEEL, seg=24); hc.hide_render = True; hc.display_type = "WIRE"; bo.object = hc
try: bo.solver = "EXACT"
except Exception: pass
bv = pl.modifiers.new("bevel", "BEVEL"); bv.width = .003

# ---- props placed: machine gun vertical through the hole, pail beside it, boat alongside the landing
mg = D.objects["MG_ROOT"]; mg.location = MO + V((-.35, .25, 4.83)); mg.rotation_mode = "XYZ"; mg.rotation_euler = (0, 0, 0)   # barrel up: grips at 3.8 m, muzzle just under the plate hole
bk = D.objects["wooden_bucket_01"]; bk.location = MO + V((.45, -.55, 3.03)); bk.rotation_euler = (0, 0, .6)
bt = D.objects["BOAT_ROOT"]; bt.location = MO + V((P + 2.4, .2, .12)); bt.rotation_mode = "XYZ"; bt.rotation_euler = (math.radians(-90), 0, math.radians(90))
# water in the pail: a disc just under the rim
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=.15); me = D.meshes.new("MI_pailwater"); bm.to_mesh(me); bm.free()
pw = D.objects.new("MI_pailwater", me); S2.objects.link(pw); pw.parent = bk; pw.matrix_parent_inverse = Matrix.Identity(4); pw.location = (0, 0, .29); me.materials.append(M_WATER)
print("miami ok", MO[:])
