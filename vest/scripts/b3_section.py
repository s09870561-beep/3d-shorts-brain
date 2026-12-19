# Section cap SECTION_CAP: a 2 mm grid plane at x = XC (the impact plane) textured with a painted tissue section
# (shirt, skin, fat, pectoral muscle, ribs in intercostal muscle, pleura, lung, heart; vest carrier + Kevlar layers in front).
# The paint is computed from the shirt outline at x = XC (slice_x07.json, officer standing pose) by an exact distance field.
# Shown only in section shots; gets the DENT modifier so it bulges with the vest.
import bpy, bmesh, json, math, numpy as np
D = bpy.data; S = bpy.context.scene
XC = .07; RES = .0005
Y0, Y1, Z0, Z1 = -.175, .185, .94, 1.56
sl = json.load(open(r"D:\3d shorts\vest\scripts\slice_x07.json"))
shirt = np.array(max(sl["Navy_Shirt_Low002"], key=len), float)          # (y, z), open at the bottom
if shirt[0, 0] < shirt[-1, 0]: shirt = shirt[::-1]
poly = np.vstack([shirt, shirt[:1]])                                     # close with a straight bottom edge
vest_chains = [np.array(c, float) for c in sl["Group63731"] if len(c) >= 8]

ny, nz = int((Y1 - Y0) / RES), int((Z1 - Z0) / RES)
gy = Y0 + (np.arange(ny) + .5) * RES; gz = Z0 + (np.arange(nz) + .5) * RES
PY, PZ = np.meshgrid(gy, gz)                                             # rows = z, cols = y
P = np.c_[PY.ravel(), PZ.ravel()]

def seg_dist(P, A, B):
    out = np.full(len(P), 9.0)
    for i in range(0, len(P), 60000):
        p = P[i:i + 60000, None, :]; a = A[None]; ab = (B - A)[None]
        t = np.clip(((p - a) * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-12), 0, 1)
        d = np.linalg.norm(p - (a + ab * t[..., None]), axis=-1); out[i:i + 60000] = d.min(1)
    return out
def inside(P, poly):
    x, y = P[:, 0], P[:, 1]; c = np.zeros(len(P), bool)
    for (x1, y1), (x2, y2) in zip(poly[:-1], poly[1:]):
        m = (y1 > y) != (y2 > y)
        xi = x1 + (y - y1) * (x2 - x1) / ((y2 - y1) if y2 != y1 else 1e-12)
        c ^= m & (x < xi)
    return c
ins = inside(P, poly)
d = seg_dist(P, poly[:-1], poly[1:])
dv = np.full(len(P), 9.0)
for c in vest_chains: dv = np.minimum(dv, seg_dist(P, c[:-1], c[1:]))

rng = np.random.default_rng(4)
def vnoise(scale, seed):   # smooth value noise on the grid
    g = np.random.default_rng(seed).random((int(nz * RES / scale) + 3, int(ny * RES / scale) + 3))
    zi = (PZ - Z0) / scale; yi = (PY - Y0) / scale; z0 = zi.astype(int); y0 = yi.astype(int); fz = zi - z0; fy = yi - y0
    fz = fz * fz * (3 - 2 * fz); fy = fy * fy * (3 - 2 * fy)
    a = g[z0, y0]; b = g[z0, y0 + 1]; c = g[z0 + 1, y0]; e = g[z0 + 1, y0 + 1]
    return ((a * (1 - fy) + b * fy) * (1 - fz) + (c * (1 - fy) + e * fy) * fz).ravel()
n1 = vnoise(.004, 1); n2 = vnoise(.0012, 2); n3 = vnoise(.015, 3)

C = {"shirt": (.10, .15, .30), "skin": (.74, .50, .42), "fat": (.80, .68, .40), "muscle": (.56, .17, .15), "inter": (.44, .13, .12),
     "bone": (.78, .74, .62), "spongy": (.66, .50, .36), "pleura": (.74, .58, .56), "lung": (.76, .46, .46), "heart": (.50, .10, .10),
     "carrier": (.08, .12, .25), "kev": (.80, .62, .14), "kev2": (.62, .46, .08)}
col = np.zeros((len(P), 3)); a = np.zeros(len(P))
front = P[:, 0] < .0
fat_t = np.where(front, .012, .009); mus_t = np.where(front, .030, .040)
L = [(.0015, "shirt"), (.0040, "skin")]
def setc(m, k, jitter=0.0, nz_=None):
    c = np.array(C[k]); v = c[None] * (1 + jitter * ((nz_ if nz_ is not None else n1) - .5))[:, None]
    col[m] = np.clip(v[m], .03, .80)
