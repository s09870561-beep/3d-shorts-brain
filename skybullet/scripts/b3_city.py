# Sky-bullet city: procedural Mediterranean grid around the rooftop (rooftop floor z=0 sits on a 6-storey block, street z=-18).
# One mesh per distance band (near/mid/far), per-building colour attribute, facade window shader (night lights via "night").
import bpy, math, random, numpy as np
D = bpy.data; sc = bpy.context.scene; rng = np.random.default_rng(11)
STREET = -18.0; BLK = 64.0; ROAD = 12.0; R_MAX = 3600.0
TARGET = (-1024.0, -2816.0)   # S08b: the street where the tilted shot comes down (3.0 km away); gets near-band detail
HOT = [(0.0, 0.0), TARGET]
for n in ("CITY_near", "CITY_mid", "CITY_far", "CITY_ground", "CITY_hero_block", "CITY_walks"):
    if n in D.objects: D.objects.remove(D.objects[n])
col = D.collections["01_Terrain"]

PAL = np.array([[.80, .76, .66], [.78, .77, .74], [.78, .52, .42], [.78, .62, .36], [.80, .72, .46], [.66, .36, .24], [.50, .66, .66], [.78, .58, .58], [.62, .70, .56], [.56, .56, .54], [.79, .78, .75], [.80, .74, .62]])
WALKS = []
bands = {"near": [], "mid": [], "far": []}
def add_box(lst, x0, y0, x1, y1, z0, z1, c):
    lst.append((x0, y0, x1, y1, z0, z1, c))

n_cells = int(R_MAX // BLK) + 1; PARKS = []
for i in range(-n_cells, n_cells + 1):
    for j in range(-n_cells, n_cells + 1):
        cx, cy = i * BLK, j * BLK; d0 = math.hypot(cx, cy); d = min(math.hypot(cx - hx, cy - hy) for hx, hy in HOT)
        if d0 > R_MAX: continue
        coast = 1100 + 200 * math.sin(cx / 700) + 90 * math.sin(cx / 230 + 1.3)
        if cy > coast - BLK / 2: continue                                # sea to the north
        if rng.random() < .06 and d > 150: PARKS.append((cx, cy)); continue                     # park block
        band = "near" if d < 420 else ("mid" if d < 1400 else "far")
        bx0, by0, bx1, by1 = cx - BLK / 2 + ROAD / 2, cy - BLK / 2 + ROAD / 2, cx + BLK / 2 - ROAD / 2, cy + BLK / 2 - ROAD / 2
        if band != "far": WALKS.append((bx0 - 2.6, by0 - 2.6, bx1 + 2.6, by1 + 2.6, STREET, STREET + .16, (.5, .5, .5)))
        # split block into lots
        nx = rng.integers(2, 4) if band != "far" else 2; ny = rng.integers(2, 4) if band != "far" else 2
        xs = np.sort(np.r_[bx0, rng.uniform(bx0 + 8, bx1 - 8, nx - 1), bx1]); ys = np.sort(np.r_[by0, rng.uniform(by0 + 8, by1 - 8, ny - 1), by1])
        for a in range(nx):
            for b in range(ny):
                x0, x1, y0, y1 = xs[a] + .4, xs[a + 1] - .4, ys[b] + .4, ys[b + 1] - .4
                if abs(x0 + x1) / 2 < 20 and abs(y0 + y1) / 2 < 20: continue   # our hero building goes here
                fl = int(np.clip(rng.normal(6.5 - d0 / 900, 2.2), 2, 14)); h = fl * 3.1 + rng.uniform(.3, 1.2)
                c = PAL[rng.integers(len(PAL))] * rng.uniform(.92, 1.04)
                add_box(bands[band], x0, y0, x1, y1, STREET, STREET + h, c)
                w = rng.uniform(2, 4)
                if band != "far" and rng.random() < .55 and x1 - x0 > w * 1.3 + 3 and y1 - y0 > w * 1.3 + 3:   # rooftop stair hut / water tank
                    px = rng.uniform(x0 + 1, x1 - w - 1); py = rng.uniform(y0 + 1, y1 - w - 1)
                    add_box(bands[band], px, py, px + w, py + w * rng.uniform(.6, 1.2), STREET + h, STREET + h + rng.uniform(1.6, 2.8), c * .95)
                if band == "near" and rng.random() < .7:                # parapet ring
                    t = .25; z = STREET + h; hp = .9
                    for (a0, b0, a1, b1) in ((x0, y0, x1, y0 + t), (x0, y1 - t, x1, y1), (x0, y0, x0 + t, y1), (x1 - t, y0, x1, y1)):
                        add_box(bands[band], a0, b0, a1, b1, z, z + hp, c * 1.02)

def build(name, boxes):
    n = len(boxes); B = np.array([b[:6] for b in boxes]); C = np.array([b[6] for b in boxes])
    x0, y0, x1, y1, z0, z1 = B.T
    V = np.stack([np.c_[x0, y0, z0], np.c_[x1, y0, z0], np.c_[x1, y1, z0], np.c_[x0, y1, z0], np.c_[x0, y0, z1], np.c_[x1, y0, z1], np.c_[x1, y1, z1], np.c_[x0, y1, z1]], 1).reshape(-1, 3)
    F0 = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
    F = (F0[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4)
    me = D.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel().astype(np.float32))
    me.loops.add(len(F) * 4); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32))
    me.update(calc_edges=True)
    a = me.attributes.new("bcol", "FLOAT_COLOR", "FACE"); cc = np.repeat(np.c_[C, np.ones(n)], 6, 0); a.data.foreach_set("color", cc.ravel().astype(np.float32))
    r = me.attributes.new("bid", "FLOAT", "FACE"); r.data.foreach_set("value", np.repeat(rng.random(n), 6).astype(np.float32))
    o = D.objects.new(name, me); col.objects.link(o); return o

