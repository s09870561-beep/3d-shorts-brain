"""Blur window is f..f+0.5, so every cut on a whole frame stays clean.
SET=foot|macro blender -b --factory-startup --python render_full.py -- PCT SPP OUTDIR "1-120,300-400" [force]     env DRY=1: only print the sample counts
Final render with true sub-frame motion blur (shutter 0.5). One PNG per blur sample (merged later in linear light) plus a .ok file with the count; skips finished frames, so it can be stopped and restarted. Keeps the PC awake while it runs."""
import bpy,sys,os,math,time,ctypes,numpy as np
a=sys.argv[sys.argv.index("--")+1:];pct,spp,out,rng=int(a[0]),int(a[1]),os.path.abspath(a[2]),a[3];force=len(a)>4
try: ctypes.windll.kernel32.SetThreadExecutionState(0x80000000|0x1)   # no idle sleep while this process lives
except Exception as e: print("awake flag failed",e)
SET=os.environ.get("SET","foot");p_=r"D:\3d shorts\blister\scripts\bl_"+SET+"_anim.py";ns={"__name__":"bs","__file__":p_};exec(compile(open(p_,encoding="utf8").read(),p_,"exec"),ns)
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
ns["build_all"]();SC=bpy.context.scene;G=ns["G"];os.makedirs(out,exist_ok=True);SHUT=.5;CAP=24
F=[f for p in rng.split(",") for f in range(int(p.split("-")[0]),int(p.split("-")[-1])+1)]
def screen(t):
    """screen position (full-size px) of a subset of vertices of every visible mesh"""
    ns["pose"](t);bpy.context.view_layer.update();cam=G["cam"];I=np.array(cam.matrix_world.inverted());k=cam.data.lens/36*1920;R={}
    for o in SC.objects:
        if o.type!="MESH" or o.hide_render or o.name.startswith("MX_CellSrc"): continue
        n=len(o.data.vertices)
        if not n: continue
        c=np.empty(n*3,np.float32);o.data.vertices.foreach_get("co",c);c=c.reshape(-1,3)[::max(1,n//3000)];c=np.c_[c,np.ones(len(c))]@np.array(o.matrix_world).T@I.T;z=-c[:,2];ok=z>.05;z=np.where(ok,z,1.);R[o.name]=np.c_[540+c[:,0]/z*k,960-c[:,1]/z*k,ok]
    return R
SH=lambda f: .14 if SET=="foot" and 5<=f<=14 else SHUT        # the pop: short shutter, crisp drops
def speed(f):
    A,B=screen(f),screen(f+SH(f));on=lambda Q:(Q[:,2]>0)&(Q[:,0]>0)&(Q[:,0]<1080)&(Q[:,1]>0)&(Q[:,1]<1920);v=0.
    for n in A:
        if n in B and len(A[n])==len(B[n]):
            m=on(A[n])&on(B[n])
            if m.sum()>=12: v=max(v,float(np.percentile(np.hypot(A[n][m,0]-B[n][m,0],A[n][m,1]-B[n][m,1]),90)))
    return v
FORCE=lambda f: 4 if SET=="foot" and(3<=f<=12 or 33<=f<=47 or 53<=f<=65 or 131<=f<=150 or 172<=f<=186 or 224<=f<=228 or 763<=f<=777 or 833<=f<=846) else 4 if SET=="macro" and(256<=f<=264 or 374<=f<=378 or 412<=f<=426 or 496<=f<=504 or 516<=f<=531) else 1
def count(f): v=speed(f)*pct/100;return v,(1 if pct<=25 else max(1 if v<2.5 else 2 if v<6 else 3,min(CAP,math.ceil(v/5)),FORCE(f)))   # fast moves the meter can miss
if os.environ.get("DRY"):
    tot=0
    for f in F: v,n=count(f);tot+=n;print("DRY",f,round(v,1),n,flush=True)
    print("DRYTOTAL",tot);F=[]
t0=time.time();done=0
for i,f in enumerate(F):
    ok=f"{out}/f{f:04d}.ok"
    if not force and os.path.exists(ok): continue
    v,n=count(f);ns["mx"]["settings"](pct,max(6,math.ceil(spp/n)))
    for k in range(n):
        ns["pose"](f+(k+.5)/n*SH(f) if n>1 else f);SC.render.filepath=f"{out}/f{f:04d}_{k}.png";bpy.ops.render.render(write_still=True)
    open(ok,"w").write(str(n));done+=1
    if done%10==1 or len(F)<30: print(f"PROG f{f} {i+1}/{len(F)} n={n} v={v:.0f}px avg={(time.time()-t0)/done:.1f}s left={(len(F)-i-1)*(time.time()-t0)/done/3600:.1f}h",flush=True)
print("ALLDONE",done,round((time.time()-t0)/60,1),"min",flush=True)
