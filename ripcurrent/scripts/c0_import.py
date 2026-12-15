"""clean one Sketchfab import: join, reduce, real size, feet on z=0, matte, small textures. clean(name,height,faces,collection)"""
import bpy,math,numpy as np
from mathutils import Matrix,Vector
D=bpy.data;S=bpy.context.scene
def imported():return D.objects.get("Sketchfab_model") or next((o for o in D.objects if o.name.startswith("Sketchfab_model")),None)
def clean(name,height=None,faces=8000,col="03_Characters",tex=1024,matte=(.55,.92),axis=2):
    R=imported();dg=bpy.context.evaluated_depsgraph_get();ms=[o for o in R.children_recursive if o.type=="MESH"];parts=[]
    tot=sum(len(o.data.polygons) for o in ms)
    for o in ms:
        me=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);me.transform(o.matrix_world);t=D.objects.new("tmp",me);S.collection.objects.link(t)
        me.validate();r=min(1.,faces/max(tot,1))
        if r<1:
            # weld first so reducing does not open the seams
            w=t.modifiers.new("w","WELD");w.merge_threshold=1e-5;d=t.modifiers.new("d","DECIMATE");d.ratio=r
            bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();m2=D.meshes.new_from_object(t.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);t.modifiers.clear();t.data=m2;D.meshes.remove(me)
        parts.append(t)
    for p in parts:
        uv=p.data.uv_layers
        if len(uv):uv[0].name="UVMap"
    if len(parts)>1:
        with bpy.context.temp_override(active_object=parts[0],object=parts[0],selected_objects=parts,selected_editable_objects=parts):bpy.ops.object.join()
    o=parts[0];o.name=name;o.data.name=name
    for q in[R,*R.children_recursive]:D.objects.remove(q)
    n=len(o.data.vertices);v=np.empty(n*3,np.float32);o.data.vertices.foreach_get("co",v);v=v.reshape(-1,3);lo,hi=v.min(0),v.max(0);k=(height/(hi[axis]-lo[axis])) if height else 1.
    c=(lo+hi)/2;c[2]=lo[2];v=(v-c)*k;o.data.vertices.foreach_set("co",v.ravel());o.data.polygons.foreach_set("use_smooth",np.ones(len(o.data.polygons),bool));o.data.update()
    for m in o.data.materials:
        if not m or not m.use_nodes:continue
        m.name="M_"+name
        for b in[x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"]:
            L=m.node_tree.links;s=b.inputs["Roughness"]
            if s.is_linked:
                f=s.links[0].from_socket;r=m.node_tree.nodes.new("ShaderNodeMapRange");r.inputs["To Min"].default_value,r.inputs["To Max"].default_value=matte;L.new(f,r.inputs["Value"]);L.new(r.outputs[0],s)
            else:s.default_value=max(s.default_value,.6)
            for k2 in("Metallic",):
                for l in list(b.inputs[k2].links):L.remove(l)
                b.inputs[k2].default_value=0.
            for l in list(b.inputs["Emission Color"].links):L.remove(l)
            b.inputs["Emission Strength"].default_value=0.
        for t in[x for x in m.node_tree.nodes if x.type=="TEX_IMAGE" and x.image]:
            if max(t.image.size)>tex:t.image.scale(*[max(1,int(s*tex/max(t.image.size))) for s in t.image.size]);t.image.pack()
    for c2 in list(o.users_collection):c2.objects.unlink(o)
    D.collections[col].objects.link(o);return name,len(o.data.polygons),[round(x,2) for x in o.dimensions],[m.name for m in o.data.materials]