m = ins
setc(m, "lung", .5, n1 * .6 + n2 * .4)
setc(m & (d < .052), "pleura", .1)
setc(m & (d < .050), "inter", .25, n2)
setc(m & (d < .004 + fat_t + mus_t), "muscle", .35, (np.sin((P[:, 1] * 900 + n3 * 25)) * .5 + .5) * .5 + n2 * .5)
setc(m & (d < .004 + fat_t), "fat", .25, n1)
setc(m & (d < .004), "skin", .12)
setc(m & (d < .0015), "shirt", .15, n2)
# heart (left ventricle region at x = 7 cm), behind the front ribs: pericardium line, myocardium wall, chamber
hy, hz, ry, rz = -.004, 1.190, .048, .062
he = ((P[:, 0] - hy) / ry) ** 2 + ((P[:, 1] - hz) / rz) ** 2
setc(m & (he < 1.08) & (d > .053), "pleura", .1)
setc(m & (he < 1.0) & (d > .053), "heart", .3, n1)
C["chamber"] = (.36, .10, .10); setc(m & (he < .38) & (d > .053), "chamber", .2, n2)
# ribs: ovals at depth 42 mm along the outline, front z 1.02-1.42 every 26 mm, back z 1.00-1.48 every 24 mm
pts = np.array(shirt); seglen = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.r_[0, np.cumsum(seglen)]
def at_s(q):
    p = np.array([np.interp(q, s, pts[:, 0]), np.interp(q, s, pts[:, 1])])
    p2 = np.array([np.interp(q + .002, s, pts[:, 0]), np.interp(q + .002, s, pts[:, 1])]); t = (p2 - p) / max(np.linalg.norm(p2 - p), 1e-9)
    return p, t
ribs = []
for q in np.arange(0, s[-1], .0025):
    p, t = at_s(q); nrm = np.array([t[1], -t[0]])
    c = p + nrm * .042
    if not inside(c[None], poly)[0]: nrm = -nrm; c = p + nrm * .042
    zf = c[1]
    if (c[0] < 0 and 1.02 <= zf <= 1.43) or (c[0] > 0 and 1.00 <= zf <= 1.49): ribs.append((c, t))
sel = []; last = None
for c, t in ribs:
    step = .031 if c[0] < 0 else .029
    if last is None or np.linalg.norm(c - last) >= step or (c[0] * last[0] < 0): sel.append((c, t)); last = c
for c, t in sel:
    if c[0] > 0 and c[1] > 1.49: continue
    u = (P - c) @ t; v = (P - c) @ np.array([t[1], -t[0]])
    e = (u / .0080) ** 2 + (v / .0058) ** 2
    setc(m & (e < 1), "bone", .08); setc(m & (e < .55), "spongy", .35, n2)
a[m] = 1
# vest panel: carrier + Kevlar layers between the vest surface and the shirt (front and back panels)
Q = []; G = []
for c in vest_chains:
    L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    for q in np.arange(0, L_[-1], .001): Q.append([np.interp(q, L_, c[:, 0]), np.interp(q, L_, c[:, 1])])
Q = np.array(Q); G = seg_dist(Q, poly[:-1], poly[1:])
cand = np.where((~ins) & (dv < .02) & (d < .02))[0]
gi = np.empty(len(cand), int)
for i in range(0, len(cand), 20000):
    pp = P[cand[i:i + 20000]]; gi[i:i + 20000] = np.argmin(((pp[:, None, :] - Q[None]) ** 2).sum(-1), axis=1)
