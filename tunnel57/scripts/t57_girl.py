"""Mother + child use the Girl_Template (CC rig): retarget clips -> GIRL_*, clone, swap in for Family1/Family2."""
import bpy, math
from mathutils import Matrix
O = bpy.data.objects
CLIPS = ["Walking", "Running", "Crawling", "Climbing Ladder", "Breathing Idle", "Waving", "Terrified", "Pick Up Item"]
# 1) retarget
TPL_NAME, ACT_PREFIX, DUMMY_NAME = "Girl_Template", "GIRL_", "RETARGET_DUMMY_GIRL"
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_retarget.py").read())
for c in CLIPS:
    bake(c, strip_xy=True, strip_z=(c == "Climbing Ladder"))
# ground + centre like the TOON versions
sc = bpy.context.scene
from mathutils import Vector
d = O[DUMMY_NAME]; hipb = find(TPL, "Hip_02"); R3 = TPL.data.bones[hipb].matrix_local.to_3x3()
tmp = TPL.copy(); tmp.data = TPL.data; sc.collection.objects.link(tmp); tmp.location = (20, -320, 0)
meshes = []
for m0 in TPL.children:
    if m0.type != 'MESH' or not m0.visible_get(): continue
    m = m0.copy(); sc.collection.objects.link(m); m.parent = tmp; m.matrix_parent_inverse = m0.matrix_parent_inverse.copy()
    m.parent_type = m0.parent_type; m.parent_bone = m0.parent_bone
    for md in m.modifiers:
        if md.type == 'ARMATURE': md.object = tmp
    meshes.append(m)
for pb in tmp.pose.bones: pb.rotation_mode = 'QUATERNION'
tmp.animation_data_create()
for c in CLIPS:
    act = bpy.data.actions[ACT_PREFIX + c]; tmp.animation_data.action = act
    try: tmp.animation_data.action_slot = act.slots[0]
    except Exception: pass
    n = int(act.frame_range[1]); zmin = 9; hx = []; hy = []
    for f in [1 + int((n - 1) * k / 5) for k in range(6)]:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for m in meshes:
            e = m.evaluated_get(dg); zmin = min(zmin, min((e.matrix_world @ v.co).z for v in e.data.vertices))
        hp = tmp.matrix_world @ tmp.pose.bones[hipb].head; hx.append(hp.x); hy.append(hp.y)
    ox = oy = 0.0
    if c in ("Crawling", "Climbing Ladder"):
        ox = -(sum(hx) / len(hx) - tmp.matrix_world.translation.x); oy = -(sum(hy) / len(hy) - tmp.matrix_world.translation.y)
    v = R3.inverted() @ Vector((ox, oy, -zmin))
    for fc in fc_list(act):
        if fc.data_path == f'pose.bones["{hipb}"].location':
            for k in fc.keyframe_points:
                dd = v[fc.array_index]; k.co[1] += dd; k.handle_left[1] += dd; k.handle_right[1] += dd
            fc.update()
for m in meshes: bpy.data.objects.remove(m, do_unlink=True)
bpy.data.objects.remove(tmp, do_unlink=True)

# 2) clone girl for Family1 (mother) and Family2 (child)
CH = bpy.data.collections["Characters"]
def clone_girl(tag, blouse, skirt, hair, head_scale=1.0):
    old = O.get(f"TOON{tag}.Rig")
    if old:
        for c_ in list(old.children): bpy.data.objects.remove(c_, do_unlink=True)
        bpy.data.objects.remove(old, do_unlink=True)
    a0 = TPL; a = a0.copy(); a.data = a0.data.copy(); a.name = f"TOON{tag}.Rig"; CH.objects.link(a); a.animation_data_clear()
    a.hide_viewport = a.hide_render = False
    for m0 in a0.children:
        if m0.type != 'MESH' or not m0.visible_get(): continue
        m = m0.copy(); m.name = f"TOON{tag}.{m0.name.replace(a0.name + '_', '')}"; CH.objects.link(m)
        m.parent = a; m.parent_type = m0.parent_type; m.parent_bone = m0.parent_bone; m.matrix_parent_inverse = m0.matrix_parent_inverse.copy()
        m.hide_viewport = m.hide_render = False
        for md in m.modifiers:
            if md.type == 'ARMATURE': md.object = a
        for s in m.material_slots:
            mt0 = s.material
            if not mt0: continue
            col = {"lambert7": blouse, "Z_SkirtWool": skirt, "lambert10": hair}.get(mt0.name)
            if not col: continue
            s.link = 'OBJECT'; key = f"{mt0.name}__{tag}"
            mt = bpy.data.materials.get(key) or mt0.copy(); mt.name = key
            b = next(x for x in mt.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
            if mt0.name == "Z_SkirtWool":
                b.inputs['Base Color'].default_value = (*skirt, 1)
            else:
                next(x for x in mt.node_tree.nodes if x.label == "tint").inputs[7].default_value = (*col, 1)
            s.material = mt
    if head_scale != 1.0:
        hb = a.pose.bones[find(a, "Head_")]
        for c_ in list(hb.constraints):
            if c_.name == "ChildHead": hb.constraints.remove(c_)
        cs = hb.constraints.new('LIMIT_SCALE'); cs.name = "ChildHead"
        for ax in ("x", "y", "z"):
            setattr(cs, f"use_min_{ax}", True); setattr(cs, f"min_{ax}", head_scale)
        cs.owner_space = 'LOCAL'
    return a
clone_girl("Family1", (1.0, 0.62, 0.65), (0.20, 0.12, 0.07), (0.55, 0.35, 0.25))
clone_girl("Family2", (1.0, 0.95, 0.45), (0.10, 0.22, 0.45), (1.1, 0.8, 0.45), head_scale=1.22)
O["Family1"].scale = (1.0,) * 3
O["Family2"].scale = (0.70,) * 3
for p in ("hide_viewport", "hide_render"):
    for o in (TPL, d): setattr(o, p, True)
    for o in TPL.children: setattr(o, p, True)
print("girl clones ready")
