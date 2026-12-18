"""blender -b bee_import_raw.blend --python make_bee.py   -> assets/beesting/bee.blend: one skinned mesh BEE_Mesh + BEE_Rig, 2K packed textures"""
import bpy
D=bpy.data;rig=next(o for o in D.objects if o.type=="ARMATURE");ms=[o for o in D.objects if o.type=="MESH" and any(m.type=="ARMATURE" for m in o.modifiers)]
W=rig.matrix_world.copy();info=[]
for m in ms: info.append((m.name,[x.name for x in m.data.materials],len(m.data.vertices),tuple(round(v,3) for v in (W.inverted()@m.matrix_world).to_translation())))
print("offs",{i[3] for i in info},"scale",W.to_scale(),"rot",W.to_euler())
with bpy.context.temp_override(active_object=ms[0],object=ms[0],selected_objects=ms,selected_editable_objects=ms): bpy.ops.object.join()
b=ms[0];b.name=b.data.name="BEE_Mesh";rig.name=rig.data.name="BEE_Rig"
mw=b.matrix_world.copy();rig.parent=None;rig.matrix_world=W;b.parent=rig;b.matrix_parent_inverse.identity();b.matrix_world=mw
for o in list(D.objects):
    if o not in(b,rig): D.objects.remove(o,do_unlink=True)
for im in D.images:
    if im.size[0]>2048: im.scale(2048,2048)
    if im.size[0]>1 and im.source in("FILE","GENERATED"): im.pack()
print("mesh",len(b.data.vertices),len(b.data.polygons),[m.name for m in b.data.materials],"empties groups",len(b.vertex_groups))
for m in b.data.materials:
    for n in m.node_tree.nodes: print(m.name,n.type,n.name,[ (i.name,round(i.default_value,3)) for i in n.inputs if i.type=="VALUE" and not i.is_linked][:30] if n.type=="BSDF_PRINCIPLED" else (n.image.name if n.type=="TEX_IMAGE" else ""))
D.libraries.write(r"D:\3d shorts\assets\beesting\bee.blend",{b,rig},compress=True,fake_user=True);print("OK")
