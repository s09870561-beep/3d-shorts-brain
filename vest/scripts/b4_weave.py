# Kevlar weave WEAVE: plain-woven aramid layers at the impact point inside the vest (real scale: 1 mm flat yarns, 1.1 mm pitch).
# Warp yarns run along X, weft along Z, layers stacked toward +Y (into the body). Attributes: "load" = closeness of the
# yarn's centreline to the impact lines (for the pale-blue glow of loaded yarns), UV u along the yarn, v around it.
# Gets the DENT modifier (stiffness 0) so the bullet pushes it into a net cone.
import bpy, math, numpy as np
D = bpy.data; S = bpy.context.scene
C0 = np.array([.07, -.1312, 1.27])      # impact point on the first Kevlar layer
HALF = .034; P_ = .0011; W = .00096; T = .00026; A = .00013; NL = 3; LS = .00072
NA = 6                                  # verts around a yarn
for k, v in (("glow", 0.0),):
    if k not in S: S[k] = v

def yarn_paths():
    n = int(2 * HALF / P_); paths = []
    s = np.arange(-HALF, HALF + 1e-9, P_ / 4)
    for layer in range(NL):
        y0 = layer * LS
        for i in range(n):
            c = -HALF + (i + .5) * P_
            ph = math.pi * (i + layer)
            # warp: along X at z = c
            off = A * np.cos(math.pi * s / P_ + ph)
            paths.append((np.c_[s, y0 + off, np.full_like(s, c)], abs(c), "x"))
            # weft: along Z at x = c
            off2 = -A * np.cos(math.pi * s / P_ + ph + math.pi * 0)
            paths.append((np.c_[np.full_like(s, c), y0 + off2, s], abs(c), "z"))
    return paths

verts = []; faces = []; uvs = []; load = []; base = 0
for pts, dist, ax in yarn_paths():
    m = len(pts); t = np.gradient(pts, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    nrm = np.array([0, 1., 0]); b = np.cross(t, nrm); b /= np.linalg.norm(b, axis=1)[:, None]; nn = np.cross(b, t)
    th = np.linspace(0, 2 * math.pi, NA, endpoint=False)
    ring = pts[:, None, :] + b[:, None, :] * (np.cos(th)[None, :, None] * W / 2) + nn[:, None, :] * (np.sin(th)[None, :, None] * T / 2)
    verts.append(ring.reshape(-1, 3))
    ii = np.arange(m - 1)[:, None]; jj = np.arange(NA)[None, :]
    a_ = base + ii * NA + jj; b_ = base + ii * NA + (jj + 1) % NA; c_ = b_ + NA; d_ = a_ + NA
    faces.append(np.stack([a_, b_, c_, d_], -1).reshape(-1, 4))
    u = (np.arange(m) * P_ / 4 / .001)[:, None].repeat(NA, 1); v = (jj / NA).repeat(m, 0)
    uvs.append(np.stack([u, v], -1).reshape(-1, 2))
    load.append(np.full(m * NA, dist))
    base += m * NA
V_ = np.vstack(verts) + C0; F = np.vstack(faces); UV = np.vstack(uvs); LD = np.concatenate(load)
me = D.meshes.get("WEAVE")
if me: D.meshes.remove(me)
me = D.meshes.new("WEAVE")
me.vertices.add(len(V_)); me.vertices.foreach_set("co", V_.ravel().astype(np.float32))
me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32)); me.polygons.foreach_set("loop_total", np.full(len(F), 4, np.int32))
me.update(calc_edges=True); me.validate()
uvl = me.uv_layers.new(name="UVMap"); uvl.data.foreach_set("uv", UV[F.ravel()].ravel().astype(np.float32))
at = me.attributes.new("load", "FLOAT", "POINT"); at.data.foreach_set("value", LD.astype(np.float32))
me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
ob = D.objects.get("WEAVE") or D.objects.new("WEAVE", me); ob.data = me
if not ob.users_collection: D.collections["02_Sets"].objects.link(ob)
md = ob.modifiers.get("DENT") or ob.modifiers.new("DENT", "NODES"); md.node_group = D.node_groups["DENT"]
for it in md.node_group.interface.items_tree:
    if it.item_type == "SOCKET" and it.in_out == "INPUT" and it.name == "Stiffness":
        getattr(md.properties.inputs, it.identifier).value = 0.0

