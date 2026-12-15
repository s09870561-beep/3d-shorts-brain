"""Bright stylized 3D-animation look: light-blue sky, soft light, pastel detailed buildings (one mesh per building)."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, bmesh, math, random
from mathutils import Vector
random.seed(1964)
sc = bpy.context.scene
O = bpy.data.objects

# ============================================================ materials
def smooth_mat(name, col, rough=0.75, noise_amt=0.04, bump=0.05):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0], out.inputs[0])
    b.inputs['Roughness'].default_value = rough
    nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 4
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs[6].default_value = (*[c * (1 - noise_amt) for c in col], 1); mx.inputs[7].default_value = (*[min(1, c * (1 + noise_amt)) for c in col], 1)
    t.links.new(nz.outputs['Fac'], mx.inputs[0]); t.links.new(mx.outputs[2], b.inputs['Base Color'])
    if bump:
        n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 80
        bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        t.links.new(n2.outputs['Fac'], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

def glass_mat(name, col, emit=None, estr=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 0.08; b.inputs['Metallic'].default_value = 0.0
    try: b.inputs['Coat Weight'].default_value = 1.0
    except Exception: pass
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m

PASTEL_W = [(0.93, 0.85, 0.70), (0.62, 0.78, 0.92), (0.96, 0.72, 0.58), (0.66, 0.86, 0.75), (0.97, 0.87, 0.55), (0.92, 0.68, 0.72)]
PASTEL_E = [(0.68, 0.72, 0.78), (0.80, 0.75, 0.66), (0.70, 0.78, 0.74), (0.78, 0.70, 0.66)]
SHUT = [(0.18, 0.42, 0.72), (0.22, 0.55, 0.38), (0.55, 0.30, 0.18), (0.75, 0.25, 0.22), (0.25, 0.30, 0.45)]
M_WHITE = smooth_mat("Z_Trim", (0.95, 0.94, 0.90), 0.5, 0.02, 0)
M_ROOF = smooth_mat("Z_RoofTerracotta", (0.78, 0.30, 0.16), 0.6, 0.08, 0.1)
M_ROOF_E = smooth_mat("Z_RoofSlate", (0.36, 0.38, 0.44), 0.55, 0.06, 0.1)
M_GLASS = glass_mat("Z_Glass", (0.10, 0.18, 0.28))
M_GLASS_LIT = glass_mat("Z_GlassLit", (0.9, 0.7, 0.4), (1.0, 0.72, 0.38), 3.0)
M_DOOR = smooth_mat("Z_Door", (0.42, 0.24, 0.12), 0.6, 0.06, 0.05)
M_PLINTH = smooth_mat("Z_Plinth", (0.55, 0.52, 0.50), 0.85, 0.05, 0.1)
M_RAIL = smooth_mat("Z_Iron", (0.10, 0.11, 0.12), 0.4, 0.0, 0)
# roof tile bands
t = M_ROOF.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
wv = t.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'; wv.inputs['Scale'].default_value = 3.5
tc = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'], wv.inputs['Vector'])
bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; t.links.new(wv.outputs['Fac'], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])

# ============================================================ mesh builder
class MB:
    def __init__(self):
        self.bm = bmesh.new(); self.mats = []
    def mi(self, m):
        if m not in self.mats: self.mats.append(m)
        return self.mats.index(m)
    def box(self, x0, x1, y0, y1, z0, z1, m):
        r = bmesh.ops.create_cube(self.bm, size=1)
        for v in r['verts']:
            v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
        idx = self.mi(m)
        for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = idx
    def prism_roof(self, x0, x1, y0, y1, z, h, m, ov=0.35):
        idx = self.mi(m); bm = self.bm; ym = (y0 + y1) / 2
        p = [(x0 - ov, y0 - ov, z), (x1 + ov, y0 - ov, z), (x1 + ov, ym, z + h), (x0 - ov, ym, z + h), (x0 - ov, y1 + ov, z), (x1 + ov, y1 + ov, z)]
        top = [bm.verts.new(q) for q in p]; bot = [bm.verts.new((q[0], q[1], q[2] - 0.18)) for q in p]
        faces = [[0, 1, 2, 3], [3, 2, 5, 4], [0, 3, 4], [1, 5, 2]]
        for fi in faces:
            f = bm.faces.new([top[i] for i in fi]); f.material_index = idx
        for a_, b_ in ((0, 1), (1, 5), (5, 4), (4, 0)):
            f = bm.faces.new([top[a_], top[b_], bot[b_], bot[a_]]); f.material_index = idx
    def build(self, name, c):
        me = bpy.data.meshes.new(name); self.bm.normal_update(); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        o = bpy.data.objects.new(name, me); c.objects.link(o); return o


def building(name, x0, x1, y0, depth, floors, fh, wall_col, c, shut_col=None, lit=0.3, shop=False, balcony=False,
             roof=None, skip=None, east=False):
    wall = smooth_mat(f"Z_Wall_{name}", wall_col, 0.8, 0.05, 0.08)
    mb = MB(); H = floors * fh
    mb.box(x0, x1, y0, y0 + depth, 0, H, wall)
    mb.box(x0 - 0.05, x1 + 0.05, y0 - 0.05, y0 + depth, 0, 0.7, M_PLINTH)                 # plinth
    mb.box(x0 - 0.25, x1 + 0.25, y0 - 0.3, y0 + depth, H - 0.1, H + 0.35, M_WHITE)         # main cornice
    for f in range(1, floors):
        mb.box(x0 - 0.06, x1 + 0.06, y0 - 0.1, y0 + 0.1, f * fh - 0.08, f * fh + 0.08, M_WHITE)   # floor bands
    for xe in (x0, x1):
        mb.box(xe - 0.18, xe + 0.18, y0 - 0.08, y0 + 0.4, 0.7, H, M_WHITE)                  # corner pilasters
    mb.prism_roof(x0, x1, y0, y0 + depth, H + 0.3, 3.0, roof or (M_ROOF_E if east else M_ROOF))
    ncol = max(2, int((x1 - x0) / 2.7))
    sm = smooth_mat(f"Z_Shut_{name}", shut_col, 0.55, 0.03, 0) if shut_col else None
    ww, wh = 1.05, 1.55
    for f in range(floors):
        for k in range(ncol):
            x = x0 + (k + 0.5) * (x1 - x0) / ncol; z = f * fh + fh * 0.52
            if skip and skip(x, z):
                continue
            if f == 0 and shop:
                continue
            yf = y0
            mb.box(x - ww / 2 - 0.1, x + ww / 2 + 0.1, yf - 0.06, yf + 0.02, z - wh / 2 - 0.1, z + wh / 2 + 0.1, M_WHITE)     # frame
            mb.box(x - ww / 2, x + ww / 2, yf - 0.09, yf - 0.05, z - wh / 2, z + wh / 2, M_GLASS_LIT if random.random() < lit else M_GLASS)
            mb.box(x - 0.03, x + 0.03, yf - 0.12, yf - 0.08, z - wh / 2, z + wh / 2, M_WHITE)                                 # mullion
            mb.box(x - ww / 2, x + ww / 2, yf - 0.12, yf - 0.08, z + wh * 0.15 - 0.03, z + wh * 0.15 + 0.03, M_WHITE)
            mb.box(x - ww / 2 - 0.2, x + ww / 2 + 0.2, yf - 0.25, yf + 0.0, z - wh / 2 - 0.2, z - wh / 2 - 0.1, M_WHITE)    # sill
            if sm:
                for s in (-1, 1):
                    xs = x + s * (ww / 2 + 0.38)
                    mb.box(xs - 0.26, xs + 0.26, yf - 0.1, yf - 0.02, z - wh / 2, z + wh / 2, sm)
            if balcony and f >= 2 and k % 2 == 0:
                mb.box(x - 1.0, x + 1.0, yf - 1.0, yf, z - wh / 2 - 0.25, z - wh / 2 - 0.1, M_WHITE)
                for bx in [x - 0.95 + 0.15 * i for i in range(14)]:
                    mb.box(bx - 0.015, bx + 0.015, yf - 0.97, yf - 0.94, z - wh / 2 - 0.1, z - wh / 2 + 0.85, M_RAIL)
                mb.box(x - 1.0, x + 1.0, yf - 1.0, yf - 0.92, z - wh / 2 + 0.85, z - wh / 2 + 0.92, M_RAIL)
    if not shop:
        xd = (x0 + x1) / 2
        mb.box(xd - 0.75, xd + 0.75, y0 - 0.12, y0 + 0.02, 0.0, 2.6, M_WHITE)
        mb.box(xd - 0.6, xd + 0.6, y0 - 0.15, y0 - 0.05, 0.0, 2.45, M_DOOR)
    return mb.build(name, c), H

# ============================================================ remove old buildings + skyline, rebuild
WD = bpy.data.collections["World"]
for o in list(WD.objects):
    if o.name.startswith(("Bakery_Cornice", "Bakery_Roof", "Bakery_Win", "Bakery_Sill", "WestHouse", "Tenement_East")) or o.name in ("Bakery",):
        bpy.data.objects.remove(o, do_unlink=True)
SK = bpy.data.collections.get("Skyline")
if SK:
    for o in list(SK.objects):
        if not o.name.startswith("TV_"):
            bpy.data.objects.remove(o, do_unlink=True)
BLD = clear_coll("Buildings")
building("Bakery", -42, -25, 1.2, 12, 4, 3.4, (0.97, 0.87, 0.60), BLD, SHUT[3], lit=0.35, shop=True)
building("WestHouse_A", -60, -42.4, 1.2, 12, 5, 3.3, (0.62, 0.78, 0.92), BLD, SHUT[0], lit=0.3, balcony=True)
building("WestHouse_B", -78, -60.4, 1.2, 12, 4, 3.5, (0.96, 0.72, 0.58), BLD, SHUT[1], lit=0.3)
fam = lambda x, z: 45.6 < x < 50.0 and 6.6 < z < 10.2
building("Tenement_East", 40.0, 64.0, 9.0, 12, 5, 3.2, PASTEL_E[0], BLD, SHUT[4], lit=0.25, balcony=True, east=True, skip=fam)
building("Tenement_East2", 22.0, 39.6, 14.0, 10, 4, 3.2, PASTEL_E[1], BLD, None, lit=0.2, east=True)
# bakery shopfront: striped awning + big warm windows
awn = smooth_mat("Z_AwningStripes", (0.9, 0.2, 0.18), 0.7, 0.0, 0)
t = awn.node_tree; bsd = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
wv = t.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 6
tcn = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tcn.outputs['Object'], wv.inputs['Vector'])
st = t.nodes.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = 0.5; t.links.new(wv.outputs['Fac'], st.inputs[0])
mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0.86, 0.16, 0.14, 1); mx.inputs[7].default_value = (0.97, 0.95, 0.9, 1)
t.links.new(st.outputs[0], mx.inputs[0]); t.links.new(mx.outputs[2], bsd.inputs['Base Color'])
mb = MB()
for x in (-39.6, -35.0, -28.6):
    mb.box(x - 1.75, x + 1.75, 1.12, 1.22, 0.5, 3.0, M_WHITE)
    mb.box(x - 1.6, x + 1.6, 1.08, 1.13, 0.62, 2.88, M_GLASS_LIT)
me_aw = mb.build("Bakery_Shopfront", BLD)
aw = bpy.data.meshes.new("Bakery_Awning"); bm = bmesh.new()
v = [bm.verts.new(p) for p in ((-41.5, 1.2, 3.55), (-25.5, 1.2, 3.55), (-25.5, -0.6, 2.95), (-41.5, -0.6, 2.95))]
bm.faces.new(v); bm.to_mesh(aw); bm.free(); aw.materials.append(awn)
ao = bpy.data.objects.new("Bakery_Awning", aw); BLD.objects.link(ao); ao.modifiers.new("s", 'SOLIDIFY').thickness = 0.05
for n in ("Bakery_SignBoard",):
    if n in O: O[n].location.z = 0.45
if "Bakery_Sign" in O: O["Bakery_Sign"].location.z = 3.62
# move remaining west-bakery parts (door, shop windows from v1) out of the way
for o in list(WD.objects):
    if o.name.startswith(("Bakery_Shopwin",)):
        bpy.data.objects.remove(o, do_unlink=True)
# skyline v2: pastel rows (one mesh per block)
pal = PASTEL_W + PASTEL_E
for row, y in enumerate((28, 46, 66)):
    x = -150
    while x < 160:
        w = random.uniform(12, 22)
        if not (-6 < x < 22 and row == 0):
            east = x > 21
            col = random.choice(PASTEL_E if east else PASTEL_W)
            building(f"BG_{row}_{int(x)}", x, x + w - 0.6, y + random.uniform(-2, 2), 10, random.randint(4, 6 + row), 3.2,
                     tuple(c * (0.95 - row * 0.05) for c in col), SK or BLD, random.choice(SHUT) if random.random() < 0.5 else None,
                     lit=0.2, east=east)
        x += w

# ============================================================ sky + light (bright stylized)
w = sc.world; wt = w.node_tree
for n in list(wt.nodes):
    if n.type == 'TEX_ENVIRONMENT': pass
# replace day HDRI with a clean light-blue gradient sky + soft clouds (keep DayNight mixer keys)
mxdn = wt.nodes.get("DayNight"); bgn = wt.nodes.get("BG")
grad_tc = wt.nodes.new('ShaderNodeTexCoord'); sepz = wt.nodes.new('ShaderNodeSeparateXYZ'); wt.links.new(grad_tc.outputs['Generated'], sepz.inputs[0])
gr = wt.nodes.new('ShaderNodeMapRange'); gr.inputs[1].default_value = 0.5; gr.inputs[2].default_value = 0.85; wt.links.new(sepz.outputs['Z'], gr.inputs[0])
ramp = wt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
e[0].color = (0.82, 0.92, 1.0, 1); e[1].color = (0.30, 0.58, 0.95, 1); wt.links.new(gr.outputs[0], ramp.inputs[0])
cl = wt.nodes.new('ShaderNodeTexNoise'); cl.inputs['Scale'].default_value = 3.0; cl.inputs['Detail'].default_value = 6
cmr = wt.nodes.new('ShaderNodeMapRange'); cmr.inputs[1].default_value = 0.55; cmr.inputs[2].default_value = 0.75
wt.links.new(cl.outputs['Fac'], cmr.inputs[0])
cmask = wt.nodes.new('ShaderNodeMath'); cmask.operation = 'MULTIPLY'; wt.links.new(cmr.outputs[0], cmask.inputs[0]); wt.links.new(gr.outputs[0], cmask.inputs[1])
clouds = wt.nodes.new('ShaderNodeMix'); clouds.data_type = 'RGBA'; clouds.inputs[7].default_value = (1, 1, 1, 1)
wt.links.new(cmask.outputs[0], clouds.inputs[0]); wt.links.new(ramp.outputs[0], clouds.inputs[6])
wt.links.new(clouds.outputs[2], mxdn.inputs[6])
# night side: clean deep-blue gradient instead of the dusk photo
nr = wt.nodes.new('ShaderNodeValToRGB'); ne = nr.color_ramp.elements
ne[0].color = (0.12, 0.22, 0.45, 1); ne[1].color = (0.03, 0.07, 0.2, 1); wt.links.new(gr.outputs[0], nr.inputs[0])
wt.links.new(nr.outputs[0], mxdn.inputs[7])
# raise night ambient so it stays readable (stylized night)
for fc in fcurves(wt):
    if 'BG' in fc.data_path and 'inputs[1]' in fc.data_path:
        for k in fc.keyframe_points:
            k.co[1] = max(k.co[1], 0.75); k.handle_left[1] = max(k.handle_left[1], 0.75); k.handle_right[1] = max(k.handle_right[1], 0.75)
sun = O["KeySun"]; sun.data.angle = math.radians(6)          # softer shadows
O["CutFill"].data.color = (1.0, 0.95, 0.9)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.25

# ============================================================ cleaner, smoother soil (animated-film look)
st_ = bpy.data.materials["SoilTerracotta"].node_tree
for n in st_.nodes:
    if n.type == 'MAP_RANGE' and abs(n.inputs[3].default_value - 0.82) < 0.01:
        n.inputs[3].default_value = 0.9; n.inputs[4].default_value = 1.08
    if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value = 0.9
# concrete wall / tower: clean light grey
for mn, c in (("WallConcrete", (0.78, 0.78, 0.76)),):
    m = bpy.data.materials[mn]; mx = next(n for n in m.node_tree.nodes if n.type == 'MIX')
    mx.inputs[6].default_value = (*[v * 0.95 for v in c], 1); mx.inputs[7].default_value = (*c, 1)
bpy.ops.wm.save_mainfile()
print("zack style ok", len(BLD.objects))
