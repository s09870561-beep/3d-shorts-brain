"""Flatten a Sketchfab glTF import into a clean template: one armature + skinned meshes, Z-up, feet at 0, rest pose, no NLA."""
import bpy, math
from mathutils import Matrix, Vector


def flatten(top_name, out_name, height=1.78):
    O = bpy.data.objects
    top = O[top_name]
    objs = [top] + list(top.children_recursive)
    for o in objs:
        o.hide_viewport = False; o.hide_set(False); o.rotation_mode = 'XYZ' if o.type != 'ARMATURE' else o.rotation_mode
    bpy.context.view_layer.update()
    arm = next(o for o in objs if o.type == 'ARMATURE')
    meshes = [o for o in objs if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
    loose = [o for o in objs if o.type == 'MESH' and o not in meshes]
    for o in [arm] + meshes + loose:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        if o.type == 'MESH' and o.data.users > 1: o.data = o.data.copy()
    if arm.data.users > 1: arm.data = arm.data.copy()
    if arm.animation_data:
        for t in arm.animation_data.nla_tracks: t.mute = True
        arm.animation_data.action = None
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    allm = [arm] + meshes + loose
    bpy.ops.object.select_all(action='DESELECT')
    for o in allm: o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # measure (rest) and fix up-axis: if tallest extent is Y, rotate +90 X
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for m in meshes + loose:
        e = m.evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.data.vertices]
    ext = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    if ext[1] > ext[2]:
        sign = 1 if sum(p[1] for p in pts) / len(pts) > min(p[1] for p in pts) + ext[1] / 2 - 1e-6 else 1
        R = Matrix.Rotation(math.radians(90), 4, 'X')
        for o in allm: o.matrix_world = R @ o.matrix_world
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        pts = []
        for m in meshes + loose:
            e = m.evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.data.vertices]
    zmin = min(p[2] for p in pts); zmax = max(p[2] for p in pts)
    if zmax - zmin < 0:  # upside down
        pass
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2; cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    s = height / (zmax - zmin)
    M = Matrix.Scale(s, 4) @ Matrix.Translation((-cx, -cy, -zmin))
    for o in allm: o.matrix_world = M @ o.matrix_world
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in meshes: o.parent = arm; o.matrix_parent_inverse.identity()
    for o in loose:  # rigid parts (eyes etc.) -> parent to nearest head bone if any
        hb = next((b.name for b in arm.data.bones if "head" in b.name.lower()), None)
        mw = o.matrix_world.copy(); o.parent = arm
        if hb: o.parent_type = 'BONE'; o.parent_bone = hb
        o.matrix_world = mw
    for o in objs:
        if o.name in O and O[o.name].type == 'EMPTY':
            bpy.data.objects.remove(O[o.name], do_unlink=True)
    arm.name = out_name
    for o in arm.children: o.name = out_name + "_" + o.name
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for m in arm.children:
        if m.type == 'MESH':
            e = m.evaluated_get(dg); pts += [e.matrix_world @ v.co for v in e.data.vertices]
    return arm, [round(min(p[i] for p in pts), 2) for i in range(3)], [round(max(p[i] for p in pts), 2) for i in range(3)]
