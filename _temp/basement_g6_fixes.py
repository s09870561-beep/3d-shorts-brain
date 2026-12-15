"""Gate 6 pre-render visual fixes (7 items). Always run on a fresh copy of _temp/basement_pre_g6fix.blend. Saves basement.blend."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
from bpy_extras import anim_utils
random.seed(2161)
sc = bpy.context.scene; OB = bpy.data.objects
def log(*a): print("G6F|", *a, flush=True)

# ---------------------------------------------------------------- keyframe helpers (slotted actions)
def cbag(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return None
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
def fcs(idb):
    cb = cbag(idb); return list(cb.fcurves) if cb else []
def drop_fc(idb, path):
    cb = cbag(idb)
    if not cb: return
    for fc in [f for f in cb.fcurves if f.data_path == path]: cb.fcurves.remove(fc)
def fc_max(idb, path, idx=0):
    for fc in fcs(idb):
        if fc.data_path == path and fc.array_index == idx: return max(k.co[1] for k in fc.keyframe_points)
def K(idb, path, f, val, ip="LINEAR", ease="AUTO"):
    owner_path, _, attr = path.rpartition(".")
    owner = idb.path_resolve(owner_path) if owner_path else idb
    if isinstance(val, (tuple, list, Vector)):
        arr = getattr(owner, attr)
        for i, v in enumerate(val): arr[i] = v
    else:
        setattr(owner, attr, val)
    idb.keyframe_insert(path, frame=f)
    for fc in fcs(idb):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if abs(kp.co[0] - f) < 0.01: kp.interpolation = ip; kp.easing = ease
def principled(m): return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
def link(o, cname):
    c = bpy.data.collections[cname]
    if o.name not in c.objects: c.objects.link(o)

# ================================================================ 1. soil block deeper (Z -10 -> -14)
eb = OB["Earth_Cutaway_Block"]
for v in eb.data.vertices:
    if v.co.z < -4.9: v.co.z = -9.0            # object at z -5 -> world bottom -14
eb.data.update(); log("1 earth bottom ->", min((eb.matrix_world @ v.co).z for v in eb.data.vertices))

# ================================================================ 2. sump key off f1205-1416, returns with the shop lamp
sk = bpy.data.lights["LGT_Sump_Key"]; skv = fc_max(sk, "energy"); drop_fc(sk, "energy")
for f, v, ip in ((1, 0, "CONSTANT"), (955, 0, "SINE"), (966, skv, "CONSTANT"), (1076, skv, "LINEAR"), (1079, skv * 0.12, "CONSTANT"),
                 (1172, skv * 0.12, "LINEAR"), (1176, skv, "CONSTANT"), (1190, skv, "SINE"), (1205, 0, "CONSTANT")):
    K(sk, "energy", f, v, ip=ip, ease="EASE_IN_OUT")
for f, a in ((1416, 0), (1417, 1.0), (1419, 0.2), (1421, 0.9), (1423, 0.35), (1426, 1.0), (1429, 0.7), (1432, 1.0)):   # same flicker as LGT_ShopLamp
    K(sk, "energy", f, skv * 0.25 * a, ip="CONSTANT")
log("2 sump key", round(skv, 2), "W: off 1205-1416, 25% with lamp from 1417")

# ================================================================ 3a. radon haze: noisy density, soft rising top, plumes over the cracks
hz = OB["FX_Radon_Haze"]; drop_fc(hz, "scale"); hz.scale = (1, 1, 1)
hm = bpy.data.materials["Mat_Radon_Haze"]; nt = hm.node_tree; N = nt.nodes; L = nt.links
nt.animation_data_clear()
for n in list(N):
    if n.type != "OUTPUT_MATERIAL": N.remove(n)
out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
def node(t, **kw):
    n = N.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def val(name, v):
    n = node("ShaderNodeValue"); n.name = n.label = name; n.outputs[0].default_value = v; return n
def math_(op, a, b=None, clamp=False):
    n = node("ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]
def mrange(x, a, b, c, d, smooth=True):
    n = node("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"; n.clamp = True
    for i, v in zip((0, 1, 2, 3, 4), (x, a, b, c, d)):
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]
D, TOP, RISE = val("HAZE_D", 0.0), val("HAZE_TOP", -2.6), val("HAZE_RISE", 0.0)
geo = node("ShaderNodeNewGeometry"); sep = node("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
cmb = node("ShaderNodeCombineXYZ"); L.new(RISE.outputs[0], cmb.inputs[2])
drift = node("ShaderNodeVectorMath", operation="SUBTRACT"); L.new(geo.outputs["Position"], drift.inputs[0]); L.new(cmb.outputs[0], drift.inputs[1])
n1 = node("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.3; n1.inputs["Detail"].default_value = 5; n1.inputs["Roughness"].default_value = 0.62; n1.inputs["Distortion"].default_value = 0.5
n2 = node("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.2; n2.inputs["Detail"].default_value = 3; n2.inputs["Roughness"].default_value = 0.55
for n in (n1, n2): L.new(drift.outputs[0], n.inputs["Vector"])
wisp = math_("ADD", math_("MULTIPLY", n1.outputs["Fac"], 0.68), math_("MULTIPLY", n2.outputs["Fac"], 0.32))
plume = None
for (cx, cy) in ((-1.6, 1.2), (0.4, 2.8), (1.6, 1.6), (-0.6, 3.6)):           # FX_Slab_Cracks seed points
    dx = math_("SUBTRACT", sep.outputs["X"], cx); dy = math_("SUBTRACT", sep.outputs["Y"], cy)
    d = math_("SQRT", math_("ADD", math_("MULTIPLY", dx, dx), math_("MULTIPLY", dy, dy)))
    p = mrange(d, 0.0, 1.0, 1.0, 0.0)
    plume = p if plume is None else math_("MAXIMUM", plume, p)
topz = math_("ADD", math_("ADD", TOP.outputs[0], math_("MULTIPLY", plume, 0.85)), math_("MULTIPLY", math_("SUBTRACT", wisp, 0.5), 1.1))
vgrad = mrange(sep.outputs["Z"], math_("SUBTRACT", topz, 0.75), topz, 1.0, 0.0)
body = mrange(wisp, 0.36, 0.64, 0.04, 1.9)
dens = math_("MULTIPLY", math_("MULTIPLY", vgrad, body), D.outputs[0])
pv = node("ShaderNodeVolumePrincipled"); pv.name = "VOL"
pv.inputs["Color"].default_value = (0.46, 0.70, 0.42, 1); pv.inputs["Anisotropy"].default_value = 0.3
L.new(dens, pv.inputs["Density"]); L.new(pv.outputs[0], out.inputs["Volume"])
for f, v, ip in ((1, 0.0, "CONSTANT"), (1552, 0.0, "SINE"), (1600, 0.55, "CONSTANT"), (1735, 0.55, "SINE"), (1790, 0.0, "CONSTANT")):
    K(nt, 'nodes["HAZE_D"].outputs[0].default_value', f, v, ip=ip, ease="EASE_IN_OUT")
for f, v, ip in ((1, -2.6, "CONSTANT"), (1552, -2.6, "SINE"), (1630, -1.05, "CONSTANT"), (1735, -1.05, "SINE"), (1790, -2.35, "CONSTANT")):
    K(nt, 'nodes["HAZE_TOP"].outputs[0].default_value', f, v, ip=ip, ease="EASE_IN_OUT")
K(nt, 'nodes["HAZE_RISE"].outputs[0].default_value', 1540, 0.0, ip="LINEAR"); K(nt, 'nodes["HAZE_RISE"].outputs[0].default_value', 1800, 1.3, ip="LINEAR")
hz.scale = (0, 0, 0)                               # gate the domain off outside the beat (cheaper volumes)
K(hz, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(hz, "scale", 1550, (1, 1, 1), ip="CONSTANT"); K(hz, "scale", 1792, (0, 0, 0), ip="CONSTANT")
log("3a radon haze rebuilt (noise + soft rising top + crack plumes)")

# ================================================================ 3b. roof-stack wisps f1785-1835
old = OB.get("FX_Radon_Puff")
if old: bpy.data.objects.remove(old, do_unlink=True)
sc.frame_set(1800)
pe = OB["Radon_Pipe_Exterior"]; dg = bpy.context.evaluated_depsgraph_get(); pev = pe.evaluated_get(dg); pm_ = pev.to_mesh()
ws = [pev.matrix_world @ v.co for v in pm_.vertices]; zt = max(w.z for w in ws); topv = [w for w in ws if w.z > zt - 0.02]
tip = Vector((sum(w.x for w in topv) / len(topv), sum(w.y for w in topv) / len(topv), zt + 0.05)); pev.to_mesh_clear()
log("3b stack tip", tuple(round(v, 2) for v in tip))
fxc = bpy.data.collections["05_FX"]
camo = sc.camera
for i in range(9):
    me = bpy.data.meshes.new(f"FX_Radon_Wisp_{i}"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(me.name, me); fxc.objects.link(o); o.visible_shadow = False
    tr = o.constraints.new("TRACK_TO"); tr.target = camo; tr.track_axis = "TRACK_Z"; tr.up_axis = "UP_Y"
    m = bpy.data.materials.new(f"Mat_Radon_Wisp_{i}"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    try: m.surface_render_method = "BLENDED"
    except Exception: pass
    pr = principled(m)
    tc = N.new("ShaderNodeTexCoord")
    sxy = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sxy.inputs[0])
    cxy = N.new("ShaderNodeCombineXYZ"); L.new(sxy.outputs["X"], cxy.inputs[0]); L.new(sxy.outputs["Y"], cxy.inputs[1])
    vl = N.new("ShaderNodeVectorMath"); vl.operation = "LENGTH"; L.new(cxy.outputs[0], vl.inputs[0])
    fall = N.new("ShaderNodeMapRange"); fall.interpolation_type = "SMOOTHSTEP"; fall.inputs[1].default_value, fall.inputs[2].default_value, fall.inputs[3].default_value, fall.inputs[4].default_value = 0.15, 0.95, 1.0, 0.0
    L.new(vl.outputs["Value"], fall.inputs[0])
    off = N.new("ShaderNodeVectorMath"); off.operation = "ADD"; off.inputs[1].default_value = (i * 3.1, i * 1.7, i * 2.3); L.new(tc.outputs["Object"], off.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 1.8; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6; nz.inputs["Distortion"].default_value = 0.7
    L.new(off.outputs[0], nz.inputs["Vector"])
    nm = N.new("ShaderNodeMapRange"); nm.interpolation_type = "SMOOTHSTEP"; nm.inputs[1].default_value, nm.inputs[2].default_value, nm.inputs[3].default_value, nm.inputs[4].default_value = 0.40, 0.68, 0.0, 1.0
    L.new(nz.outputs["Fac"], nm.inputs[0])
    av = N.new("ShaderNodeValue"); av.name = av.label = "WISP_A"; wv = N.new("ShaderNodeValue"); wv.name = wv.label = "WISP_W"
    L.new(wv.outputs[0], nz.inputs["W"])
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; L.new(fall.outputs[0], m1.inputs[0]); L.new(nm.outputs[0], m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; m2.use_clamp = True; L.new(m1.outputs[0], m2.inputs[0]); L.new(av.outputs[0], m2.inputs[1])
    L.new(m2.outputs[0], pr.inputs["Alpha"])
    pr.inputs["Base Color"].default_value = (0.50, 0.62, 0.47, 1); pr.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in pr.inputs: pr.inputs["Specular IOR Level"].default_value = 0.0
    pr.inputs["Emission Color"].default_value = (0.40, 0.58, 0.38, 1); pr.inputs["Emission Strength"].default_value = 0.12
    me.materials.append(m)
    f0 = 1785 + i * 4; f1 = f0 + 30
    wind = Vector((0.45 + 0.05 * i + random.uniform(-0.08, 0.08), random.uniform(-0.1, 0.15), 0.75 + random.uniform(0.0, 0.25)))
    K(o, "location", 1, tuple(tip), ip="CONSTANT"); K(o, "location", f0, tuple(tip + Vector((0, 0, 0.15))), ip="SINE", ease="EASE_OUT"); K(o, "location", f1, tuple(tip + wind))
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", f0, (0.22, 0.22, 1), ip="SINE", ease="EASE_OUT")
    K(o, "scale", f1, (0.6 + 0.04 * i, 0.6 + 0.04 * i, 1), ip="CONSTANT"); K(o, "scale", f1 + 1, (0, 0, 0), ip="CONSTANT")
    ap = 'nodes["WISP_A"].outputs[0].default_value'; wp_ = 'nodes["WISP_W"].outputs[0].default_value'
    K(m.node_tree, ap, 1, 0.0, ip="CONSTANT"); K(m.node_tree, ap, f0, 0.0, ip="SINE", ease="EASE_OUT"); K(m.node_tree, ap, f0 + 4, 1.6, ip="SINE", ease="EASE_IN_OUT")
    K(m.node_tree, ap, f1, 0.0, ip="CONSTANT")
    K(m.node_tree, wp_, f0, 0.0, ip="LINEAR"); K(m.node_tree, wp_, f1, 0.9, ip="LINEAR")
log("3b 9 camera-facing wisp cards from stack tip, f1785-1847")

# ================================================================ 4a. tar: 3.5 cm, bevelled, glossy jet black, wipes f635-662, cool sheen
sc.frame_set(700)
outer = {"Tar_Coat_R": (0, 1, 3.26, 3.285), "Tar_Coat_L": (0, -1, -3.26, -3.285), "Tar_Coat_Back": (1, 1, 5.26, 5.285)}
for n, (ax, sgn, thr, newv) in outer.items():
    o = OB[n]; mw = o.matrix_world.copy(); mi = mw.inverted()
    for v in o.data.vertices:
        w = mw @ v.co
        if w[ax] * sgn > thr * sgn:
            w[ax] = newv; v.co = mi @ w
    o.data.update()
    if "Bevel" not in o.modifiers:
        b = o.modifiers.new("Bevel", "BEVEL"); b.width = 0.008; b.segments = 3; b.limit_method = "ANGLE"; b.harden_normals = True
    for p in o.data.polygons: p.use_smooth = True
    drop_fc(o, "scale")
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 634, (0, 0, 0), ip="CONSTANT")
    K(o, "scale", 635, (1, 1, 0.002), ip="SINE", ease="EASE_IN_OUT"); K(o, "scale", 662, (1, 1, 1))
tm = bpy.data.materials["Mat_Tar"]; tp = principled(tm)
for s in ("Base Color", "Roughness"):
    for l in list(tp.inputs[s].links): tm.node_tree.links.remove(l)
tp.inputs["Base Color"].default_value = (0.03, 0.03, 0.033, 1); tp.inputs["Roughness"].default_value = 0.18
if "Specular IOR Level" in tp.inputs: tp.inputs["Specular IOR Level"].default_value = 0.65
if "Coat Weight" in tp.inputs: tp.inputs["Coat Weight"].default_value = 0.35; tp.inputs["Coat Roughness"].default_value = 0.08
llc = bpy.data.collections.get("LL_Tar_Sheen") or bpy.data.collections.new("LL_Tar_Sheen")
for n in outer:
    if n not in llc.objects: llc.objects.link(OB[n])
ld = bpy.data.lights.get("LGT_Tar_Sheen") or bpy.data.lights.new("LGT_Tar_Sheen", "AREA")
ld.shape = "RECTANGLE"; ld.size, ld.size_y = 3.0, 0.25; ld.use_temperature = True; ld.temperature = 8500
lo = OB.get("LGT_Tar_Sheen") or bpy.data.objects.new("LGT_Tar_Sheen", ld); link(lo, "06_Lighting")
lo.location = (5.2, -0.18, -1.25); lo.rotation_euler = (0, math.radians(90), 0)      # vertical strip facing -X, grazes the tar edge
lo.light_linking.receiver_collection = llc
for f, v, ip in ((1, 0, "CONSTANT"), (628, 0, "SINE"), (640, 140, "CONSTANT"), (860, 140, "SINE"), (895, 0, "CONSTANT")):
    K(ld, "energy", f, v, ip=ip, ease="EASE_IN_OUT")
log("4a tar 3.5 cm + bevel + rough 0.18 + sheen light (linked)")

# ================================================================ 4b. backfill drops + settles onto the gravel f880-910
sc.frame_set(950)
for n in ("Backfill_R", "Backfill_L", "Backfill_Back", "Lawn_Backfill_R", "Lawn_Backfill_L", "Lawn_Backfill_Back"):
    o = OB[n]; L0 = Vector(o.location); lawn = n.startswith("Lawn")
    drop_fc(o, "scale"); drop_fc(o, "location"); o.scale = (1, 1, 1)
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 879, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 880, (1, 1, 1), ip="CONSTANT")
    d = 0
    keys = ((880 + d, 1.7, "QUAD", "EASE_IN"), (897 + d, -0.05, "SINE", "EASE_OUT"), (903 + d, 0.015, "SINE", "EASE_IN_OUT"), (910, 0.0, "LINEAR", "AUTO"))
    K(o, "location", 1, tuple(L0 + Vector((0, 0, 1.7))), ip="CONSTANT")
    for f, dz, ip, ease in keys: K(o, "location", f, tuple(L0 + Vector((0, 0, dz))), ip=ip, ease=ease)
for o in bpy.data.collections["T_Vegetation"].objects:
    if o.name.startswith("Grass_Clump") and abs(o.location.x) < 4.0 and o.location.y < 6.0:
        S = Vector(fc_max(o, "scale", i) or 1.0 for i in range(3)); drop_fc(o, "scale")
        K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 906, (0, 0, 0), ip="BACK", ease="EASE_OUT"); K(o, "scale", 915, tuple(S))
log("4b backfill drop 880-910, grass 906-915")

# ================================================================ 5. flat plank root out
r5 = OB.get("Root_Overhang_05")
if r5: bpy.data.objects.remove(r5, do_unlink=True); log("5 Root_Overhang_05 deleted")

# ================================================================ 6. horizon gap: matte far lawn + lower treeline/hill bases
lf = bpy.data.materials.get("Mat_Lawn_Far") or bpy.data.materials["Mat_Lawn_PH"].copy(); lf.name = "Mat_Lawn_Far"
fp = principled(lf)
for s in ("Roughness", "Specular IOR Level"):
    if s in fp.inputs:
        for l in list(fp.inputs[s].links): lf.node_tree.links.remove(l)
fp.inputs["Roughness"].default_value = 1.0
if "Specular IOR Level" in fp.inputs: fp.inputs["Specular IOR Level"].default_value = 0.0
gf = OB["Ground_Far"]; gf.data.materials[0] = lf
for n, dz in (("BG_Treeline_Near", -3.0), ("BG_Hills_Far", -4.0)):
    o = OB[n]; mw = o.matrix_world; mi = mw.inverted()
    for v in o.data.vertices:
        w = mw @ v.co
        if w.z < -0.5: w.z += dz; v.co = mi @ w
    o.data.update()
mc = bpy.data.materials["Mat_FX_Mist_Card_Near"]; mN = mc.node_tree.nodes; mL = mc.node_tree.links
if "BaseFade" not in mN:
    mp = principled(mc); src = mp.inputs["Alpha"].links[0].from_socket
    sp = next(n for n in mN if n.type == "SEPXYZ")
    bf = mN.new("ShaderNodeMapRange"); bf.name = "BaseFade"; bf.interpolation_type = "SMOOTHSTEP"
    bf.inputs[1].default_value, bf.inputs[2].default_value, bf.inputs[3].default_value, bf.inputs[4].default_value = 0.8, 2.8, 0.0, 1.0
    mL.new(sp.outputs["Z"], bf.inputs[0])
    mm = mN.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.use_clamp = True
    mL.new(src, mm.inputs[0]); mL.new(bf.outputs[0], mm.inputs[1]); mL.new(mm.outputs[0], mp.inputs["Alpha"])
log("6 Ground_Far matte, treeline/hills bases lowered, near mist card base fade z0.8-2.8")

# ================================================================ 7a. B04 wall sink: 22 cm + 1.5 deg over f270-300
for w in (OB["Wall_L"], OB["Wall_R"], OB["Wall_Back"]):
    sc.frame_set(420); z0 = w.location.z; x, y = w.location.x, w.location.y
    drop_fc(w, "location"); drop_fc(w, "rotation_euler")
    tilt = {"Wall_L": (0, -1, 0), "Wall_R": (0, 1, 0), "Wall_Back": (-1, 0, 0)}[w.name]; tilt = tuple(a * math.radians(1.5) for a in tilt)
    K(w, "location", 1, (x, y, z0 - 0.30), ip="CONSTANT"); K(w, "location", 270, (x, y, z0 - 0.30), ip="QUART", ease="EASE_IN_OUT")
    K(w, "location", 296, (x, y, z0 - 0.535), ip="SINE", ease="EASE_IN_OUT"); K(w, "location", 300, (x, y, z0 - 0.52), ip="CONSTANT")
    K(w, "location", 369, (x, y, z0 - 0.52), ip="BACK", ease="EASE_OUT"); K(w, "location", 383, (x, y, z0))
    K(w, "rotation_euler", 1, (0, 0, 0), ip="CONSTANT"); K(w, "rotation_euler", 270, (0, 0, 0), ip="QUART", ease="EASE_IN_OUT")
    K(w, "rotation_euler", 300, tilt, ip="CONSTANT"); K(w, "rotation_euler", 369, tilt, ip="BACK", ease="EASE_OUT"); K(w, "rotation_euler", 383, (0, 0, 0))
log("7a wall sink 22 cm / 1.5 deg f270-300")

# ================================================================ 7b. B21 shingles: fly off-frame up/right; dark underlayment stays
um = bpy.data.materials.get("Mat_Roof_Underlay") or bpy.data.materials.new("Mat_Roof_Underlay"); um.use_nodes = True
up = principled(um); up.inputs["Base Color"].default_value = (0.035, 0.033, 0.032, 1); up.inputs["Roughness"].default_value = 0.85
sc.frame_set(1850)
shingles = sorted(bpy.data.collections["P_House_Shingles_Detach"].objects, key=lambda o: o.name)
hc = bpy.data.collections["P_House"]
for o in shingles:
    if o.name.startswith("Shingle_Patch"): continue
    L0 = Vector(o.location); R0 = Vector(o.rotation_euler)
    for p in ("location", "rotation_euler", "scale"): drop_fc(o, p)
    o.location, o.rotation_euler, o.scale = L0, R0, (1, 1, 1)
    fs = 1861 + random.randint(0, 14)
    fly = L0 + Vector((random.uniform(9, 15), random.uniform(1, 4), random.uniform(13, 18)))
    K(o, "location", 1, tuple(L0), ip="CONSTANT"); K(o, "location", fs, tuple(L0), ip="SINE", ease="EASE_IN")
    K(o, "location", fs + 4, tuple(L0 + Vector((0.06, 0.04, 0.14))), ip="QUAD", ease="EASE_IN"); K(o, "location", fs + 30, tuple(fly), ip="CONSTANT")
    K(o, "rotation_euler", 1, tuple(R0), ip="CONSTANT"); K(o, "rotation_euler", fs + 2, tuple(R0), ip="QUAD", ease="EASE_IN")
    K(o, "rotation_euler", fs + 30, tuple(R0 + Vector((random.uniform(4, 9), random.uniform(-6, 6), random.uniform(-6, 6)))), ip="CONSTANT")
    K(o, "scale", 1, (1, 1, 1), ip="CONSTANT"); K(o, "scale", fs + 30, (1, 1, 1), ip="CONSTANT"); K(o, "scale", fs + 31, (0, 0, 0), ip="CONSTANT")
    pn = o.name.replace("Shingle_Detach", "Shingle_Patch")
    old = OB.get(pn)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    pt = bpy.data.objects.new(pn, o.data.copy()); hc.objects.link(pt)
    pt.data.materials.clear(); pt.data.materials.append(um)
    pt.parent = o.parent; pt.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    pt.rotation_euler = R0
    pt.location = L0 + Euler(R0).to_matrix() @ Vector((0, 0, -0.005))
    K(pt, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(pt, "scale", fs + 1, (0.97, 0.95, 0.55), ip="CONSTANT")
log("7b", len(shingles), "shingles fly +x/+z off-frame by fs+30; underlay patches persist")

# ================================================================ restore production + save
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; sc.eevee.taa_render_samples = 24
r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"
sc.frame_set(1)
bpy.ops.wm.save_mainfile(); log("SAVED", bpy.data.filepath)
