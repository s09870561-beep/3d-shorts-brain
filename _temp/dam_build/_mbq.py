import bpy
print("OBJ", [p.identifier for p in bpy.types.Object.bl_rna.properties if "motion" in p.identifier.lower() or "blur" in p.identifier.lower()])
print("EE", [p.identifier for p in bpy.types.SceneEEVEE.bl_rna.properties if "motion" in p.identifier.lower() or "blur" in p.identifier.lower()])
print("RS", [p.identifier for p in bpy.types.RenderSettings.bl_rna.properties if "motion" in p.identifier.lower() or "blur" in p.identifier.lower()])
