# LUCAS: Iwo Jima set (procedural terrain is allowed: layered earth / cutters). Run in the GUI (exec), re-runnable.
# Trench runs along X, centred near y = 0, floor at z = -TD. Camera works inside it. Mount Suribachi far behind (+Y).
import bpy, math, numpy as np
D = bpy.data; sc = bpy.context.scene
col = lambda n: D.collections[n]
def kill(name):
    o = D.objects.get(name)
    if o: D.objects.remove(o)

TD, WB, WT = 1.25, .70, 1.25          # trench depth, bottom width, top width
def trench_y(x):                      # zig-zag centreline (fire-trench traverse, soft corners)
    p = 4.2; t = (x / p) % 1.0
    return .35 * (np.abs(t - .5) * 4 - 1) * 1.0
def height(x, y):
    rng = np.random.default_rng(7)
    h = .12 * np.sin(x * .21 + 1.3) * np.cos(y * .17) + .08 * np.sin(x * .53 + y * .41)
    h += .9 * np.clip((y - 6) / 18, 0, 1) ** 1.6 + .5 * np.clip((y - 16) / 10, 0, 1)   # terraces rising inland (+Y)
    h += -.4 * np.clip((-y - 8) / 20, 0, 1)                                            # falling toward the beach (-Y)
    # shell craters
    for cx, cy, r, d in ((3.5, 4.2, 1.6, .55), (-5.0, -3.8, 2.1, .7), (9.0, -2.5, 1.3, .4), (-11, 5, 2.6, .8), (14, 7, 2.0, .6), (-2.5, 9.5, 1.8, .5)):
        q = ((x - cx) ** 2 + (y - cy) ** 2) / r ** 2
        h += -d * np.exp(-q * 2.2) + .18 * d * np.exp(-((np.sqrt(q) - 1.05) ** 2) * 18)
    # trench carve + parapet lips
    dy = np.abs(y - trench_y(x))
    wall = np.clip((dy - WB / 2) / ((WT - WB) / 2), 0, 1)
    carve = (1 - wall ** 1.3) * TD
    lip = .28 * np.exp(-((dy - WT / 2 - .35) ** 2) / .09)
    inside = np.abs(x) < 26
    h = np.where(inside, h - carve * (np.clip(26 - np.abs(x), 0, 3) / 3) + lip * (np.clip(26 - np.abs(x), 0, 3) / 3), h)
    return h

# ---------------- terrain mesh (dense near the origin)
kill("IWO_GROUND")
n = 330; u = np.linspace(-1, 1, n); s = np.sign(u) * np.abs(u) ** 2.1 * 70
X, Y = np.meshgrid(s, s * .9 + 8)
Z = height(X, Y)
rng = np.random.default_rng(3); Z += rng.normal(0, .006, Z.shape)
verts = np.stack([X, Y, Z], -1).reshape(-1, 3)
ii = np.arange(n * n).reshape(n, n)
faces = np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], -1).reshape(-1, 4)
me = D.meshes.new("IWO_GROUND"); me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel())
me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4)); me.polygons.foreach_set("loop_total", np.full(len(faces), 4))
me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
g = D.objects.new("IWO_GROUND", me); col("01_Terrain").objects.link(g)

