import bpy
sc = bpy.context.scene
print("INS| frames", sc.frame_start, sc.frame_end, "cam", sc.camera.name)
w = sc.world
print("INS| world", w.name)
for n in w.node_tree.nodes:
    ins = [(i.name, round(i.default_value,3)) for i in n.inputs if hasattr(i,"default_value") and isinstance(i.default_value,float)]
    print("INS|  wnode", n.type, n.name, ins)
def anim(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    out=[]
    try:
        from bpy_extras.anim_utils import action_get_channelbag_for_slot
        cb = action_get_channelbag_for_slot(ad.action, ad.action_slot); fcs = cb.fcurves if cb else []
    except Exception: fcs = ad.action.fcurves
    for fc in fcs:
        out.append((fc.data_path, fc.array_index, [(int(k.co[0]), round(k.co[1],3)) for k in fc.keyframe_points][:14]))
    return out
for a in anim(w.node_tree): print("INS|  wanim", a)
for a in anim(w): print("INS|  wanim2", a)
for o in bpy.data.objects:
    if o.type == "LIGHT":
        L = o.data
        extra = {}
        if L.type == "SPOT": extra = dict(size=round(L.spot_size,3), blend=L.spot_blend)
        if L.type == "AREA": extra = dict(sx=L.size, sy=L.size_y, shape=L.shape)
        ll = o.light_linking.receiver_collection.name if o.light_linking.receiver_collection else None
        print("INS| light", o.name, L.type, round(L.energy,2), tuple(round(c,2) for c in L.color), tuple(round(v,2) for v in o.matrix_world.translation), tuple(round(v,1) for v in o.rotation_euler), extra, "LL", ll, "hide_r", o.hide_render)
        for a in anim(L): print("INS|    anim", a)
        for a in anim(o): print("INS|    oanim", a)
for o in bpy.data.objects:
    n = o.name.lower()
    if any(k in n for k in ("mud","slump","couch","sofa","jar","grass","clump","lawn","strata","earth","pit","shelf","ground")):
        print("INS| obj", o.name, o.type, tuple(round(v,2) for v in o.location), tuple(round(v,2) for v in o.dimensions), [m.name for m in o.material_slots if m.material][:4] if o.type=="MESH" else "", [md.type for md in o.modifiers], "par", o.parent.name if o.parent else None, "coll", o.users_collection[0].name)
