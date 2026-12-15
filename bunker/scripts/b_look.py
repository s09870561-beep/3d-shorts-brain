"""LOOK v1: layered soil (one material, noise-warped layer boundaries), lawn + scattered Poly Haven grass,
HDRI sky with the colour script, render settings. exec'd from b_blockout.py (uses its globals)."""
import bpy, math, os
from mathutils import Vector

A = r"D:\3d shorts\assets\bunker"
PH = A + r"\polyhaven"

def img(path, colour=True):
    im = bpy.data.images.load(path, check_existing=True)
    if not colour: im.colorspace_settings.name = "Non-Color"
    return im

def tex_set(nt, folder, tid, mapping_out, x, y):
    """Diffuse/rough/normal image nodes with BOX projection on object coords; returns (col, rough, nor) sockets."""
    d = PH + "\\tex\\" + tid + "\\" + tid
    outs = []
    for i, (suf, col) in enumerate((("_diff_2k.jpg", True), ("_rough_2k.jpg", False), ("_nor_gl_2k.jpg", False))):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(d + suf, col)
        n.projection = "BOX"; n.projection_blend = 0.35; n.location = (x, y - 280 * i)
        nt.links.new(mapping_out, n.inputs["Vector"]); outs.append(n)
    return outs[0].outputs["Color"], outs[1].outputs["Color"], outs[2].outputs["Color"]

