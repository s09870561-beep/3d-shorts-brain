"""Bind copies of the clean Sketchfab 'Business Man' template (BizMan_Template, Z-up, faces -Y, feet at 0, hips z=1.0)
to each mannequin: IK hands/feet + spine/neck follow. Mannequin bodies are hidden; props stay."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math
from mathutils import Matrix
O = bpy.data.objects
CH = coll("Characters")
TPL = "BizMan_Template"


def clone(tag, jacket=None, trousers=None, skin=None):
    a0 = O[TPL]
    a = a0.copy(); a.data = a0.data.copy(); a.name = f"{tag}_Rig"; CH.objects.link(a)
    a.animation_data_clear()
    meshes = []
    for m0 in a0.children:
        m = m0.copy(); m.data = m0.data  # share mesh data (cheap)
        m.name = f"{tag}_{m0.name[7:]}"; CH.objects.link(m); m.parent = a; m.matrix_parent_inverse.identity()
        for md in m.modifiers:
            if md.type == 'ARMATURE': md.object = a
        if jacket:
            m.material_slots[0].link = 'OBJECT'
            base = m0.material_slots[0].material
            nm = f"BizMan__{tag}"
            mt = bpy.data.materials.get(nm) or base.copy(); mt.name = nm
            b = next(n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            if not any(n.label == "tint" for n in mt.node_tree.nodes):
                src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
                mul = mt.node_tree.nodes.new('ShaderNodeMix'); mul.label = "tint"; mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
                mul.inputs[0].default_value = 1
                if src: mt.node_tree.links.new(src, mul.inputs[6])
                mt.node_tree.links.new(mul.outputs[2], b.inputs['Base Color'])
            next(n for n in mt.node_tree.nodes if n.label == "tint").inputs[7].default_value = (*jacket, 1)
            m.material_slots[0].material = mt
        meshes.append(m)
    return a, meshes


def empty(name, parent, loc):
    e = O.get(name) or bpy.data.objects.new(name, None)
    if e.name not in CH.objects: CH.objects.link(e)
    e.parent = parent; e.location = loc; e.empty_display_size = 0.04; e.hide_render = True
    return e


def bind(arm, man, scale=1.0):
    root = O[man]
    arm.parent = root; arm.matrix_parent_inverse = Matrix.Identity(4)
    arm.matrix_basis = Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation((0, 0, -1.0)) @ Matrix.Scale(scale, 4)
    pb = arm.pose.bones
    find = lambda key: next(b.name for b in pb if b.name.startswith(key))
    for s in ("L", "R"):
        side = 1 if s == "L" else -1
        hand = empty(f"SFIK_{man}_hand{s}", O[f"{man}_elbow{s}"], (0, 0, -0.27))
        foot = empty(f"SFIK_{man}_foot{s}", O[f"{man}_knee{s}"], (0, 0, -0.40))
        kpole = empty(f"SFIK_{man}_kpole{s}", root, (0.9, side * 0.12, -0.5))
        epole = empty(f"SFIK_{man}_epole{s}", O[f"{man}_spine"], (-0.7, side * 0.45, 0.35))
        for bone, tgt, pole in ((find(f"Lower_Arm_{s}"), hand, epole), (find(f"Lower_Leg_{s}"), foot, kpole)):
            for c in list(pb[bone].constraints): pb[bone].constraints.remove(c)
            ik = pb[bone].constraints.new('IK'); ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
            ik.pole_angle = math.radians(-90)
    for key, src, share in (("Spine_02", f"{man}_spine", 0.5), ("Chest_04", f"{man}_spine", 0.5), ("Neck_05", f"{man}_neck", 1.0)):
        bone = find(key)
        for c in list(pb[bone].constraints): pb[bone].constraints.remove(c)
        tc = pb[bone].constraints.new('COPY_ROTATION'); tc.target = O[src]
        tc.mix_mode = 'ADD'; tc.target_space = 'LOCAL'; tc.owner_space = 'LOCAL'; tc.influence = share
        tc.use_x = tc.use_z = False
    keep = ("rusted_spade", "Lantern", "wooden_bucket", "EscGlow", "LanternLight")
    for ch in root.children_recursive:
        if ch.type == 'MESH' and ch.name.startswith(man + "_") and not ch.name.startswith(keep):
            ch.hide_render = True; ch.hide_viewport = True
    return arm
