import time,os
exec(open("D:/3d shorts/stitches/scripts/leg/shots.py").read())
w=load_w(); setup_scene(); shot("med",w)
T=[time.time()]
def pre(s,*a):
    f=s.frame_current; CR=D.objects["CAM_RIG_MASTER"]; CR.location.x=.8094-.0005*f; st=dict(front=HL,ridge=0.,amp=.5+.05*f,rag=.8); wound_set(w,st); suture(w,st,NL,None,D.materials["Suture"])
def post(s,*a): T.append(time.time())
bpy.app.handlers.frame_change_pre.append(pre); bpy.app.handlers.render_post.append(post)
sc.render.resolution_percentage=50; sc.eevee.taa_render_samples=16; sc.render.use_persistent_data=True
sc.frame_start=1; sc.frame_end=6; sc.render.filepath="D:/3d shorts/_temp/leg_anim/ba_"
bpy.ops.render.render(animation=True); print("ANIM",[round(b-a,1) for a,b in zip(T,T[1:])],flush=True)
sc.eevee.taa_render_samples=8; T=[time.time()]; bpy.ops.render.render(animation=True); print("ANIM8",[round(b-a,1) for a,b in zip(T,T[1:])],flush=True)
