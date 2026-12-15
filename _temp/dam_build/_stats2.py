import bpy
D = bpy.data
sc = bpy.context.scene
def mats_of_tree(nt, acc, seen):
    if nt is None or nt in seen: return
    seen.add(nt)
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and n.image: acc.add(n.image)
        if n.type == 'GROUP': mats_of_tree(n.node_tree, acc, seen)
# materials reachable from the view layer (objects + instanced collections)
used_m = set()
def walk_coll(c, seen):
    if c in seen: return
    seen.add(c)
    for o in c.all_objects:
        for s in o.material_slots:
            if s.material: used_m.add(s.material)
        if o.instance_type == 'COLLECTION' and o.instance_collection: walk_coll(o.instance_collection, seen)
        for md in o.modifiers:
            if md.type == 'NODES' and md.node_group:
                for n in md.node_group.nodes:
                    if n.bl_idname == 'GeometryNodeCollectionInfo':
                        ci = n.inputs[0].default_value
                        if ci: walk_coll(ci, seen)
                for it in md.node_group.interface.items_tree:
                    pass
walk_coll(sc.collection, set())
imgs = set(); seen = set()
for m in used_m: mats_of_tree(m.node_tree, imgs, seen)
if sc.world: mats_of_tree(sc.world.node_tree, imgs, seen)
print("used materials", len(used_m), "of", len(D.materials))
px = sum(i.size[0] * i.size[1] for i in imgs)
print("used images", len(imgs), "Mpx", px / 1e6)
rows = sorted(((i.size[0], i.size[1], i.name, i.packed_file is not None) for i in imgs), reverse=True)
for r in rows: print("  ", r)
unused = [i for i in D.images if i not in imgs]
print("unused images", len(unused), "Mpx", sum(i.size[0]*i.size[1] for i in unused)/1e6)
