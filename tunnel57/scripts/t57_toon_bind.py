"""Bind copies of Toon_Template (CC rig, Z-up, faces -Y) to mannequin animation.
IK hands/feet (chain 3 incl. scaleCompensation), damped-track spine/head, mannequin bodies hidden."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math
from mathutils import Matrix
O = bpy.data.objects
CH = coll("Characters")
TPL = "Toon_Template"
P = "CC_Base_"
POLE_ANGLE = {"arm": -90, "leg": 0}


def clone(tag, shirt=None, pants=None, hair=None, skin=None):
    a0 = O[TPL]
    a = a0.copy(); a.data = a0.data.copy(); a.name = f"TOON{tag}.Rig"; CH.objects.link(a); a.animation_data_clear()
    a.hide_viewport = False; a.hide_render = False
    for m0 in a0.children:
        if any(s.material and s.material.name.startswith(("Std_Skin_Body", "Std_Skin_Leg")) for s in m0.material_slots):
            continue   # covered by clothing -> skip (prevents poke-through, saves memory)
        m = m0.copy(); m.name = f"TOON{tag}.{m0.name.replace(TPL + '_', '')}"; CH.objects.link(m)
        m.parent = a; m.parent_type = m0.parent_type; m.parent_bone = m0.parent_bone
        m.matrix_parent_inverse = m0.matrix_parent_inverse.copy()
        m.hide_viewport = False; m.hide_render = False
        for md in m.modifiers:
            if md.type == 'ARMATURE': md.object = a
        for i, s in enumerate(m.material_slots):
            mt0 = s.material
            if not mt0: continue
            n = mt0.name.lower(); col = None
            if shirt and (n.startswith("lambert3") or "shirt" in n): col = shirt
            if pants and (n == "lambert4" or "pant" in n): col = pants
            if hair and ("taper" in n or "hair" in n): col = hair
            if col:
                s.link = 'OBJECT'
                key = f"{mt0.name}__{tag}"
                mt = bpy.data.materials.get(key) or mt0.copy(); mt.name = key
                b = next(x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
                tint = next((x for x in mt.node_tree.nodes if x.label == "tint"), None)
                if not tint:
                    tint = mt.node_tree.nodes.new('ShaderNodeMix'); tint.label = "tint"; tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
                    tint.inputs[0].default_value = 1
                    if b.inputs['Base Color'].is_linked:
                        mt.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket, tint.inputs[6])
                    else:
                        tint.inputs[6].default_value = b.inputs['Base Color'].default_value
                    mt.node_tree.links.new(tint.outputs[2], b.inputs['Base Color'])
                tint.inputs[7].default_value = (*col, 1)
                s.material = mt
    return a


def empty(name, parent, loc):
    e = O.get(name) or bpy.data.objects.new(name, None)
    if e.name not in CH.objects: CH.objects.link(e)
    e.parent = parent; e.location = loc; e.empty_display_size = 0.04; e.hide_render = True; e.hide_viewport = True
    return e


def bind(arm, man, scale=1.0):
    root = O[man]
    thigh_z = arm.data.bones[P + "L_Thigh_04"].head_local.z
    arm.parent = root; arm.matrix_parent_inverse = Matrix.Identity(4)
    arm.matrix_basis = Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Translation((0, 0, -0.02 - thigh_z * scale)) @ Matrix.Scale(scale, 4)
    pb = arm.pose.bones
    for s, fa, ca in (("L", "L_Forearm_051", "L_Calf_05"), ("R", "R_Forearm_079", "R_Calf_020")):
        side = 1 if s == "L" else -1
        hand = empty(f"TK_{man}_hand{s}", O[f"{man}_elbow{s}"], (0, 0, -0.27))
        foot = empty(f"TK_{man}_foot{s}", O[f"{man}_knee{s}"], (0, 0, -0.40))
        kpole = empty(f"TK_{man}_kpole{s}", root, (1.0, side * 0.12, -0.45))
        epole = empty(f"TK_{man}_epole{s}", O[f"{man}_spine"], (-0.8, side * 0.5, 0.35))
        for bone, tgt, pole, kind in ((P + fa, hand, epole, "arm"), (P + ca, foot, kpole, "leg")):
            for c in list(pb[bone].constraints): pb[bone].constraints.remove(c)
            ik = pb[bone].constraints.new('IK'); ik.target = tgt; ik.pole_target = pole; ik.chain_count = 3
            ik.pole_angle = math.radians(POLE_ANGLE[kind])
    for s, fb in (("L", "L_Foot_06"), ("R", "R_Foot_022")):
        toe = empty(f"TK_{man}_toe{s}", O[f"{man}_knee{s}"], (0.2, 0, -0.44))
        bone = P + fb
        for c in list(pb[bone].constraints): pb[bone].constraints.remove(c)
        d = pb[bone].constraints.new('DAMPED_TRACK'); d.target = toe; d.track_axis = 'TRACK_Y'
    neck_t = empty(f"TK_{man}_neckT", O[f"{man}_spine"], (0, 0, 0.66))
    head_t = empty(f"TK_{man}_headT", O[f"{man}_neck"], (0, 0, 0.32))
    for bone, tgt in ((P + "Spine02_035", neck_t), (P + "Head_038", head_t)):
        for c in list(pb[bone].constraints): pb[bone].constraints.remove(c)
        d = pb[bone].constraints.new('DAMPED_TRACK'); d.target = tgt; d.track_axis = 'TRACK_Y'
    keep = ("rusted_spade", "Lantern", "wooden_bucket", "EscGlow", "LanternLight")
    for ch in root.children_recursive:
        if ch.type == 'MESH' and ch.name.startswith(man + "_") and not ch.name.startswith(keep):
            ch.hide_render = True; ch.hide_viewport = True
    return arm
