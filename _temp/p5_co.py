import bpy
c = bpy.data.collections.new("x"); o = bpy.data.objects.new("e", None); c.objects.link(o)
co = c.collection_objects[0]; print("CO|", [p.identifier for p in co.bl_rna.properties], [p.identifier for p in co.light_linking.bl_rna.properties])
print("CO| objects/collection_objects zip", list(c.objects)[0].name)
