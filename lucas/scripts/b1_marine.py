# LUCAS: clean the imported Sketchfab marine (Andywoodhead mesh, "Animated US Soldier Flies Backward Loop",
# LasquetiSpice, CC BY, 6a9ea6f28a3b460c8293d886b4437d43). Run once in the GUI after import (exec).
# - shirt texture shipped as a blank 1x1 image -> procedural olive cotton (HBT-like twill) material
# - every Principled: roughness routed through Map Range .55-.92 (or fixed), no emission, albedo clamp
# - everything goes into collection MARINE_SRC (child of 03_Characters), armature renamed MAR_RIG
import bpy, math
D = bpy.data
rig = D.objects.get("GLTF_created_0") or D.objects["MAR_RIG"]
for m in D.materials:
    if m.node_tree:
        for n in [n for n in m.node_tree.nodes if n.type == "MAP_RANGE" and not n.outputs[1].is_linked and not n.outputs[0].is_linked]: m.node_tree.nodes.remove(n)
rig.name = "MAR_RIG"
root = D.objects["MARINE_SRC"]
col = D.collections.get("MARINE_SRC") or D.collections.new("MARINE_SRC")
if col.name not in D.collections["03_Characters"].children: D.collections["03_Characters"].children.link(col)
for o in [root] + list(root.children_recursive):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
NAMES = {"material2": "skin", "material10": "shirt", "material1": "eyes", "material9": "trousers", "material4": "hair",
         "material5": "helmet", "material8": "shirt2", "material6": "boots", "material7": "boots2", "material3": "webbing", "material0": "body"}
for o in rig.children:
    if o.type != "MESH": continue
    m = o.data.materials[0]; o.name = "MAR_" + NAMES.get(m.name, m.name)
    for p in o.data.polygons: p.use_smooth = True

def shirt_mat():
    m = D.materials.get("M_MarShirt") or D.materials.new("M_MarShirt"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial"); b = N("ShaderNodeBsdfPrincipled"); L(b.outputs[0], out.inputs[0])
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); L(tc.outputs["Object"], mp.inputs[0])
    w = N("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "DIAGONAL"; w.inputs["Scale"].default_value = 900; w.inputs["Distortion"].default_value = 2
    L(mp.outputs[0], w.inputs["Vector"])
    nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18; nz.inputs["Detail"].default_value = 6; L(mp.outputs[0], nz.inputs["Vector"])
    cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.15, .17, .11, 1); cr.color_ramp.elements[1].color = (.30, .33, .22, 1)
    L(nz.outputs[0], cr.inputs[0])
    ao = N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .05; L(cr.outputs[0], ao.inputs["Color"])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = .35
    L(cr.outputs[0], mx.inputs[6]); L(ao.outputs["Color"], mx.inputs[7]); L(mx.outputs[2], b.inputs["Base Color"])
    rr = N("ShaderNodeMapRange"); rr.inputs[3].default_value = .78; rr.inputs[4].default_value = .92; L(nz.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs["Roughness"])
    bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .0004; L(w.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Sheen Weight"].default_value = .25
    return m
sm = shirt_mat()
for n in ("MAR_shirt", "MAR_shirt2"):
    o = D.objects.get(n)
    if o: o.data.materials[0] = sm

for m in {s.material for o in rig.children if o.type == "MESH" for s in o.material_slots if s.material}:
    nt = m.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not b: continue
    b.inputs["Emission Strength"].default_value = 0
    r = b.inputs["Roughness"]
    if not r.is_linked:
        r.default_value = {"skin": .55, "eyes": .25, "helmet": .7, "boots": .62}.get(next((v for k, v in NAMES.items() if k == m.name), ""), .85)
    for l in list(nt.links):
        if l.to_socket == b.inputs["Base Color"] and l.from_node.type == "TEX_IMAGE":  # albedo clamp .03-.80
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.data_type = "FLOAT_VECTOR"
            I = {s.identifier: s for s in mr.inputs}
            I["To_Min_FLOAT3"].default_value = (.03,) * 3; I["To_Max_FLOAT3"].default_value = (.80,) * 3
            nt.links.new(l.from_socket, I["Vector"]); nt.links.new(mr.outputs["Vector"], b.inputs["Base Color"])
rig.animation_data_clear() if rig.animation_data else None
for pb in rig.pose.bones: pb.rotation_mode = "XYZ"; pb.matrix_basis.identity()
print("marine clean:", sorted(o.name for o in rig.children))

# ---- fixes found on the first renders (2026-12-18), already applied in lucas.blend:
# material4 ("hair" in NAMES) is really the VEST: it has a normal map but no colour texture -> olive noise colour
# + AO multiply + roughness .75-.92 (M_MarVest). MAR_shirt in NAMES is really the ammo BANDOLIER -> M_Brass
# (.55,.38,.16, metallic .85, rough .42). Shirt material node coords must be UV: the meshes carry object
# scale 0.0043, so Object-space bump/noise blow up and render white.
