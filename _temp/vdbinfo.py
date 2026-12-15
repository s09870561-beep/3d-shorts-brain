import bpy,sys
for p in sys.argv[sys.argv.index('--')+1:]:
    v=bpy.data.volumes.new('v'); v.filepath=p; v.grids.load()
    print(p.split('/')[-1],[(g.name,g.data_type) for g in v.grids])
    o=bpy.data.objects.new('v',v); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); print([tuple(round(x,2) for x in c) for c in (o.bound_box[0],o.bound_box[6])])