# ---------------- ash material
def ash_mat():
    m = D.materials.get("M_Ash") or D.materials.new("M_Ash"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial"); b = N("ShaderNodeBsdfPrincipled"); L(b.outputs[0], out.inputs[0])
    tc = N("ShaderNodeTexCoord"); geo = N("ShaderNodeNewGeometry")
    big = N("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = .35; big.inputs["Detail"].default_value = 5; L(tc.outputs["Object"], big.inputs["Vector"])
    mid = N("ShaderNodeTexNoise"); mid.inputs["Scale"].default_value = 6; mid.inputs["Detail"].default_value = 8; L(tc.outputs["Object"], mid.inputs["Vector"])
    grain = N("ShaderNodeTexVoronoi"); grain.inputs["Scale"].default_value = 900; L(tc.outputs["Object"], grain.inputs["Vector"])
    # colour: grey-black volcanic ash, lighter dry crust on slopes facing up, darker damp in the trench floor
    cr = N("ShaderNodeValToRGB"); e = cr.color_ramp.elements; e[0].color = (.055, .052, .05, 1); e[1].color = (.17, .16, .15, 1); e[0].position = .3; e[1].position = .75
    L(big.outputs[0], cr.inputs[0])
    sep = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sep.inputs[0])
    up = N("ShaderNodeMapRange"); up.inputs[1].default_value = .55; up.inputs[2].default_value = .95; L(sep.outputs[2], up.inputs[0])
    m1 = N("ShaderNodeMix"); m1.data_type = "RGBA"; m1.inputs[7].default_value = (.20, .19, .175, 1)
    f1 = N("ShaderNodeMath"); f1.operation = "MULTIPLY"; L(up.outputs[0], f1.inputs[0]); L(mid.outputs[0], f1.inputs[1])
    L(f1.outputs[0], m1.inputs[0]); L(cr.outputs[0], m1.inputs[6])
    # grain sparkle-free speckle
    sp = N("ShaderNodeMapRange"); sp.inputs[1].default_value = .0; sp.inputs[2].default_value = .25; sp.inputs[3].default_value = .75; sp.inputs[4].default_value = 1.08
    L(grain.outputs["Distance"], sp.inputs[0])
    m2 = N("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs[0].default_value = 1
    L(m1.outputs[2], m2.inputs[6]); cc = N("ShaderNodeCombineColor"); L(sp.outputs[0], cc.inputs[0]); L(sp.outputs[0], cc.inputs[1]); L(sp.outputs[0], cc.inputs[2]); L(cc.outputs[0], m2.inputs[7])
    ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .45; L(m2.outputs[2], ao.inputs["Color"])
    m3 = N("ShaderNodeMix"); m3.data_type = "RGBA"; m3.blend_type = "MULTIPLY"; m3.inputs[0].default_value = .35; L(m2.outputs[2], m3.inputs[6]); L(ao.outputs["Color"], m3.inputs[7])
    L(m3.outputs[2], b.inputs["Base Color"])
    rr = N("ShaderNodeMapRange"); rr.inputs[3].default_value = .82; rr.inputs[4].default_value = .95; L(mid.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs["Roughness"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .004
    hb = N("ShaderNodeMath"); hb.operation = "ADD"; L(grain.outputs["Distance"], hb.inputs[0]); L(mid.outputs[0], hb.inputs[1])
    L(hb.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    return m
me.materials.append(ash_mat())

# ---------------- Mount Suribachi (169 m, ~1 km away, hazed by distance)
kill("SURIBACHI")
n2 = 120; a = np.linspace(0, 2 * np.pi, n2, endpoint=False); r = np.linspace(0, 1, 60)
A, R = np.meshgrid(a, r); rad = R * 520
H = 169 * np.clip(1 - R ** 1.25, 0, 1) ** 1.1 * (1 + .08 * np.sin(A * 7) * R + .05 * np.sin(A * 17 + 2) * R)
H -= 22 * np.exp(-(R / .12) ** 2)                       # summit crater
cx, cy = -420, 980
V2 = np.stack([cx + rad * np.cos(A), cy + rad * np.sin(A) * .8, H - 6], -1).reshape(-1, 3)
jj = np.arange(60 * n2).reshape(60, n2)
F2 = np.stack([jj[:-1], np.roll(jj[:-1], -1, 1), np.roll(jj[1:], -1, 1), jj[1:]], -1).reshape(-1, 4)
m2 = D.meshes.new("SURIBACHI"); m2.from_pydata(V2.tolist(), [], F2.tolist()); m2.update()
for p in m2.polygons: p.use_smooth = True
sb = D.objects.new("SURIBACHI", m2); col("01_Terrain").objects.link(sb)
ms = D.materials.get("M_Suribachi") or D.materials.new("M_Suribachi"); ms.use_nodes = True; nt = ms.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
out = N("ShaderNodeOutputMaterial"); b = N("ShaderNodeBsdfPrincipled"); b.inputs["Roughness"].default_value = .92
nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .02; nz.inputs["Detail"].default_value = 8
cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.07, .065, .06, 1); cr.color_ramp.elements[1].color = (.16, .15, .13, 1); L(nz.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs["Base Color"])
bp = N("ShaderNodeBump"); bp.inputs["Distance"].default_value = 4; nz2 = N("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = .08; nz2.inputs["Detail"].default_value = 10
L(nz2.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
cd = N("ShaderNodeCameraData"); fog = N("ShaderNodeMapRange"); fog.inputs[1].default_value = 200; fog.inputs[2].default_value = 1600; fog.inputs[4].default_value = .62
L(cd.outputs["View Distance"], fog.inputs[0])
hz = N("ShaderNodeEmission"); hz.inputs["Color"].default_value = (.62, .66, .70, 1); hz.inputs["Strength"].default_value = 1.0
mx = N("ShaderNodeMixShader"); L(fog.outputs[0], mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(hz.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
m2.materials.append(ms)

# ---------------- world: painted sky for the camera, smooth sky light for the scene
W = sc.world or D.worlds.new("W_LUCAS"); sc.world = W; W.use_nodes = True; nt = W.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -.02; mr.inputs[2].default_value = .55; L(sp.outputs[2], mr.inputs[0])
pw = N("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = .55; L(mr.outputs[0], pw.inputs[0])
grad = N("ShaderNodeValToRGB"); e = grad.color_ramp.elements; e[0].color = (.74, .74, .73, 1); e[1].color = (.26, .42, .68, 1)
el = grad.color_ramp.elements.new(.35); el.color = (.52, .62, .74, 1); L(pw.outputs[0], grad.inputs[0])
cl = N("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 2.2; cl.inputs["Detail"].default_value = 9; cl.inputs["Roughness"].default_value = .62
mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 3.2); L(tc.outputs["Generated"], mp.inputs[0]); L(mp.outputs[0], cl.inputs["Vector"])
cm = N("ShaderNodeMapRange"); cm.inputs[1].default_value = .52; cm.inputs[2].default_value = .78; L(cl.outputs[0], cm.inputs[0])
hm = N("ShaderNodeMapRange"); hm.inputs[1].default_value = .02; hm.inputs[2].default_value = .25; L(sp.outputs[2], hm.inputs[0])
cf = N("ShaderNodeMath"); cf.operation = "MULTIPLY"; L(cm.outputs[0], cf.inputs[0]); L(hm.outputs[0], cf.inputs[1])
cf2 = N("ShaderNodeMath"); cf2.operation = "MULTIPLY"; cf2.inputs[1].default_value = .85; L(cf.outputs[0], cf2.inputs[0])
mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = (.93, .92, .90, 1); L(cf2.outputs[0], mx.inputs[0]); L(grad.outputs[0], mx.inputs[6])
lp = N("ShaderNodeLightPath")
amb = N("ShaderNodeMix"); amb.data_type = "RGBA"; amb.inputs[6].default_value = (.50, .58, .70, 1); L(lp.outputs["Is Camera Ray"], amb.inputs[0]); L(mx.outputs[2], amb.inputs[7])
bg = N("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.0; L(amb.outputs[2], bg.inputs["Color"])
st = N("ShaderNodeMapRange"); st.inputs[3].default_value = .55; st.inputs[4].default_value = 1.15; L(lp.outputs["Is Camera Ray"], st.inputs[0]); L(st.outputs[0], bg.inputs["Strength"])
out = N("ShaderNodeOutputWorld"); L(bg.outputs[0], out.inputs[0])

# ---------------- key sun + cool rim
for nm, typ in (("KEY_SUN", "SUN"), ("RIM_SUN", "SUN")):
    kill(nm)
k = D.lights.new("KEY_SUN", "SUN"); k.energy = 4.2; k.angle = math.radians(1.2); k.color = (1, .91, .80)
ko = D.objects.new("KEY_SUN", k); col("07_Lights").objects.link(ko); ko.rotation_euler = (math.radians(50), 0, math.radians(-35))
r_ = D.lights.new("RIM_SUN", "SUN"); r_.energy = .9; r_.angle = math.radians(4); r_.color = (.78, .86, 1.0); r_.use_shadow = False
ro = D.objects.new("RIM_SUN", r_); col("07_Lights").objects.link(ro); ro.rotation_euler = (math.radians(70), 0, math.radians(150))
print("iwo ok", len(me.polygons))
