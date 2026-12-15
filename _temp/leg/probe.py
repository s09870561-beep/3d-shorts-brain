import bpy,sys
from mathutils import Vector
bpy.ops.wm.read_homefile(use_empty=True) if False else None
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.fbx(filepath="D:/3d shorts/assets/bunker/characters/renderpeople/rp_nathan_animated_003_walking/rp_nathan_animated_003_walking.fbx")
for o in bpy.data.objects:
    print(o.name,o.type,tuple(round(x,3) for x in o.dimensions),[round(x,3) for x in o.scale],o.rotation_euler[:], o.parent and o.parent.name)
    if o.type=="MESH":
        print(len(o.data.vertices),len(o.data.polygons),[m.name for m in o.data.materials],[u.name for u in o.data.uv_layers],[m.type for m in o.modifiers],len(o.vertex_groups))
    if o.type=="ARMATURE": print([b.name for b in o.data.bones])
for a in bpy.data.actions: print(a.name,a.frame_range[:])
for m in bpy.data.materials: print(m.name,[(n.type,getattr(getattr(n,'image',None),'filepath',None)) for n in m.node_tree.nodes])
