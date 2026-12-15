import bpy,time
sc=bpy.context.scene; r=sc.render; ev=sc.eevee; r.use_persistent_data=True; ev.use_raytracing=False; ev.light_threshold=.03; r.image_settings.file_format="JPEG"
D=bpy.data
def run(tag,s=1062,n=4):
    sc.frame_start,sc.frame_end=s,s+n-1; r.filepath=rf"D:\3d shorts\_temp\sniper\bench\{tag}_"; T=[]
    h=lambda *a:T.append(time.time()); bpy.app.handlers.render_post.append(h); bpy.ops.render.render(animation=True); bpy.app.handlers.render_post.remove(h)
    print("BENCH",tag,[round(b-a,2) for a,b in zip(T,T[1:])],flush=True)
r.resolution_percentage=50; ev.taa_render_samples=8
run("base50_8"); 
r.use_motion_blur=False; run("nomb"); r.use_motion_blur=True
S=[o for o in D.objects if o.name.startswith("scat_")]
bush=[o for o in S if "rooibos" in o.data.name]
for o in bush: o.visible_shadow=False
run("bushnoshadow")
for o in S: o.hide_render=True
run("noscatter")
for o in S: o.hide_render=False
ev.use_shadows=False; run("noshadows"); ev.use_shadows=True
ev.shadow_resolution_scale=.5; run("shadowhalf")
ev.taa_render_samples=4; run("spp4")