# ---------- city material
m = D.materials.get("M_City") or D.materials.new("M_City"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
out = N("ShaderNodeOutputMaterial"); bs = N("ShaderNodeBsdfPrincipled"); L(bs.outputs[0], out.inputs[0])
at = N("ShaderNodeAttribute"); at.attribute_name = "bcol"; ai = N("ShaderNodeAttribute"); ai.attribute_name = "bid"
geo = N("ShaderNodeNewGeometry"); sep = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sep.inputs[0])
sn = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sn.inputs[0])
ax = N("ShaderNodeMath"); ax.operation = "ABSOLUTE"; L(sn.outputs[0], ax.inputs[0]); ay = N("ShaderNodeMath"); ay.operation = "ABSOLUTE"; L(sn.outputs[1], ay.inputs[0])
az = N("ShaderNodeMath"); az.operation = "ABSOLUTE"; L(sn.outputs[2], az.inputs[0])
gx = N("ShaderNodeMath"); gx.operation = "GREATER_THAN"; L(ax.outputs[0], gx.inputs[0]); L(ay.outputs[0], gx.inputs[1])   # facade faces X -> use Y as u
u = N("ShaderNodeMix"); u.data_type = "FLOAT"; L(gx.outputs[0], u.inputs[0]); L(sep.outputs[0], u.inputs[2]); L(sep.outputs[1], u.inputs[3])
cmb = N("ShaderNodeCombineXYZ"); L(u.outputs[0], cmb.inputs[0]); L(sep.outputs[2], cmb.inputs[1])
br = N("ShaderNodeTexBrick"); br.offset = 0; br.squash = 1
br.inputs["Scale"].default_value = 1; br.inputs["Mortar Size"].default_value = 1.45; br.inputs["Brick Width"].default_value = 3.4; br.inputs["Row Height"].default_value = 3.1
br.inputs["Mortar Smooth"].default_value = .05; br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1); br.inputs["Mortar"].default_value = (0, 0, 0, 1)
L(cmb.outputs[0], br.inputs["Vector"])
# window mask: brick (not mortar), on vertical faces only, above the street-level floor
iv = N("ShaderNodeMath"); iv.operation = "LESS_THAN"; iv.inputs[1].default_value = .5; L(az.outputs[0], iv.inputs[0])
wm = N("ShaderNodeMath"); wm.operation = "MULTIPLY"; L(br.outputs["Fac"], wm.inputs[0]); wm2 = N("ShaderNodeMath"); wm2.operation = "SUBTRACT"; wm2.inputs[0].default_value = 1; L(wm.outputs[0], wm2.inputs[1])
win = N("ShaderNodeMath"); win.operation = "MULTIPLY"; L(wm2.outputs[0], win.inputs[0]); L(iv.outputs[0], win.inputs[1])
# brick Fac is 1 on mortar -> windows = 1 - Fac. (wm uses Fac*1)
L(br.outputs["Fac"], wm.inputs[1]) if False else None
wm.inputs[1].default_value = 1
# colours: wall = bcol, roof = darker grey/terracotta, window = dark glass
roofc = N("ShaderNodeValToRGB"); roofc.color_ramp.interpolation = "CONSTANT"; E = roofc.color_ramp.elements
E[0].position = 0; E[0].color = (.72, .71, .68, 1); E[1].position = .42; E[1].color = (.20, .20, .21, 1)
e_ = E.new(.62); e_.color = (.55, .27, .17, 1); e_ = E.new(.80); e_.color = (.62, .60, .55, 1); L(ai.outputs["Fac"], roofc.inputs[0])
isroof = N("ShaderNodeMath"); isroof.operation = "GREATER_THAN"; isroof.inputs[1].default_value = .9; L(az.outputs[0], isroof.inputs[0])
wall = N("ShaderNodeMix"); wall.data_type = "RGBA"; wc = [s for s in wall.inputs if s.type == "RGBA"]; L(isroof.outputs[0], wall.inputs[0]); L(at.outputs["Color"], wc[0]); L(roofc.outputs["Color"], wc[1])
glass = N("ShaderNodeMix"); glass.data_type = "RGBA"; gc = [s for s in glass.inputs if s.type == "RGBA"]; L(win.outputs[0], glass.inputs[0]); L(next(o for o in wall.outputs if o.type == "RGBA"), gc[0])
# window fill varies: dark glass / pale shutters / green shutters (one white-noise value per window cell)
wv0 = N("ShaderNodeTexWhiteNoise"); wv0.noise_dimensions = "3D"; sn0 = N("ShaderNodeVectorMath"); sn0.operation = "SNAP"; sn0.inputs[1].default_value = (3.4, 3.4, 3.1)
L(geo.outputs["Position"], sn0.inputs[0]); L(sn0.outputs[0], wv0.inputs["Vector"])
wcr = N("ShaderNodeValToRGB"); wcr.color_ramp.interpolation = "CONSTANT"; E2 = wcr.color_ramp.elements
E2[0].position = 0; E2[0].color = (.07, .09, .11, 1); E2[1].position = .62; E2[1].color = (.46, .42, .36, 1); e2 = E2.new(.80); e2.color = (.20, .30, .22, 1); e2 = E2.new(.92); e2.color = (.12, .14, .17, 1)
L(wv0.outputs["Value"], wcr.inputs[0]); L(wcr.outputs["Color"], gc[1])
L(next(o for o in glass.outputs if o.type == "RGBA"), bs.inputs["Base Color"])
rg = N("ShaderNodeMapRange"); rg.inputs[3].default_value = .85; rg.inputs[4].default_value = .18; L(win.outputs[0], rg.inputs[0]); L(rg.outputs[0], bs.inputs["Roughness"])
# night: random windows emit warm light
wn = N("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "3D"
fl = N("ShaderNodeVectorMath"); fl.operation = "SNAP"; fl.inputs[1].default_value = (3.4, 3.4, 3.1); L(geo.outputs["Position"], fl.inputs[0]); L(fl.outputs[0], wn.inputs["Vector"])
on = N("ShaderNodeMath"); on.operation = "GREATER_THAN"; on.inputs[1].default_value = .45; L(wn.outputs["Value"], on.inputs[0])
nat = N("ShaderNodeAttribute"); nat.attribute_type = "VIEW_LAYER"; nat.attribute_name = "night"
e1 = N("ShaderNodeMath"); e1.operation = "MULTIPLY"; L(on.outputs[0], e1.inputs[0]); L(win.outputs[0], e1.inputs[1])
e2 = N("ShaderNodeMath"); e2.operation = "MULTIPLY"; L(e1.outputs[0], e2.inputs[0]); L(nat.outputs["Fac"], e2.inputs[1])
e3 = N("ShaderNodeMath"); e3.operation = "MULTIPLY"; e3.inputs[1].default_value = 6; L(e2.outputs[0], e3.inputs[0])
bs.inputs["Emission Color"].default_value = (1, .66, .32, 1); L(e3.outputs[0], bs.inputs["Emission Strength"])

for k, v in bands.items():
    o = build("CITY_" + k, v); o.data.materials.append(m)
    print(k, len(v), "boxes")
wk = build("CITY_walks", WALKS); wmat = D.materials.get("M_Walk") or D.materials.new("M_Walk"); wmat.use_nodes = True
wb_ = next(n for n in wmat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); wb_.inputs["Base Color"].default_value = (.52, .50, .47, 1); wb_.inputs["Roughness"].default_value = .9; wk.data.materials.append(wmat)
# hero block under the terrace: 6 storeys, top at z=0, a little larger than the terrace
hb = build("CITY_hero_block", [(-8.3, -7.3, 8.3, 7.3, STREET, -.3, PAL[2])]); hb.data.materials.append(m)
# ground: asphalt to the horizon, darkening with distance via haze in the world

# the 26 m floor slab is too big now: trim to the terrace
# (ROOF_FLOOR was trimmed to 16.3 x 14.3 m once, in the mesh data)
# sea + beach + parks
for n in ("CITY_sea", "CITY_beach", "CITY_parks", "CITY_ground"):
    if n in D.objects: D.objects.remove(D.objects[n])
xs_ = np.linspace(-30000, 30000, 1201); xc = np.clip(xs_, -R_MAX - 200, R_MAX + 200)
cy_ = 1100 + 200 * np.sin(xs_ / 700) + 90 * np.sin(xs_ / 230 + 1.3) - 20
def strip(name, y_lo, y_hi, z, mat_):
    V_ = [(x, yl, z) for x, yl in zip(xs_, y_lo)] + [(x, yh, z) for x, yh in zip(xs_, y_hi)]; n_ = len(xs_)
    F_ = [(i, i + 1, n_ + i + 1, n_ + i) for i in range(n_ - 1)]
    me_ = D.meshes.new(name); me_.from_pydata(V_, [], F_); me_.materials.append(mat_); o_ = D.objects.new(name, me_); col.objects.link(o_); return o_
sea = D.materials.get("M_Sea") or D.materials.new("M_Sea"); sea.use_nodes = True; snt = sea.node_tree; sb = next(n for n in snt.nodes if n.type == "BSDF_PRINCIPLED")
sb.inputs["Base Color"].default_value = (.03, .16, .22, 1); sb.inputs["Roughness"].default_value = .08
wv = snt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = .02; wv.inputs["Distortion"].default_value = 6; wv.inputs["Detail"].default_value = 4
nzw = snt.nodes.new("ShaderNodeTexNoise"); nzw.inputs["Scale"].default_value = .15; nzw.inputs["Detail"].default_value = 8
ad_ = snt.nodes.new("ShaderNodeMath"); ad_.operation = "ADD"; snt.links.new(wv.outputs["Fac"], ad_.inputs[0]); snt.links.new(nzw.outputs["Fac"], ad_.inputs[1])
bp_ = snt.nodes.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = .25; bp_.inputs["Distance"].default_value = .5; snt.links.new(ad_.outputs[0], bp_.inputs["Height"]); snt.links.new(bp_.outputs[0], sb.inputs["Normal"])
sand = D.materials.get("M_Sand") or D.materials.new("M_Sand"); sand.use_nodes = True; nb_ = next(n for n in sand.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); nb_.inputs["Base Color"].default_value = (.74, .64, .48, 1); nb_.inputs["Roughness"].default_value = .95
strip("CITY_sea", cy_ + 38, np.full_like(xs_, 30000), STREET - .6, sea)
# ground: asphalt from the far south up to the beach only (it used to cover the sea)
gm = D.materials.get("M_Asphalt") or D.materials.new("M_Asphalt"); gm.use_nodes = True; b = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Base Color"].default_value = (.11, .11, .115, 1); b.inputs["Roughness"].default_value = .9
# beyond the modelled city the ground carries a painted city: 64 m blocks, roads dark, roofs from the palette
gnt = gm.node_tree; GN_ = gnt.nodes.new; GL = gnt.links.new
for n_ in [n_ for n_ in gnt.nodes if n_.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL")]: gnt.nodes.remove(n_)
gg = GN_("ShaderNodeNewGeometry"); gbr = GN_("ShaderNodeTexBrick"); gbr.offset = 0; gbr.squash = 1
gbr.inputs["Scale"].default_value = 1; gbr.inputs["Mortar Size"].default_value = 9; gbr.inputs["Brick Width"].default_value = 32; gbr.inputs["Row Height"].default_value = 32
gbr.inputs["Color1"].default_value = (1, 1, 1, 1); gbr.inputs["Color2"].default_value = (1, 1, 1, 1); gbr.inputs["Mortar"].default_value = (0, 0, 0, 1); GL(gg.outputs["Position"], gbr.inputs["Vector"])
gwn = GN_("ShaderNodeTexWhiteNoise"); gwn.noise_dimensions = "3D"; gsn = GN_("ShaderNodeVectorMath"); gsn.operation = "SNAP"; gsn.inputs[1].default_value = (32, 32, 1000); GL(gg.outputs["Position"], gsn.inputs[0]); GL(gsn.outputs[0], gwn.inputs["Vector"])
gcr = GN_("ShaderNodeValToRGB"); gcr.color_ramp.interpolation = "CONSTANT"; GE = gcr.color_ramp.elements
GE[0].position = 0; GE[0].color = (.70, .66, .58, 1); GE[1].position = .3; GE[1].color = (.52, .28, .18, 1)
for pos_, c_ in ((.45, (.62, .60, .55, 1)), (.62, (.24, .24, .25, 1)), (.75, (.74, .70, .62, 1)), (.9, (.30, .38, .20, 1))):
    e_ = GE.new(pos_); e_.color = c_
GL(gwn.outputs["Value"], gcr.inputs[0])
gmx = GN_("ShaderNodeMix"); gmx.data_type = "RGBA"; gcs = [x for x in gmx.inputs if x.type == "RGBA"]; gcs[0].default_value = (.11, .11, .115, 1); GL(gcr.outputs["Color"], gcs[1])
ginv = GN_("ShaderNodeMath"); ginv.operation = "SUBTRACT"; ginv.inputs[0].default_value = 1; GL(gbr.outputs["Fac"], ginv.inputs[1]); GL(ginv.outputs[0], gmx.inputs[0])
GL(next(o for o in gmx.outputs if o.type == "RGBA"), b.inputs["Base Color"])
strip("CITY_ground", np.full_like(xs_, -30000), cy_ + 2, STREET - .05, gm)
strip("CITY_beach", cy_, cy_ + 40, STREET - .02, sand)
park = D.materials.get("M_Park") or D.materials.new("M_Park"); park.use_nodes = True; pn_ = park.node_tree; pb2 = next(n for n in pn_.nodes if n.type == "BSDF_PRINCIPLED")
pnz = pn_.nodes.new("ShaderNodeTexNoise"); pnz.inputs["Scale"].default_value = .08; pnz.inputs["Detail"].default_value = 6
pcr = pn_.nodes.new("ShaderNodeValToRGB"); pcr.color_ramp.elements[0].color = (.10, .20, .07, 1); pcr.color_ramp.elements[1].color = (.30, .38, .16, 1); pn_.links.new(pnz.outputs[0], pcr.inputs[0]); pn_.links.new(pcr.outputs[0], pb2.inputs["Base Color"]); pb2.inputs["Roughness"].default_value = .95
pv, pf = [], []
for (cx, cy) in PARKS:
    k = len(pv); h_ = BLK / 2 - ROAD / 2; pv += [(cx - h_, cy - h_, STREET + .03), (cx + h_, cy - h_, STREET + .03), (cx + h_, cy + h_, STREET + .03), (cx - h_, cy + h_, STREET + .03)]; pf.append((k, k + 1, k + 2, k + 3))
pme = D.meshes.new("CITY_parks"); pme.from_pydata(pv, [], pf); pme.materials.append(park); po = D.objects.new("CITY_parks", pme); col.objects.link(po)
for n in ("CITY_near", "CITY_mid", "CITY_far", "CITY_hero_block", "CITY_walks"):
    me_ = D.objects[n].data; me_.polygons.foreach_set("use_smooth", np.zeros(len(me_.polygons), bool)); me_.update()
print("city ok", len(PARKS), "parks")
