import bpy
D=bpy.data; sc=bpy.context.scene; c=sc.camera
print(sc.frame_current,c.matrix_world.translation[:],c.data.lens,c.data.dof.focus_distance,c.data.dof.aperture_fstop,sc.view_settings.view_transform,sc.view_settings.exposure,sc.world.name)
print({k:sc[k] for k in sc.keys() if not hasattr(sc[k],'keys')})
for o in D.objects: print(o.name,o.type,o.hide_render,[m.name for m in getattr(o.data,'materials',[]) if m] if o.type=='MESH' else (o.type=='LIGHT' and (o.data.energy,o.rotation_mode)))
print([t.name for t in D.texts],[a.name for a in D.actions]); a=D.objects['ARM']; print([x.name for x in a.data.attributes][:30],[m.name for m in D.meshes])
