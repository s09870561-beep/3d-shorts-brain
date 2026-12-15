import time,os,bpy
for h in dir(bpy.app.handlers):
    l=getattr(bpy.app.handlers,h)
    if isinstance(l,list) and l: print(h,[getattr(x,"__module__","")+"."+getattr(x,"__name__","") for x in l])
exec(open("D:/3d shorts/stitches/scripts/leg/shots.py").read())
w=load_w(); setup_scene(); shot("med",w); T=[time.time()]
bpy.app.handlers.render_post.append(lambda *a:T.append(time.time()))
sc.render.use_persistent_data=True; sc.frame_start=1; sc.frame_end=3; sc.render.filepath="D:/3d shorts/_temp/leg_anim/bb_"
def go(t,p=50,s=8):
    global T; sc.render.resolution_percentage=p; sc.eevee.taa_render_samples=s; T=[time.time()]; bpy.ops.render.render(animation=True); print(t,[round(b-a,1) for a,b in zip(T,T[1:])],flush=True)

go("base"); go("50/1",50,1); go("50/4",50,4); go("50/32",50,32); go("25/8",25,8)
sc.eevee.use_fast_gi=False; go("nofastgi",50,8); sc.eevee.use_raytracing=False; go("noRT",50,8)
sc.camera.data.dof.use_dof=False; go("nodof",50,8)
D.objects["LEG"].hide_render=True; D.objects["LEG_FAR"].hide_render=True; go("noskin",50,8); print("empty")
