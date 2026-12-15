import bpy
sc=bpy.context.scene
def faces_coll(c):
    return sum(len(o.data.polygons) for o in c.all_objects if o.type=='MESH')
tot={}
for o in sc.objects:
    if not o.name.startswith("FOL_") and not o.name.startswith("HERO_Boulder"): continue
    cs=set()
    for md in o.modifiers:
        if md.type=='NODES':
            for n in md.node_group.nodes:
                if n.bl_idname=='GeometryNodeCollectionInfo' and n.inputs[0].default_value: cs.add(n.inputs[0].default_value)
    if o.instance_type=='COLLECTION' and o.instance_collection: cs.add(o.instance_collection)
    npts=len(o.data.vertices) if o.type=='MESH' else 1
    for c in cs:
        print(f"{o.name:22s} pts {npts:5d} set {c.name:28s}", [(ch.name, faces_coll(ch)) for ch in c.children] or faces_coll(c))
        for ch in (c.children or [c]):
            for ob in ch.all_objects:
                if ob.type=='MESH': tot[ob.data.name]=len(ob.data.polygons)
print("UNIQUE MESH FACES", sum(tot.values()), len(tot))
mats=set()
