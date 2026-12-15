import bpy
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == "MESH" and o.particle_systems:
        for ps in o.particle_systems: ps.settings.particle_size *= 6
sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 8; sc.render.image_settings.file_format = "JPEG"
sc.render.filepath = r"D:\3d shorts\bunker\renders\test\psbig_"