g = G[gi]; ok = (d[cand] + dv[cand] <= g + .0015) & (g < .02)
vm = np.zeros(len(P), bool); vm[cand[ok]] = True
kl = np.floor(np.clip((dv - .0015) / .0011, 0, 99)).astype(int)
col[vm] = np.where(((kl % 2) == 0)[vm, None], C["kev"], C["kev2"]) * (1 + .15 * (n2[vm, None] - .5))
cm = vm & ((dv < .0015) | (d < .0012) | (P[:, 1] > 1.47) | (P[:, 1] < 1.08)); col[cm] = np.array(C["carrier"]) * (1 + .3 * (n2[cm, None] - .5))
a[vm] = 1
# image
img = D.images.get("SECTION_PAINT")
if img and (img.size[0] != ny or img.size[1] != nz): D.images.remove(img); img = None
if img is None: img = D.images.new("SECTION_PAINT", ny, nz, alpha=True, float_buffer=False)
img.colorspace_settings.name = "sRGB"
lin = np.where(col <= .0031308, col * 12.92, 1.055 * np.power(col, 1 / 2.4) - .055)      # albedo is linear -> store sRGB
px = np.c_[lin, a].astype(np.float32)
img.pixels.foreach_set(px.ravel()); img.pack()
hgt = D.images.get("SECTION_HEIGHT")
if hgt and (hgt.size[0] != ny or hgt.size[1] != nz): D.images.remove(hgt); hgt = None
if hgt is None: hgt = D.images.new("SECTION_HEIGHT", ny, nz, alpha=False, float_buffer=False)
h = (n2 * .5 + n1 * .5) * ins
h = np.c_[h, h, h, np.ones(len(P))].astype(np.float32); hgt.pixels.foreach_set(h.ravel()); hgt.pack(); hgt.colorspace_settings.name = "Non-Color"

# mesh: 2 mm grid plane in the YZ plane at x = XC - 0.2 mm, UV = (y, z) normalised; faces fully outside are dropped
step = .002; ys = np.arange(Y0, Y1 + 1e-9, step); zs = np.arange(Z0, Z1 + 1e-9, step)
mask = a.reshape(nz, ny)
bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
V = [[bm.verts.new((XC - .0002, y, z)) for y in ys] for z in zs]
for i in range(len(zs) - 1):
    for j in range(len(ys) - 1):
        r0 = int((zs[i] - Z0) / RES); r1 = min(nz - 1, int((zs[i + 1] - Z0) / RES)); c0 = int((ys[j] - Y0) / RES); c1 = min(ny - 1, int((ys[j + 1] - Y0) / RES))
        if mask[r0:r1 + 1, c0:c1 + 1].max() == 0: continue
        f = bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
        for l in f.loops: l[uvl].uv = ((l.vert.co.y - Y0) / (Y1 - Y0), (l.vert.co.z - Z0) / (Z1 - Z0))
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if not v.link_faces], dist=0)
for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
for f in bm.faces: f.normal_update()
bm.faces.ensure_lookup_table()
if bm.faces[0].normal.x < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
me = D.meshes.get("SECTION_CAP") or D.meshes.new("SECTION_CAP"); bm.to_mesh(me); bm.free()
ob = D.objects.get("SECTION_CAP") or D.objects.new("SECTION_CAP", me); ob.data = me
if not ob.users_collection: D.collections["02_Sets"].objects.link(ob)
# material: painted albedo, alpha clip, bump from the height map, tissue roughness
mt = D.materials.get("M_SECTION") or D.materials.new("M_SECTION"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); N, Lk = nt.nodes.new, nt.links.new
uv = N("ShaderNodeUVMap"); ti = N("ShaderNodeTexImage"); ti.image = img; ti.interpolation = "Closest" if False else "Linear"; Lk(uv.outputs[0], ti.inputs[0])
th = N("ShaderNodeTexImage"); th.image = hgt; Lk(uv.outputs[0], th.inputs[0])
b = N("ShaderNodeBsdfPrincipled"); Lk(ti.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .5
b.inputs["Subsurface Weight"].default_value = .08; b.inputs["Subsurface Radius"].default_value = (.002, .001, .0008)
bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .0004; Lk(th.outputs["Color"], bp.inputs["Height"]); Lk(bp.outputs[0], b.inputs["Normal"])
tr = N("ShaderNodeBsdfTransparent"); ms = N("ShaderNodeMixShader"); gt = N("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .5
Lk(ti.outputs["Alpha"], gt.inputs[0]); Lk(gt.outputs[0], ms.inputs[0]); Lk(tr.outputs[0], ms.inputs[1]); Lk(b.outputs[0], ms.inputs[2])
out = N("ShaderNodeOutputMaterial"); Lk(ms.outputs[0], out.inputs["Surface"])
try: mt.surface_render_method = "DITHERED"
except Exception: pass
me.materials.clear(); me.materials.append(mt)
md = ob.modifiers.get("DENT") or ob.modifiers.new("DENT", "NODES"); md.node_group = D.node_groups["DENT"]
print("SECTION OK", ny, nz, len(me.vertices), "verts;", len(sel), "ribs; vest px", int(vm.sum()))
