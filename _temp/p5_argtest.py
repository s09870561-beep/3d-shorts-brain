import bpy; s=bpy.context.scene; print("ARGOK", bpy.data.filepath, s.frame_start, s.frame_end, s.render.filepath, s.render.use_overwrite, s.eevee.volumetric_samples)
