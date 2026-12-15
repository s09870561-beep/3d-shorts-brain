"""LOOK layer v1 (run after d_blockout.py + d_hook.py; shares their namespace).
Real materials from saved Poly Haven scans (triplanar, no UVs needed on boolean faces), HDRI sky aligned to the sun lamp,
hand-built fairy chimneys (nothing downloadable fits; CLAUDE.md step 3), exposure aimed at MEASUREMENTS targets."""
import bpy, math, os, random
import numpy as np
from mathutils import Vector, Euler
TEX = r"D:\3d shorts\assets\derinkuyu\textures"
random.seed(23)

def img(name, colorspace="sRGB"):
    p = os.path.join(TEX, name); im = bpy.data.images.get(name) or bpy.data.images.load(p, check_existing=True)
    im.colorspace_settings.name = colorspace if colorspace in [c.identifier for c in im.colorspace_settings.bl_rna.properties["name"].enum_items] else im.colorspace_settings.name
    return im

def pbr(name, prefix, size_m, tint=None, strata=None, bump=0.35, rough_mul=1.0, strata_mix=0.92, sat=0.35):
    """Triplanar PBR from <prefix>_Diffuse/_Rough/_nor_gl/_Displacement_2k. strata: list of hex colours banded along Z."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL": N.remove(n)
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    bsdf = N.new("ShaderNodeBsdfPrincipled"); L.new(bsdf.outputs[0], out.inputs["Surface"])
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size_m,) * 3; L.new(tc.outputs["Object"], mp.inputs["Vector"])
    def tex(suffix, cs, x):
        t = N.new("ShaderNodeTexImage"); t.image = img(f"{prefix}_{suffix}_2k.jpg", cs); t.projection = "BOX"; t.projection_blend = 0.25
        t.location = (x, 0); L.new(mp.outputs[0], t.inputs["Vector"]); return t
    dif = tex("Diffuse", "sRGB", -400); rgh = tex("Rough", "Non-Color", -400); disp = tex("Displacement", "Non-Color", -400)
    col = dif.outputs["Color"]
    if strata:
        # horizontal layered bands (world Z) with noise wobble -> peach/ochre tuff strata
        geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
        noi = N.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 0.08; L.new(geo.outputs["Position"], noi.inputs["Vector"])
        add = N.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 2.2
        L.new(noi.outputs["Fac"], add.inputs[0]); L.new(sep.outputs["Z"], add.inputs[2])
        wav = N.new("ShaderNodeMath"); wav.operation = "PINGPONG"; wav.inputs[1].default_value = 7.5; L.new(add.outputs[0], wav.inputs[0])
        nrm = N.new("ShaderNodeMath"); nrm.operation = "DIVIDE"; nrm.inputs[1].default_value = 7.5; L.new(wav.outputs[0], nrm.inputs[0])
        ramp = N.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
        for i, h in enumerate(strata):
            e = el[i] if i < len(el) else el.new(i / (len(strata) - 1)); e.position = i / (len(strata) - 1); e.color = (*srgb(h), 1)
        L.new(nrm.outputs[0], ramp.inputs["Fac"])
        # desaturate + lift the scan first so the strata colour leads (scan = detail, strata = hue)
        hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat; hsv.inputs["Value"].default_value = 1.25
        L.new(col, hsv.inputs["Color"])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = strata_mix
        L.new(ramp.outputs["Color"], mix.inputs["A"]); L.new(hsv.outputs["Color"], mix.inputs["B"])
        L.new(ramp.outputs["Color"], mix.inputs["A"])
        bright = N.new("ShaderNodeBrightContrast"); bright.inputs["Bright"].default_value = 0.08; bright.inputs["Contrast"].default_value = 0.1
        L.new(mix.outputs["Result"], bright.inputs["Color"]); col = bright.outputs["Color"]
    if tint:
        tm = N.new("ShaderNodeMix"); tm.data_type = "RGBA"; tm.blend_type = "MULTIPLY"; tm.inputs["Factor"].default_value = 1.0
        tm.inputs["A"].default_value = (*srgb(tint), 1); L.new(col, tm.inputs["B"]); col = tm.outputs["Result"]
    L.new(col, bsdf.inputs["Base Color"])
    rm = N.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = rough_mul
    L.new(rgh.outputs["Color"], rm.inputs[0]); L.new(rm.outputs[0], bsdf.inputs["Roughness"])
    bmp = N.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump; bmp.inputs["Distance"].default_value = 0.05
    L.new(disp.outputs["Color"], bmp.inputs["Height"]); L.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m

M_TUFF_R = pbr("TUFF_real", "cliff_side", 7.0, strata=["#E8AE74", "#DA9658", "#C9824A", "#E4A86C", "#B0623A", "#DEA066"], bump=0.45, strata_mix=0.8, sat=0.65)
M_GROUND_R = pbr("GROUND_real", "dry_ground_rocks", 4.0, tint="#F2D6B0", bump=0.3)
M_CHIM_R = pbr("CHIMNEY_real", "cliff_side", 5.0, strata=["#EFD0A8", "#E6C092", "#DDB284", "#EACA9E"], bump=0.5, strata_mix=0.7, sat=0.45)
M_CAP_R = pbr("CHIMNEY_cap", "cliff_side", 1.5, tint="#7A6A5C", bump=0.6)

def assign(obj_names, m, slot=0):
    for n in obj_names:
        o = bpy.data.objects.get(n)
        if not o: continue
        if len(o.data.materials) <= slot: o.data.materials.append(m)
        else: o.data.materials[slot] = m
assign(["TuffBlock", "HillWedge"], M_TUFF_R, 0)
# the block's top face is the surface ground, not cut rock
tb = bpy.data.objects["TuffBlock"]; tb.data.materials.append(M_GROUND_R)
for poly in tb.data.polygons:
    if poly.normal.z > 0.9: poly.material_index = len(tb.data.materials) - 1
assign(["HillWedge"], M_GROUND_R, 1)                                   # sloped top of the hill = dry ground
assign(["GroundFar", "Ridge"], M_GROUND_R, 0)
# cut faces of the boolean inherit the block's material -> rooms/tunnels are tuff too (correct)

# ---------------------------------------------------------------- HDRI sky + sun aligned to the HDRI's sun
w = sc.world; w.use_nodes = True; nt = w.node_tree
for n in list(nt.nodes):
    if n.type != "OUTPUT_WORLD": nt.nodes.remove(n)
wo = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = img("qwantani_afternoon_puresky_4k.hdr", "Linear Rec.709")
mpw = nt.nodes.new("ShaderNodeMapping"); tcw = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tcw.outputs["Generated"], mpw.inputs["Vector"]); nt.links.new(mpw.outputs[0], env.inputs["Vector"])
tint = nt.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"; tint.inputs["Factor"].default_value = 1.0
nt.links.new(env.outputs["Color"], tint.inputs["B"])
bgw = nt.nodes.new("ShaderNodeBackground"); nt.links.new(tint.outputs["Result"], bgw.inputs["Color"]); nt.links.new(bgw.outputs[0], wo.inputs["Surface"])
# find the HDRI sun (brightest pixel) and rotate the HDRI so it matches the Sun lamp azimuth
im = env.image; W_, H_ = im.size
px = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(px); lum = px.reshape(H_, W_, 4)[..., :3].sum(-1)
yy, xx = np.unravel_index(np.argmax(lum), lum.shape)
hdr_az = (xx / W_) * 2 * math.pi - math.pi                 # equirect: u -> azimuth
hdr_el = (yy / H_) * math.pi - math.pi / 2                 # Blender pixels start at the bottom row
# daytime sun (frame 1 value): match the lamp's elevation to the HDRI sun, keep the lamp's azimuth
sc.frame_set(1)
day_rot = sun.rotation_euler.copy(); day_rot.x = math.radians(90) - hdr_el
fc_owner = sun.animation_data.action
sun.rotation_euler = day_rot; sun.keyframe_insert("rotation_euler", frame=1); sun.keyframe_insert("rotation_euler", frame=1960)
to_sun = -Vector((0, 0, -1)); to_sun.rotate(day_rot)
lamp_az = math.atan2(to_sun.y, to_sun.x)
mpw.inputs["Rotation"].default_value[2] = lamp_az - (hdr_az)
print(f"HDRI sun px=({xx},{yy}) az={math.degrees(hdr_az):.0f} el={math.degrees(hdr_el):.0f} | lamp az={math.degrees(lamp_az):.0f} el={math.degrees(math.asin(max(-1,min(1,to_sun.z)))):.0f}")
# strength + time-lapse strobes + dusk tint (same beats as the blockout)
for f, s in [(1, 1.0), (1868, 1.0), (1874, 0.06), (1880, 1.0), (1886, 0.06), (1892, 1.0), (1898, 0.06), (1905, 1.0), (1975, 1.0), (2040, 0.45)]:
    bgw.inputs["Strength"].default_value = s; bgw.inputs["Strength"].keyframe_insert("default_value", frame=f)
for f, h in [(1, "#FFFFFF"), (1975, "#FFFFFF"), (2040, "#5A6E9A")]:
    tint.inputs["A"].default_value = (*srgb(h), 1); tint.inputs["A"].keyframe_insert("default_value", frame=f)
sun.data.energy = 4.5
for f in (1, 1860): sun.data.energy = 4.5; sun.data.keyframe_insert("energy", frame=f)

# ---------------------------------------------------------------- hand-built fairy chimneys (lathe profile + cap + erosion)
for o in [o for o in bpy.data.objects if o.name.startswith("FairyChimney_")]: bpy.data.objects.remove(o, do_unlink=True)
def fairy_chimney(name, loc, h, r, cap=True, lean=0.0):
    # profile (radius, z) as fractions: wide eroded base -> tapering column -> neck -> darker basalt cap
    prof = [(1.00, 0.00), (0.92, 0.06), (0.70, 0.18), (0.52, 0.35), (0.40, 0.55), (0.30, 0.72), (0.22, 0.84), (0.18, 0.90)]
    if not cap: prof = prof[:-1] + [(0.10, 0.97), (0.0, 1.0)]
    bm_ = bmesh.new(); seg = 28; rings = []
    for rf, zf in prof:
        ring = [bm_.verts.new((math.cos(a) * r * rf * random.uniform(0.94, 1.06), math.sin(a) * r * rf * random.uniform(0.94, 1.06), zf * h))
                for a in [2 * math.pi * k / seg for k in range(seg)]]
        rings.append(ring)
    for a_, b_ in zip(rings[:-1], rings[1:]):
        for k in range(seg): bm_.faces.new([a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]])
    bm_.faces.new(rings[0][::-1]); bm_.faces.new(rings[-1])
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free()
    o = bpy.data.objects.new(name, me_); C_SET.objects.link(o); o.location = loc; o.rotation_euler = (lean, random.uniform(-0.06, 0.06), random.uniform(0, 6.28))
    me_.materials.append(M_CHIM_R)
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 2
    tx = bpy.data.textures.get("erosion") or bpy.data.textures.new("erosion", "CLOUDS"); tx.noise_scale = 0.9; tx.noise_depth = 4
    dsp = o.modifiers.new("erode", "DISPLACE"); dsp.texture = tx; dsp.strength = r * 0.18; dsp.texture_coords = "LOCAL"
    if cap:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(0, 0, 0))
        c = bpy.context.object; c.name = name + "_cap"; link(c, C_SET); c.data.materials.append(M_CAP_R)
        c.scale = (r * 0.62, r * 0.58, r * 0.38); c.parent = o; c.location = (0, 0, h * 0.93)
        d2 = c.modifiers.new("erode", "DISPLACE"); d2.texture = tx; d2.strength = r * 0.12
    return o
spots = [(-34, 26, 16, 4.2, True), (-25, 42, 21, 5.0, True), (-46, 58, 14, 3.8, False), (-14, 64, 18, 4.4, True),
         (22, 30, 15, 4.0, True), (31, 46, 22, 5.2, True), (44, 24, 12, 3.4, False), (12, 54, 17, 4.6, True),
         (52, 62, 19, 4.8, True), (-58, 34, 13, 3.6, True), (0, 88, 24, 6.0, False), (-38, 92, 20, 5.0, True),
         (36, 96, 23, 5.6, True), (64, 40, 15, 4.0, False)]
for i, (x, y, h, r, cap) in enumerate(spots):
    fairy_chimney(f"FairyChimney_{i:02d}", (x, y, 0), h, r, cap, lean=math.radians(random.uniform(-4, 4)))
# old village houses: tuff-coloured stone instead of flat brown
for o in [o for o in bpy.data.objects if o.name.startswith("HouseOld_")]: o.data.materials[0] = M_CHIM_R

# ---------------------------------------------------------------- render look
sc.eevee.taa_render_samples = 32
try: sc.eevee.use_raytracing = True
except Exception: pass
try: sc.view_settings.exposure = -1.3
except Exception: pass
print("LOOK v1 applied: tuff/ground/chimney/cap materials, HDRI aligned, 14 fairy chimneys")
