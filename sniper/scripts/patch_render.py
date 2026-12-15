import bpy
sc=bpy.context.scene; r=sc.render; r.resolution_percentage=50; sc.eevee.taa_render_samples=10; r.use_persistent_data=True; r.image_settings.color_management="FOLLOW_SCENE"
sc.eevee.use_raytracing=False; sc.eevee.light_threshold=.03; r.filepath="D:/3d shorts/sniper/previews/frames_v1b/f_"; r.use_overwrite=True
for a,b in ((131,180),(190,204)):
    sc.frame_start,sc.frame_end=a,b; bpy.ops.render.render(animation=True)
