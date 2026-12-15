"""Gate 4 revision: 6 visual fixes. Headless; saves basement.blend."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
exec(bpy.data.texts["bsmt_helpers.py"].as_string())
sc = bpy.context.scene
def log(*a): print("FX6|", *a, flush=True)
def principled(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
C = coll("02_Cutters")

# ======================================================= 1. battery wire + cat
cat = [o for o in bpy.data.objects if o.name.startswith("CHAR_Cat")]
bpy.context.view_layer.update()
cpts = [o.matrix_world @ v.co for o in cat for v in o.data.vertices]
cminx, cmaxx = min(p.x for p in cpts), max(p.x for p in cpts)
cminy, cmaxy = min(p.y for p in cpts), max(p.y for p in cpts)
log("cat footprint x", round(cminx, 3), round(cmaxx, 3), "y", round(cminy, 3), round(cmaxy, 3))
FZ = -2.5 + 0.0075
fy = cmaxy + 0.08                        # floor run behind the cat
ex, ey = 2.45 + 0.29 * math.cos(math.radians(20)), 0.29 * math.sin(math.radians(20))   # lid rim grommet, right of cat, clear of riser
assert ex > cmaxx + 0.03, "entry overlaps cat"
wire_pts = [(1.84, 0.29, -2.165), (1.84, 0.37, -2.163), (1.84, 0.447, -2.20), (1.84, 0.447, FZ),
            (1.95, fy, FZ), (2.68, fy, FZ), (2.80, fy - 0.06, FZ), (2.82, 0.22, FZ),
            (2.79, ey + 0.035, -2.4735), (ex, ey, -2.53), (ex - 0.01, ey, -2.70), (2.51, 0.13, -2.742)]
tube("Battery_Wire", coll("P_Sump_Battery", "03_Props"), wire_pts, 0.007, bpy.data.materials["Mat_Wire_Red"])
log("wire entry", round(ex, 3), round(ey, 3), "floor run y", round(fy, 3))
for o in cat:
    for m in o.data.materials:
        nt = m.node_tree; N = nt.nodes; L = nt.links
        img = next((n for n in N if n.type == "TEX_IMAGE"), None)
        out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
        for n in list(N):
            if n not in (img, out): N.remove(n)
        p = N.new("ShaderNodeBsdfPrincipled"); L.new(p.outputs[0], out.inputs["Surface"])
        p.inputs["Roughness"].default_value = 0.90
        if "Specular IOR Level" in p.inputs: p.inputs["Specular IOR Level"].default_value = 0.25
        if img:
            hsv = N.new("ShaderNodeHueSaturation"); hsv.name = "CatTone"
            hsv.inputs["Saturation"].default_value = 0.74; hsv.inputs["Value"].default_value = 0.9
            L.new(img.outputs["Color"], hsv.inputs["Color"]); L.new(hsv.outputs["Color"], p.inputs["Base Color"])
        else:   # ink-outline shell
            p.inputs["Base Color"].default_value = (0.03, 0.025, 0.025, 1); m.use_backface_culling = True
log("cat rebuilt as lit Principled (was unlit Emission)")

# ======================================================= 2. tornado
FX = coll("05_FX")
me = bpy.data.meshes.new("FX_Tornado_Funnel"); bm = bmesh.new()
rings, segs, H = 56, 40, 55.0; prev = None
for i in range(rings + 1):
    t = i / rings
    r = 0.8 + 17.0 * (t ** 2.6) + 1.2 * math.sin(t * math.pi) ** 2
    sx = 5.0 * math.sin(t * math.pi * 1.15 - 0.4) - 2.0 * t      # S-curve centre line
    sy = 1.5 * math.sin(t * math.pi * 0.8)
    ring = [bm.verts.new((sx + r * math.cos(2 * math.pi * k / segs + t * 4.0), sy + r * math.sin(2 * math.pi * k / segs + t * 4.0), H * t)) for k in range(segs)]
    if prev:
        for k in range(segs): bm.faces.new((prev[k], prev[(k + 1) % segs], ring[(k + 1) % segs], ring[k]))
    prev = ring
bm.to_mesh(me); bm.free()
old = bpy.data.objects.get("FX_Tornado_Funnel"); omat = old.data.materials[0] if old else None
fun = fresh("FX_Tornado_Funnel", me); link(fun, FX)
fun.location = (-32.0, 130.0, -4.0); fun.scale = (0.72, 0.72, 0.72)
for p in me.polygons: p.use_smooth = True
dm = fun.modifiers.new("Displace", "DISPLACE"); dm.texture = bpy.data.textures["TX_Funnel_Noise"]; dm.strength = 1.0; dm.texture_coords = "LOCAL"
ss = fun.modifiers.new("Subdivision", "SUBSURF"); ss.levels, ss.render_levels = 1, 2
fun.visible_shadow = False
tm = omat or bpy.data.materials["Mat_Tornado"]; fun.data.materials.append(tm)
N = tm.node_tree.nodes; L = tm.node_tree.links; p = principled(tm)
if not any(n.name == "EdgeFade" for n in N):
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    ef = N.new("ShaderNodeMapRange"); ef.name = "EdgeFade"
    ef.inputs[1].default_value, ef.inputs[2].default_value, ef.inputs[3].default_value, ef.inputs[4].default_value = 0.30, 0.92, 1.0, 0.0
    L.new(lw.outputs["Facing"], ef.inputs[0])
    src = p.inputs["Alpha"].links[0].from_socket
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.use_clamp = True
    L.new(src, mul.inputs[0]); L.new(ef.outputs[0], mul.inputs[1]); L.new(mul.outputs[0], p.inputs["Alpha"])
p.inputs["Base Color"].default_value = (0.15, 0.16, 0.18, 1)
# local volumetric mist around the funnel base
mist = box("FX_Tornado_Mist", FX, -62, -2, 100, 160, -2, 16, None, 0.0)
mm = bpy.data.materials.get("Mat_Tornado_Mist") or bpy.data.materials.new("Mat_Tornado_Mist"); mm.use_nodes = True
for n in list(mm.node_tree.nodes):
    if n.type != "OUTPUT_MATERIAL": mm.node_tree.nodes.remove(n)
out = next(n for n in mm.node_tree.nodes if n.type == "OUTPUT_MATERIAL")
pv = mm.node_tree.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.006
pv.inputs["Color"].default_value = (0.55, 0.60, 0.68, 1); pv.inputs["Anisotropy"].default_value = 0.3
mm.node_tree.links.new(pv.outputs[0], out.inputs["Volume"]); mist.data.materials.append(mm); mist.hide_set(True)
sc.eevee.volumetric_end = 220.0
log("tornado rebuilt + mist")

# ======================================================= 3. house exterior
sm = bpy.data.materials["Mat_House_Siding"]; N = sm.node_tree.nodes; L = sm.node_tree.links; p = principled(sm)
if not any(n.name == "Clapboard" for n in N):
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 0.16; L.new(sep.outputs["Z"], dv.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; fr.name = "Clapboard"; L.new(dv.outputs[0], fr.inputs[0])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.85; bp.inputs["Distance"].default_value = 0.02
    L.new(fr.outputs[0], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"])
    sh = N.new("ShaderNodeMapRange"); sh.inputs[3].default_value, sh.inputs[4].default_value = 0.72, 1.0
    L.new(fr.outputs[0], sh.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0
    mx.inputs[6].default_value = (0.44, 0.49, 0.54, 1); L.new(sh.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.62
Hc = coll("P_House", "03_Props")
door = bpy.data.objects["House_Door"]
if not any(m.type == "BOOLEAN" for m in door.modifiers):
    for i, (x0, x1, z0, z1) in enumerate([(-0.34, -0.05, 1.78, 2.48), (0.05, 0.34, 1.78, 2.48), (-0.34, -0.05, 0.72, 1.6), (0.05, 0.34, 0.72, 1.6)]):
        ct = cutter_style(box(f"Cutter_DoorPanel_{i+1}", C, x0, x1, 0.035, 0.063, z0, z1)); ct.hide_set(True)
        boolean(door, ct)
conc = bpy.data.materials["Mat_Concrete_PH"]
box("House_Threshold", Hc, -0.64, 0.64, -0.12, 0.07, 0.47, 0.556, conc, 0.008)
brass = mat("Mat_Brass", (0.62, 0.46, 0.22), 0.3, 1.0)
me = bpy.data.meshes.new("House_Doorknob"); bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.032); bm.to_mesh(me); bm.free()
kn = fresh("House_Doorknob", me); kn.location = (0.32, 0.005, 1.5); finish(kn, Hc, brass)
ro = cyl("House_Doorknob_Rose", Hc, 0.04, -0.008, 0.008, (0, 0), brass, seg=20)
ro.location = (0.32, 0.045, 1.5); ro.rotation_euler = (math.radians(90), 0, 0)
gm = bpy.data.materials["Mat_Window_Glass"]; p = principled(gm)
p.inputs["Base Color"].default_value = (0.03, 0.035, 0.045, 1); p.inputs["Roughness"].default_value = 0.08
p.inputs["Alpha"].default_value = 0.55
try: gm.surface_render_method = "BLENDED"
except Exception: pass
glow = mat("Mat_Window_Glow", (0.30, 0.18, 0.10), 0.9, emit=(1.0, 0.60, 0.30), estr=1.6)
for n, x0, x1 in (("L", -2.55, -1.35), ("R", 1.35, 2.55)):
    g = box(f"Window_Glow_{n}", Hc, x0 - 0.3, x1 + 0.3, 0.9, 0.95, 1.2, 2.85, glow, 0.0); g.visible_shadow = False
    box(f"Window_Curtain_{n}", Hc, x0 - 0.05, x0 + 0.28, 0.25, 0.28, 1.45, 2.62, mat("Mat_Curtain", (0.55, 0.42, 0.30), 0.9), 0.0)
rm = bpy.data.materials["Mat_Roof_Shingle"]; N = rm.node_tree.nodes; L = rm.node_tree.links; p = principled(rm)
if not any(n.type == "TEX_BRICK" for n in N):
    geo = N.new("ShaderNodeNewGeometry"); br = N.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.squash = 1.0
    br.inputs["Color1"].default_value = (0.10, 0.10, 0.11, 1); br.inputs["Color2"].default_value = (0.15, 0.15, 0.165, 1)
    br.inputs["Mortar"].default_value = (0.03, 0.03, 0.035, 1); br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.2
    L.new(geo.outputs["Position"], br.inputs["Vector"]); L.new(br.outputs["Color"], p.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.02
    L.new(br.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"]); bp.invert = True
for o in bpy.data.collections["P_House_Shingles_Detach"].objects:
    b = o.modifiers.get("Bevel")
    if b: b.width = 0.007; b.segments = 2
log("house detailed")

# ======================================================= 4. water mask + wet trench
W = coll("P_Water_Drain", "03_Props")
for n, x0, x1 in (("Water_Band_R", 3.27, 6.5), ("Water_Band_L", -6.5, -3.27)):
    o = box(n, W, x0, x1, -0.012, -0.004, -2.96, -1.9, bpy.data.materials["Mat_Water"], 0.0); o.visible_shadow = False
wm = bpy.data.materials["Mat_Water"]; nt = wm.node_tree; N = nt.nodes; L = nt.links
for n in list(N):
    if n.type not in ("OUTPUT_MATERIAL", "BSDF_PRINCIPLED"): N.remove(n)
p = principled(wm); p.inputs["Base Color"].default_value = (0.16, 0.30, 0.44, 1); p.inputs["Roughness"].default_value = 0.25
geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
top = N.new("ShaderNodeValue"); top.name = top.label = "WATER_TOP_Z"; top.outputs[0].default_value = -2.2
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 4; L.new(geo.outputs["Position"], nz.inputs["Vector"])
wob = N.new("ShaderNodeMapRange"); wob.inputs[3].default_value, wob.inputs[4].default_value = -0.12, 0.12; L.new(nz.outputs["Fac"], wob.inputs[0])
topz = N.new("ShaderNodeMath"); topz.operation = "ADD"; L.new(top.outputs[0], topz.inputs[0]); L.new(wob.outputs[0], topz.inputs[1])
topb = N.new("ShaderNodeMath"); topb.operation = "SUBTRACT"; topb.inputs[1].default_value = 0.32; L.new(topz.outputs[0], topb.inputs[0])
tf = N.new("ShaderNodeMapRange"); tf.interpolation_type = "SMOOTHSTEP"; L.new(sep.outputs["Z"], tf.inputs[0])
L.new(topz.outputs[0], tf.inputs[1]); L.new(topb.outputs[0], tf.inputs[2]); tf.inputs[3].default_value, tf.inputs[4].default_value = 0.0, 1.0
ax = N.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"; L.new(sep.outputs["X"], ax.inputs[0])
axw = N.new("ShaderNodeMath"); axw.operation = "ADD"; L.new(ax.outputs[0], axw.inputs[0]); L.new(wob.outputs[0], axw.inputs[1])
sf = N.new("ShaderNodeMapRange"); sf.interpolation_type = "SMOOTHSTEP"; L.new(axw.outputs[0], sf.inputs[0])
sf.inputs[1].default_value, sf.inputs[2].default_value, sf.inputs[3].default_value, sf.inputs[4].default_value = 4.4, 6.3, 1.0, 0.0
bf = N.new("ShaderNodeMapRange"); bf.interpolation_type = "SMOOTHSTEP"; L.new(sep.outputs["Z"], bf.inputs[0])
bf.inputs[1].default_value, bf.inputs[2].default_value, bf.inputs[3].default_value, bf.inputs[4].default_value = -2.95, -2.78, 0.0, 1.0
n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 5.0; L.new(geo.outputs["Position"], n2.inputs["Vector"])
n2m = N.new("ShaderNodeMapRange"); n2m.inputs[3].default_value, n2m.inputs[4].default_value = 0.7, 1.0; L.new(n2.outputs["Fac"], n2m.inputs[0])
def mul(a, b, clamp=True):
    m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"; m.use_clamp = clamp; L.new(a, m.inputs[0]); L.new(b, m.inputs[1]); return m.outputs[0]
a = mul(mul(mul(tf.outputs[0], sf.outputs[0]), bf.outputs[0]), n2m.outputs[0])
fin = N.new("ShaderNodeMath"); fin.operation = "MULTIPLY"; fin.inputs[1].default_value = 0.48; L.new(a, fin.inputs[0]); L.new(fin.outputs[0], p.inputs["Alpha"])
gw = bpy.data.materials.get("Mat_Gravel_Wet") or bpy.data.materials["Mat_Gravel_PH"].copy()
gw.name = "Mat_Gravel_Wet"; pg = principled(gw)
for n in gw.node_tree.nodes:
    if n.type == "MAP_RANGE" and n.data_type == "FLOAT_VECTOR": n.inputs[10].default_value = (0.36, 0.36, 0.38)
    elif n.type == "MAP_RANGE": n.inputs[3].default_value, n.inputs[4].default_value = 0.22, 0.45
for nme in ("Gravel_Trench_R", "Gravel_Trench_L", "Gravel_Trench_Back"):
    bpy.data.objects[nme].data.materials[0] = gw
log("water mask + wet gravel")

# ======================================================= 5. soil tiling breakup + fill trim
for mn in ("Mat_Soil_Strata", "Mat_Mud_Wet"):
    m = bpy.data.materials[mn]; nt = m.node_tree; N = nt.nodes; L = nt.links; p = principled(m)
    if any(n.name == "Detile" for n in N): continue
    imgs = [n for n in N if n.type == "TEX_IMAGE"]
    tn = next(n for n in imgs if "nor" in n.image.name.lower()); tr = next(n for n in imgs if "rough" in n.image.name.lower())
    tc = next(n for n in N if n.type == "TEX_COORD")
    mp2 = N.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (1/3.3,)*3
    mp2.inputs["Rotation"].default_value = (0.35, 0.2, 0.75); mp2.inputs["Location"].default_value = (1.7, 0.9, 0.35)
    L.new(tc.outputs["Object"], mp2.inputs["Vector"])
    tn2 = N.new("ShaderNodeTexImage"); tn2.image = tn.image; tr2 = N.new("ShaderNodeTexImage"); tr2.image = tr.image
    for t in (tn2, tr2): t.projection = "BOX"; t.projection_blend = 0.3; L.new(mp2.outputs["Vector"], t.inputs["Vector"])
    nzm = N.new("ShaderNodeTexNoise"); nzm.name = "Detile"; nzm.inputs["Scale"].default_value = 0.42; nzm.inputs["Detail"].default_value = 2
    L.new(tc.outputs["Object"], nzm.inputs["Vector"])
    fac = N.new("ShaderNodeMapRange"); fac.inputs[1].default_value, fac.inputs[2].default_value = 0.42, 0.58; L.new(nzm.outputs["Fac"], fac.inputs[0])
    nmap = next(n for n in N if n.type == "NORMAL_MAP"); nmap.inputs["Strength"].default_value = 0.6
    mxn = N.new("ShaderNodeMix"); mxn.data_type = "RGBA"; L.new(fac.outputs[0], mxn.inputs[0])
    L.new(tn.outputs["Color"], mxn.inputs[6]); L.new(tn2.outputs["Color"], mxn.inputs[7]); L.new(mxn.outputs[2], nmap.inputs["Color"])
    rmr = next(n for n in N if n.type == "MAP_RANGE" and any(l.to_socket == p.inputs["Roughness"] for l in n.outputs[0].links))
    mxr = N.new("ShaderNodeMix"); mxr.data_type = "RGBA"; L.new(fac.outputs[0], mxr.inputs[0])
    L.new(tr.outputs["Color"], mxr.inputs[6]); L.new(tr2.outputs["Color"], mxr.inputs[7]); L.new(mxr.outputs[2], rmr.inputs[0])
    # large-scale colour breakup (kills the repeating smudges in the pale stone band)
    aom = next(n for n in N if n.type == "MIX" and n.blend_type == "MULTIPLY" and n.inputs[7].links and n.inputs[7].links[0].from_node.type == "AMBIENT_OCCLUSION")
    src = aom.inputs[6].links[0].from_socket
    geo = next((n for n in N if n.type == "NEW_GEOMETRY"), None)
    nb = N.new("ShaderNodeTexNoise"); nb.inputs["Scale"].default_value = 0.55; nb.inputs["Detail"].default_value = 3
    L.new(geo.outputs["Position"], nb.inputs["Vector"])
    nbm = N.new("ShaderNodeMapRange"); nbm.inputs[3].default_value, nbm.inputs[4].default_value = 0.8, 1.08; L.new(nb.outputs["Fac"], nbm.inputs[0])
    cm = N.new("ShaderNodeMix"); cm.data_type = "RGBA"; cm.blend_type = "MULTIPLY"; cm.inputs[0].default_value = 1.0
    L.new(src, cm.inputs[6]); L.new(nbm.outputs[0], cm.inputs[7]); L.new(cm.outputs[2], aom.inputs[6])
bpy.data.lights["LGT_Face_Fill_Cool"].energy *= 0.86
log("soil detiled; fill", round(bpy.data.lights["LGT_Face_Fill_Cool"].energy, 1))

# ======================================================= 6. rolling treeline / hills + mist cards
T = coll("01_Terrain")
def ridge(name, y, base_h, amp, crown, x_half=280, step=1.5, seed=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); top, bot = [], []
    n = int(2 * x_half / step)
    for i in range(n + 1):
        x = -x_half + i * step
        h = base_h + amp * noise.noise(Vector((x * 0.012 + seed, seed, 0))) + 0.45 * amp * noise.noise(Vector((x * 0.045, seed + 3, 1)))
        h += crown * abs(noise.noise(Vector((x * 0.35, seed + 7, 2))))
        top.append(bm.verts.new((x, y + 4 * noise.noise(Vector((x * 0.02, seed, 5))), max(h, 0.5))))
        bot.append(bm.verts.new((x, y, -1.0)))
    for i in range(n): bm.faces.new((bot[i], bot[i + 1], top[i + 1], top[i]))
    bm.to_mesh(me); bm.free()
    o = fresh(name, me); return link(o, T)
hm1 = mat("Mat_BG_Treeline_Near", (0.035, 0.05, 0.045), 1.0); hm2 = mat("Mat_BG_Hills_Far", (0.09, 0.11, 0.125), 1.0)
r1 = ridge("BG_Treeline_Near", 62.0, 4.0, 2.2, 1.6, seed=1.3); r1.data.materials.append(hm1)
r2 = ridge("BG_Hills_Far", 135.0, 9.0, 5.0, 0.8, seed=4.1); r2.data.materials.append(hm2)
def mist_card(name, y, top_z, alpha):
    o = box(name, coll("05_FX"), -290, 290, y, y + 0.05, -1.0, top_z, None, 0.0); o.visible_shadow = False
    m = bpy.data.materials.get("Mat_" + name) or bpy.data.materials.new("Mat_" + name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; p = principled(m)
    p.inputs["Base Color"].default_value = (0.36, 0.40, 0.47, 1); p.inputs["Roughness"].default_value = 1.0
    for l in list(p.inputs["Alpha"].links): L.remove(l)
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    g = N.new("ShaderNodeMapRange"); g.interpolation_type = "SMOOTHSTEP"; L.new(sep.outputs["Z"], g.inputs[0])
    g.inputs[1].default_value, g.inputs[2].default_value, g.inputs[3].default_value, g.inputs[4].default_value = 0.0, top_z, alpha, 0.0
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.08; L.new(geo.outputs["Position"], nz.inputs["Vector"])
    mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(g.outputs[0], mm.inputs[0]); L.new(nz.outputs["Fac"], mm.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = 1.6; m2.use_clamp = True
    L.new(mm.outputs[0], m2.inputs[0]); L.new(m2.outputs[0], p.inputs["Alpha"])
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    o.data.materials.append(m); return o
mist_card("FX_Mist_Card_Near", 48.0, 9.0, 0.45); mist_card("FX_Mist_Card_Far", 110.0, 18.0, 0.6)
log("treeline + hills + mist cards")
bpy.ops.wm.save_mainfile(); log("SAVED")