# material: aramid gold, fibre striations along the yarn, pale-blue glow on loaded yarns (scene prop "glow")
mt = D.materials.get("M_KEVLAR") or D.materials.new("M_KEVLAR"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
uv = N("ShaderNodeUVMap"); sp = N("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
wv = N("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Y"; wv.inputs["Scale"].default_value = 2.0; wv.inputs["Distortion"].default_value = 3; wv.inputs["Detail"].default_value = 2
cm = N("ShaderNodeCombineXYZ"); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 22; L(sp.outputs["Y"], mu.inputs[0])
L(mu.outputs[0], cm.inputs["Y"]); mx = N("ShaderNodeMath"); mx.operation = "MULTIPLY"; mx.inputs[1].default_value = .15; L(sp.outputs["X"], mx.inputs[0]); L(mx.outputs[0], cm.inputs["X"]); L(cm.outputs[0], wv.inputs["Vector"])
ns = N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 900; ns.inputs["Detail"].default_value = 3
cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.52, .36, .06, 1); cr.color_ramp.elements[1].color = (.80, .62, .16, 1); L(wv.outputs["Fac"], cr.inputs[0])
ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .0006; L(cr.outputs["Color"], ao.inputs["Color"])
mxc = N("ShaderNodeMix"); mxc.data_type = "RGBA"; mxc.inputs[0].default_value = .45; cs = [s for s in mxc.inputs if s.type == "RGBA"]
L(cr.outputs["Color"], cs[0]); L(ao.outputs["Color"], cs[1])
b = N("ShaderNodeBsdfPrincipled"); L(next(o for o in mxc.outputs if o.type == "RGBA"), b.inputs["Base Color"])
rr = N("ShaderNodeMapRange"); rr.inputs[3].default_value = .32; rr.inputs[4].default_value = .55; L(ns.outputs["Fac"], rr.inputs[0]); L(rr.outputs[0], b.inputs["Roughness"])
b.inputs["Sheen Weight"].default_value = .4; b.inputs["Sheen Tint"].default_value = (1, .85, .5, 1)
bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .45; bp.inputs["Distance"].default_value = .00004; L(wv.outputs["Fac"], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
# glow: (1 - smoothstep(load, 0, 2.4 mm)) * glow
la = N("ShaderNodeAttribute"); la.attribute_name = "load"
mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .0024; mr.inputs[2].default_value = .0; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 1; mr.interpolation_type = "SMOOTHSTEP"; L(la.outputs["Fac"], mr.inputs[0])
ga = N("ShaderNodeAttribute"); ga.attribute_type = "VIEW_LAYER"; ga.attribute_name = "glow"
gm = N("ShaderNodeMath"); gm.operation = "MULTIPLY"; L(mr.outputs[0], gm.inputs[0]); L(ga.outputs["Fac"], gm.inputs[1])
gs = N("ShaderNodeMath"); gs.operation = "MULTIPLY"; gs.inputs[1].default_value = 2.6; L(gm.outputs[0], gs.inputs[0])
b.inputs["Emission Color"].default_value = (.30, .62, 1.0, 1); L(gs.outputs[0], b.inputs["Emission Strength"])
out = N("ShaderNodeOutputMaterial"); L(b.outputs[0], out.inputs["Surface"])
me.materials.clear(); me.materials.append(mt)
ob.hide_render = True; ob.hide_viewport = True
print("WEAVE OK", len(V_), "verts", len(F), "faces")
