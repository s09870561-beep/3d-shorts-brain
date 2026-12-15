import time,os
exec(open("D:/3d shorts/stitches/scripts/leg/shots.py").read())
t=time.time(); w=load_w(); setup_scene(); print("load",round(time.time()-t,1))
for o in D.objects: print(o.name,o.type,len(o.data.vertices) if o.type=="MESH" else "",[m.type for m in o.modifiers],o.hide_render)
shot("med",w)
t=time.time(); wound_set(w,dict(front=HL,ridge=0.,amp=.9,rag=.8)); print("wound_set",round(time.time()-t,2))
mt=D.materials["Suture"]
t=time.time(); suture(w,dict(front=HL,ridge=0.,amp=.9,rag=.8),NL,None,mt); print("suture",round(time.time()-t,2))
t=time.time(); hole_attr(w,5); print("hole",round(time.time()-t,2))
e=sc.eevee; print("eevee",{k:getattr(e,k) for k in dir(e) if k.startswith(("use_","ray","taa","shadow","gi","fast"))})
rt=e.ray_tracing_options; print({k:getattr(rt,k) for k in dir(rt) if not k.startswith(("_","bl","rna"))})
sc.render.use_persistent_data=True
def go(tag,spp,n=3):
    sc.render.resolution_percentage=50; e.taa_render_samples=spp; ts=[]
    for i in range(n):
        CR=D.objects["CAM_RIG_MASTER"]; CR.location.x+=.0005; sc.render.filepath="D:/3d shorts/_temp/leg_anim/b_%s_%d.png"%(tag,i); t=time.time(); bpy.ops.render.render(write_still=True); ts.append(round(time.time()-t,1))
    print("RENDER",tag,spp,ts,flush=True)
go("a",16); go("a8",8,2)
e.use_raytracing=False; go("nort",8,2); e.use_raytracing=True
for n in ("SHOE","SHOE_FAR","SOCK","SOCK_FAR"): D.objects[n].hide_render=True
go("noshoe",8,2)
