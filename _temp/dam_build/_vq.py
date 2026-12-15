import bpy
vl = bpy.context.scene.view_layers[0]
print("PASSES", [p.identifier for p in bpy.types.ViewLayer.bl_rna.properties if p.identifier.startswith("use_pass") and getattr(vl, p.identifier)],
      [p.identifier for p in bpy.types.ViewLayerEEVEE.bl_rna.properties if p.identifier.startswith("use_pass") and getattr(vl.eevee, p.identifier)])
rows = sorted(((len(o.data.vertices), o.name) for o in bpy.data.objects if o.type == "MESH" and not o.hide_render), reverse=True)[:12]
for r in rows: print("VERTS", r)
