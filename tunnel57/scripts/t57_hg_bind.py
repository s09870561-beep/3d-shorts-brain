"""Drive Human Generator humans with the existing mannequin animation (IK hands/feet, spine/neck bend), hide mannequins."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math
from mathutils import Matrix
from HumGen3D import Human
O = bpy.data.objects
HGC = coll("HumanGen")


def empty(name, parent, loc):
    e = O.get(name) or bpy.data.objects.new(name, None)
    if e.name not in HGC.objects: HGC.objects.link(e)
    e.parent = parent; e.location = loc; e.empty_display_size = 0.05; e.hide_render = True
    return e


def make_human(preset, outfit=None, footwear=None, hair=None, name=None):
    h = Human.from_preset(preset, context=bpy.context)
    for kind, val in (("outfit", outfit), ("footwear", footwear)):
        if val:
            try: getattr(h.clothing, kind).set(val, context=bpy.context)
            except Exception as e: print(kind, "skip:", e)
    if hair:
        try: h.hair.regular_hair.set(hair, context=bpy.context)
        except Exception as e: print("hair skip:", e)
    rig = h.objects.rig
    if name: rig.name = "HG_" + name
    for c in list(rig.users_collection): c.objects.unlink(rig)
    HGC.objects.link(rig)
    for ch in rig.children_recursive:
        for c in list(ch.users_collection): c.objects.unlink(ch)
        HGC.objects.link(ch)
    return h, rig


def bind(rig, man, scale_fix=1.0):
    root = O[man]
    rig.parent = root; rig.matrix_parent_inverse = Matrix.Identity(4)
    rig.location = (0, 0, -0.95); rig.rotation_euler = (0, 0, math.radians(90)); rig.scale = (scale_fix,) * 3
    pb = rig.pose.bones
    for s in ("L", "R"):
        side = 1 if s == "L" else -1
        hand = empty(f"IK_{man}_hand{s}", O[f"{man}_elbow{s}"], (0, 0, -0.27))
        foot = empty(f"IK_{man}_foot{s}", O[f"{man}_knee{s}"], (0.0, 0, -0.42))
        kpole = empty(f"IK_{man}_kpole{s}", root, (0.9, side * 0.12, -0.5))
        epole = empty(f"IK_{man}_epole{s}", O[f"{man}_spine"], (-0.7, side * 0.45, 0.35))
        for bone, tgt, pole in ((f"forearm.{s}", hand, epole), (f"shin.{s}", foot, kpole)):
            for c in [c for c in pb[bone].constraints if c.type == 'IK']: pb[bone].constraints.remove(c)
            ik = pb[bone].constraints.new('IK'); ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
            ik.pole_angle = math.radians(-90)
    # torso + head follow the mannequin's spine/neck bend (pitch Y -> bone X)
    for bone, src, share in (("spine.001", f"{man}_spine", 0.5), ("spine.002", f"{man}_spine", 0.5), ("neck", f"{man}_neck", 1.0)):
        for c in [c for c in pb[bone].constraints if c.type == 'TRANSFORM']: pb[bone].constraints.remove(c)
        tc = pb[bone].constraints.new('TRANSFORM'); tc.target = O[src]
        tc.map_from = 'ROTATION'; tc.map_to = 'ROTATION'; tc.from_rotation_mode = 'XYZ'
        tc.owner_space = 'LOCAL'; tc.target_space = 'LOCAL'
        tc.from_min_y_rot = math.radians(-180); tc.from_max_y_rot = math.radians(180)
        tc.map_to_x_from = 'Y'
        tc.to_min_x_rot = math.radians(-180 * share); tc.to_max_x_rot = math.radians(180 * share)
    # hide the mannequin body (keep its empties + hand props)
    keep = ("rusted_spade", "Lantern", "wooden_bucket", "EscGlow", "LanternLight")
    for ch in root.children_recursive:
        if ch.type == 'MESH' and ch.name.startswith(man + "_") and not ch.name.startswith(keep):
            ch.hide_render = True; ch.hide_viewport = True
    return rig


if __name__ == "__main__" or True:
    pass
