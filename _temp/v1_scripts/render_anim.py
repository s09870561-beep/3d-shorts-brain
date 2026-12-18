"""blender -b FILE.blend --python render_anim.py -- arm|macro PCT SPP OUTDIR "1-120,672-782" [force]
Writes OUT/<set>_<frame>_<k>.png, one file per blur sample (assembled later in linear light). Skips finished frames, so it can be stopped and restarted."""
import bpy,sys,os,math,time
a=sys.argv[sys.argv.index("--")+1:];which,pct,spp,out,rng=a[0],int(a[1]),int(a[2]),a[3],a[4];force=len(a)>5
S=r"D:\3d shorts\skintag\scripts";n=which+"_anim";ns={"__name__":n};exec(compile(open(S+"\\"+n+".py",encoding="utf8").read(),n+".py","exec"),ns);ns["build"]()
if which=="arm": ns["fit_hand"]()
SC=bpy.context.scene;G=ns["G"];SC.camera=G["cam"];os.makedirs(out,exist_ok=True);F=[f for p in rng.split(",") for f in range(int(p.split("-")[0]),int(p.split("-")[-1])+1)];t0=time.time();SHUT=.5;done=0
def px(f,g):
    ns["camera"](f);P=ns["anchors"]((f+g)/2);A=[ns["project"](G["cam"],p) for p in P];ns["camera"](g);B=[ns["project"](G["cam"],p) for p in P];return max([math.hypot(u[0]-v[0],u[1]-v[1]) for u,v in zip(A,B) if u and v]+[0])
for i,f in enumerate(F):
    if not force and os.path.exists(f"{out}/{which}_{f:04d}.ok"): continue
    v=px(f-SHUT/2,f+SHUT/2)*pct/100;n=min(18,max(ns["subs"](f),math.ceil(v/5)));s=max(4,math.ceil(spp/n));ns["mx"]["settings"](pct,s)
    for k in range(n):
        ns["pose"](f+((k+.5)/n-.5)*SHUT if n>1 else f);SC.render.filepath=f"{out}/{which}_{f:04d}_{k}.png";bpy.ops.render.render(write_still=True)
    for k in range(n,18):
        if os.path.exists(f"{out}/{which}_{f:04d}_{k}.png"): os.remove(f"{out}/{which}_{f:04d}_{k}.png")
    open(f"{out}/{which}_{f:04d}.ok","w").write(str(n));done+=1
    if done%10==1: print(f"PROG {which} f{f} {i+1}/{len(F)} n={n} v={v:.1f}px avg={(time.time()-t0)/done:.2f}s left={(len(F)-i-1)*(time.time()-t0)/done/60:.0f}min",flush=True)
print("ALLDONE",which,round((time.time()-t0)/60,1),"min",flush=True)
