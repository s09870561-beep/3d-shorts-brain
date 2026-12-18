"""blender -b FILE.blend --python render_anim.py -- arm|macro PCT SPP OUTDIR "1-120,672-782" [force]
Writes OUT/<set>_<frame>_<k>.png, one file per blur sample (assembled later in linear light). Skips finished frames, so it can be stopped and restarted."""
import bpy,sys,os,math,time
a=sys.argv[sys.argv.index("--")+1:];which,pct,spp,out,rng=a[0],int(a[1]),int(a[2]),a[3],a[4];force=len(a)>5
S=r"D:\3d shorts\skintag\scripts";n=which+"_anim";ns={"__name__":n};exec(compile(open(S+"\\"+n+".py",encoding="utf8").read(),n+".py","exec"),ns);ns["build"]()
if which=="arm": ns["fit_hand"]()
SC=bpy.context.scene;G=ns["G"];SC.camera=G["cam"];os.makedirs(out,exist_ok=True);F=[f for p in rng.split(",") for f in range(int(p.split("-")[0]),int(p.split("-")[-1])+1)];t0=time.time();SHUT=.5;done=0
def px(f,g):
    ns["camera"](f);P=ns["anchors"]((f+g)/2);A=[ns["project"](G["cam"],p) for p in P];ns["camera"](g);B=[ns["project"](G["cam"],p) for p in P];return max([math.hypot(u[0]-v[0],u[1]-v[1]) for u,v in zip(A,B) if u and v]+[0])
import numpy as np
def objpx(f,g):
    """fastest on-screen movement of hairs / tweezers (macro set), in full-size px; the anchors above only follow the tag"""
    if which!="macro": return 0
    names=[o.name for o in SC.objects if o.type=="MESH" and not o.hide_render and (o.name in("MX_FrontHair","MX_WipeHair") or "weez" in o.name.lower())]
    def scr(t):
        ns["pose"](t);bpy.context.view_layer.update();cam=G["cam"];I=np.array(cam.matrix_world.inverted());k=cam.data.lens/36*1920;R=[]
        for nm in names:
            o=SC.objects[nm];c=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get("co",c);c=np.c_[c.reshape(-1,3)[::7],np.ones(len(c[::3][::7]))]@np.array(o.matrix_world).T@I.T
            hide=o.hide_render;z=-c[:,2];ok=(z>.05)&(not hide);z=np.where(ok,z,1);R.append(np.c_[540+c[:,0]/z*k,960-c[:,1]/z*k,ok])
        return np.vstack(R)
    if not names: return 0
    A,B=scr(f),scr(g);on=lambda Q:(Q[:,2]>0)&(Q[:,0]>-60)&(Q[:,0]<1140)&(Q[:,1]>-60)&(Q[:,1]<1980);m=on(A)&on(B)
    return float(np.percentile(np.hypot(A[m,0]-B[m,0],A[m,1]-B[m,1]),98)) if m.sum()>20 else 0
def count(f):
    v=px(f-SHUT/2,f+SHUT/2)*pct/100;n=1 if pct<=25 else min(20,max(ns["subs"](f),math.ceil(v/(5 if pct<60 else 4))))
    if pct>25: n=min(20,max(n,math.ceil(objpx(f-SHUT/2,f+SHUT/2)*pct/100/6)))
    return v,n
if os.environ.get("DRY"):
    for f in F:
        o=f"{out}/{which}_{f:04d}.ok";old=int(open(o).read()) if os.path.exists(o) else 0;v,n=count(f);print("DRY",f,old,n,flush=True)
    F=[]
for i,f in enumerate(F):
    if not force and os.path.exists(f"{out}/{which}_{f:04d}.ok"): continue
    v,n=count(f);s=max(4,math.ceil(spp/n));ns["mx"]["settings"](pct,s)
    for k in range(n):
        ns["pose"](f+((k+.5)/n-.5)*SHUT if n>1 else f);SC.render.filepath=f"{out}/{which}_{f:04d}_{k}.png";bpy.ops.render.render(write_still=True)
    for k in range(n,20):
        if os.path.exists(f"{out}/{which}_{f:04d}_{k}.png"): os.remove(f"{out}/{which}_{f:04d}_{k}.png")
    open(f"{out}/{which}_{f:04d}.ok","w").write(str(n));done+=1
    if done%10==1: print(f"PROG {which} f{f} {i+1}/{len(F)} n={n} v={v:.1f}px avg={(time.time()-t0)/done:.2f}s left={(len(F)-i-1)*(time.time()-t0)/done/60:.0f}min",flush=True)
print("ALLDONE",which,round((time.time()-t0)/60,1),"min",flush=True)