def soil_material():
    m = bpy.data.materials.new("SOIL_layers"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (1600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (1300, 0)
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-1400, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-1200, 0); mp.inputs["Scale"].default_value = (0.7, 0.7, 0.7)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    top = tex_set(nt, PH, "brown_mud_02", mp.outputs["Vector"], -900, 600)
    loam = tex_set(nt, PH, "forest_ground_04", mp.outputs["Vector"], -900, -300)
    clay = tex_set(nt, PH, "dirt_floor", mp.outputs["Vector"], -900, -1200)
    # warm the clay toward the reference ochre (#A8643A) and the loam slightly
    def tint(sock, hexcol, fac, x, y):
        h = hexcol.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.location = (x, y)
        mx.inputs["Factor"].default_value = fac; nt.links.new(sock, mx.inputs["A"]); mx.inputs["B"].default_value = (*[v * 1.7 for v in c], 1)
        return mx.outputs["Result"]
    clay_c = tint(clay[0], "#B07040", 0.55, -500, -1200)
    loam_c = tint(loam[0], "#8A5A34", 0.45, -500, -300)
    # layer masks from object Z, boundaries warped by noise (real soil horizons are never straight)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-1200, -500); nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-1200, -700); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    def mask(edge, amp, x, y):
        # smoothstep around (z - edge + noise*amp)
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.location = (x, y)
        nt.links.new(nz.outputs["Fac"], a.inputs[0]); a.inputs[1].default_value = amp; nt.links.new(sep.outputs["Z"], a.inputs[2])
        r = nt.nodes.new("ShaderNodeMapRange"); r.location = (x + 180, y); r.interpolation_type = "SMOOTHSTEP"
        nt.links.new(a.outputs[0], r.inputs["Value"]); r.inputs["From Min"].default_value = edge + amp * 0.5 - 0.06; r.inputs["From Max"].default_value = edge + amp * 0.5 + 0.06
        return r.outputs["Result"]
    m_top = mask(-0.32, 0.18, -500, 400)     # 1 above the topsoil boundary
    m_loam = mask(-1.5, 0.45, -500, 200)     # 1 above the loam/clay boundary
    def mixc(f, a, b, x, y, kind="RGBA"):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = kind; mx.location = (x, y)
        nt.links.new(f, mx.inputs["Factor"]); nt.links.new(a, mx.inputs["A"]); nt.links.new(b, mx.inputs["B"])
        return mx.outputs["Result"]
    col = mixc(m_top, mixc(m_loam, clay_c, loam_c, 200, 300), top[0], 500, 300)
    rough = mixc(m_top, mixc(m_loam, clay[1], loam[1], 200, 0), top[1], 500, 0)
    nor = mixc(m_top, mixc(m_loam, clay[2], loam[2], 200, -300), top[2], 500, -300)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (900, -300); nm.inputs["Strength"].default_value = 1.4
    nt.links.new(nor, nm.inputs["Color"])
    nt.links.new(col, bsdf.inputs["Base Color"]); nt.links.new(rough, bsdf.inputs["Roughness"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m

M_SOIL_REAL = soil_material()
for name in ("SoilBlock", "YardSlice"):
    o = bpy.data.objects.get(name)
    if o: o.data.materials.clear(); o.data.materials.append(M_SOIL_REAL)
for name in ("Layer_topsoil", "Layer_loam"):          # replaced by the layered material
    o = bpy.data.objects.get(name)
    if o: o.hide_render = True; o.hide_viewport = True
for name in ("Mound", "Mound_plug"):                  # dug earth = loose topsoil/loam mix
    o = bpy.data.objects.get(name)
    if o: o.data.materials.clear(); o.data.materials.append(M_SOIL_REAL)

# ---------------------------------------------------------------- lawn base (under the grass) + grass scatter
def lawn_material():
    """Photo-scanned lawn (Poly Haven leafy_grass) with large-scale colour variation so it never tiles."""
    m = bpy.data.materials.new("LAWN_base"); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d = PH + "\\tex\\leafy_grass\\leafy_grass"
    def tx(suf, col):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(d + suf, col); n.projection = "BOX"; n.projection_blend = 0.2
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"]); return n.outputs["Color"]
    dif, rough, nor = tx("_diff_2k.jpg", True), tx("_rough_2k.jpg", False), tx("_nor_gl_2k.jpg", False)
    # large-scale patches: sunlit garden green vs deeper green (kills tiling, adds life)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.32, 0.62, 0.16, 1)
    ramp.color_ramp.elements[1].position = 0.7; ramp.color_ramp.elements[1].color = (0.48, 0.82, 0.24, 1)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(dif, mx.inputs["A"]); nt.links.new(ramp.outputs["Color"], mx.inputs["B"])
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.35; hs.inputs["Value"].default_value = 0.9
    nt.links.new(mx.outputs["Result"], hs.inputs["Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.2; nt.links.new(nor, nm.inputs["Color"])
    nt.links.new(hs.outputs["Color"], b.inputs["Base Color"]); nt.links.new(rough, b.inputs["Roughness"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    try: b.inputs["Specular IOR Level"].default_value = 0.25
    except Exception: pass
    return m
M_LAWN_REAL = lawn_material()
for name in ("Lawn", "LawnFar", "LawnSides", "LawnSidesR"):
    o = bpy.data.objects.get(name)
    if o: o.data.materials.clear(); o.data.materials.append(M_LAWN_REAL)
# slice top: the slab of yard that falls away keeps its lawn on top (lawn material on its top faces)
SL = bpy.data.objects.get("YardSlice")
if SL:
    SL.data.materials.append(M_LAWN_REAL)
    for p in SL.data.polygons:
        if p.normal.z > 0.9: p.material_index = 1

with bpy.data.libraries.load(PH + r"\grass_medium_01\grass_medium_01_2k.blend", link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c == "grass_medium_01_LOD1"]
GRASS = dst.collections[0]
GRASS.name = "GRASS_tufts"
for o in GRASS.objects: o.location = (0, 0, 0)

def grass_tree(name, density, scale_min, scale_max, cull_obj=None):
    """Scatter the tuft collection on a surface; with cull_obj, keep only points that still sit on cull_obj (booleaned lawn)."""
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    dist = N.new("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "POISSON"
    dist.inputs["Distance Min"].default_value = 0.07; dist.inputs["Density Max"].default_value = density
    L.new(gi.outputs[0], dist.inputs["Mesh"])
    pts = dist.outputs["Points"]
    if cull_obj is not None:
        oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = cull_obj; oi.transform_space = "RELATIVE"
        pos = N.new("GeometryNodeInputPosition")
        up = N.new("ShaderNodeVectorMath"); up.operation = "ADD"; up.inputs[1].default_value = (0, 0, 0.3)
        L.new(pos.outputs[0], up.inputs[0])
        rc = N.new("GeometryNodeRaycast"); rc.inputs["Ray Direction"].default_value = (0, 0, -1); rc.inputs["Ray Length"].default_value = 0.4
        L.new(oi.outputs["Geometry"], rc.inputs["Target Geometry"]); L.new(up.outputs[0], rc.inputs["Source Position"])
        nh = N.new("FunctionNodeBooleanMath"); nh.operation = "NOT"; L.new(rc.outputs["Is Hit"], nh.inputs[0])
        de = N.new("GeometryNodeDeleteGeometry"); L.new(pts, de.inputs["Geometry"]); L.new(nh.outputs[0], de.inputs["Selection"])
        pts = de.outputs["Geometry"]
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = GRASS
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    inst = N.new("GeometryNodeInstanceOnPoints"); inst.inputs["Pick Instance"].default_value = True
    L.new(pts, inst.inputs["Points"]); L.new(ci.outputs[0], inst.inputs["Instance"])
    def rand(kind, lo, hi, seed):
        r = N.new("FunctionNodeRandomValue"); r.data_type = kind
        ins = [x for x in r.inputs if x.enabled]; ins[0].default_value = lo; ins[1].default_value = hi
        sd = next(x for x in r.inputs if x.name == "Seed"); sd.default_value = seed
        return next(x for x in r.outputs if x.enabled)
    L.new(rand("FLOAT_VECTOR", (0, 0, 0), (0, 0, 6.283), 3), inst.inputs["Rotation"])
    L.new(rand("FLOAT", scale_min, scale_max, 7), inst.inputs["Scale"])
    L.new(rand("INT", 0, 15, 11), inst.inputs["Instance Index"])
    L.new(inst.outputs[0], go.inputs[0])          # tufts only: the base plane must not cover the trench
    return ng

def surface(name, x0, x1, y0, y1, z=0.04):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    # subdivide so Poisson distribution has enough area resolution
    o = bpy.data.objects.new(name, me); C_SET.objects.link(o); o.data.materials.append(M_LAWN_REAL)
    return o

LAWN_OBJ = bpy.data.objects["Lawn"]
G_NEAR = surface("GrassNear", -4.5, 1.5, 0.0, 4.5, 0.04)
md = G_NEAR.modifiers.new("Grass", "NODES"); md.node_group = grass_tree("GN_grass_near", 55, 0.75, 1.15, cull_obj=LAWN_OBJ)
# far lawn: texture only (tufts there cost ~90% of render time and were invisible at that distance)
sc.frame_set(1)
if SL:   # grass on the falling slice (moves with it)
    G_SL = surface("GrassSlice", -4.5, 1.5, -3.0, -0.02, 0.04); G_SL.parent = SL; G_SL.matrix_parent_inverse = SL.matrix_world.inverted()
    md = G_SL.modifiers.new("Grass", "NODES"); md.node_group = grass_tree("GN_grass_slice", 55, 0.75, 1.15)
    G_SL.scale = (1, 1, 1)
    G_SL.keyframe_insert("hide_render", frame=1); G_SL.hide_render = True; G_SL.keyframe_insert("hide_render", frame=41)
    for fc in fcurves(G_SL):
        for k in fc.keyframe_points: k.interpolation = "CONSTANT"
LAWN_OBJ.hide_render = False

# ---------------------------------------------------------------- world: HDRI keeps the old strength/colour keys as a tint
w = sc.world; nt = w.node_tree
bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = img(PH + r"\hdri\suburban_garden_4k.hdr")
tcw = nt.nodes.new("ShaderNodeTexCoord"); mpw = nt.nodes.new("ShaderNodeMapping"); mpw.inputs["Rotation"].default_value = (0, 0, math.radians(200))
nt.links.new(tcw.outputs["Generated"], mpw.inputs["Vector"]); nt.links.new(mpw.outputs["Vector"], env.inputs["Vector"])
tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs["Factor"].default_value = 1.0
nt.links.new(env.outputs["Color"], tint.inputs["A"])
# the blockout keyed bg colour (sky blue -> haze -> dusk); normalise so "sky blue" = white tint
fc_col = [fc for fc in fcurves(w.node_tree) if "inputs[0]" in fc.data_path]
nt.links.new(tint.outputs["Result"], bg.inputs["Color"])
# re-key the tint B from the blockout colour keys (divide by the sky-blue base so day = neutral)
base = (0.2647, 0.4793, 0.7454)
keys = sorted({int(k.co.x) for fc in fc_col for k in fc.keyframe_points})
for f in keys:
    sc.frame_set(f)
    c = [fc.evaluate(f) for fc in sorted(fc_col, key=lambda c: c.array_index)][:3]
    t = tuple(1.0 + 0.45 * (min(1.6, c[i] / base[i]) - 1.0) for i in range(3))
    tint.inputs["B"].default_value = (*t, 1); tint.inputs["B"].keyframe_insert("default_value", frame=f)

# ---------------------------------------------------------------- render settings (full quality; preview_settings.py overrides for drafts)
sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 48
try:
    sc.eevee.use_raytracing = True
    sc.eevee.ray_tracing_options.resolution_scale = "2"
except Exception as e: print("raytracing:", e)
try:
    sc.eevee.use_shadows = True; sc.eevee.shadow_ray_count = 2; sc.eevee.shadow_step_count = 8
except Exception: pass
try: sc.eevee.volumetric_end = 600
except Exception: pass
sc.render.film_transparent = False
sc.render.filter_size = 1.5
print("LOOK v1 applied")
