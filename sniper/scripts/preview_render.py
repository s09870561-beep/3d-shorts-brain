import bpy,sys
a=sys.argv[sys.argv.index("--")+1:]; pct=int(a[0]); spp=int(a[1]); out=a[2]; s,e=int(a[3]),int(a[4])
sc=bpy.context.scene; r=sc.render; r.resolution_percentage=pct; sc.eevee.taa_render_samples=spp; r.use_persistent_data=True
r.image_settings.file_format="JPEG" if len(a)>5 else "PNG"; r.image_settings.color_management="FOLLOW_SCENE"; r.use_overwrite=False; r.filepath=out
sc.frame_start,sc.frame_end=s,e; sc.eevee.use_raytracing=False; sc.eevee.light_threshold=.03
bpy.ops.render.render(animation=True)
