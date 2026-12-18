"""SET=foot blender -b --factory-startup --python bg_cal.py : calibrate bl_bg STOPS so the finished PNG shows TARGET; prints the STOPS to paste."""
import bpy,os,numpy as np
SET=os.environ.get("SET","foot");p=r"D:\3d shorts\blister\scripts\bl_"+SET+"_anim.py";ns={"__name__":"bl","__file__":p}
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
exec(compile(open(p,encoding="utf8").read(),p,"exec"),ns);ns["build_all"]();SC=bpy.context.scene
bg={"__name__":"bg"};exec(compile(open(r"D:\3d shorts\blister\scripts\bl_bg.py",encoding="utf8").read(),"bl_bg.py","exec"),bg)
ns["pose"](160. if SET=="foot" else 300.);ns["mx"]["settings"](25,8)
for o in SC.objects: o.hide_render=o.type in("MESH","CURVE","VOLUME","POINTCLOUD","CURVES","FONT")
S=[[p,list(c)] for p,c in bg["stops"]()];T=bg["TARGET"];out=r"D:\3d shorts\_temp\bg_cal.png"
def lin(v): v=np.asarray(v,float)/255;return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
for it in range(6):
    bg["zack_bg"](SC,[(p,tuple(c)) for p,c in S]);SC.render.filepath=out;bpy.ops.render.render(write_still=True)
    im=np.array(bpy.data.images.load(out,check_existing=False).pixels[:]).reshape(SC.render.resolution_y*SC.render.resolution_percentage//100,-1,4)   # bottom row first
    H,W=im.shape[:2];err=0
    for k,(p,t) in enumerate(T):
        r=min(H-1,int(p*(H-1)));px=im[max(0,r-2):r+3,W//2-6:W//2+6,:3].reshape(-1,3).mean(0)*255;m=lin(px);g=lin(t);err=max(err,np.abs(px-np.array(t)).max())
        S[k][1]=list(np.clip(np.array(S[k][1])*(g/np.maximum(m,1e-5))**.9,1e-4,4.))
        print("IT",it,"stop",p,"got",px.round(1),"want",t,flush=True)
    print("MAXERR",round(err,1),flush=True)
    if err<2: break
print("STOPS=",[(p,tuple(round(float(x),5) for x in c)) for p,c in S],flush=True)
