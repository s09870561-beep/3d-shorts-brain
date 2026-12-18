"""blender -b --factory-startup --python preview.py -- PCT SPP ABS_OUTDIR A B [STEP]   resumable"""
import bpy,sys,time,os
a=sys.argv[sys.argv.index("--")+1:];p=r"D:\3d shorts\blister\scripts\bl_"+os.environ.get("SET","foot")+"_anim.py";ns={"__name__":"bs","__file__":p}
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
exec(compile(open(p,encoding="utf8").read(),p,"exec"),ns);ns["build_all"]();ns["mx"]["settings"](int(a[0]),int(a[1]));os.makedirs(a[2],exist_ok=True);t=time.time();n=0
for f in range(int(a[3]),int(a[4])+1,int(a[5]) if len(a)>5 else 1):
    q=f"{a[2]}/f{f:04d}.png"
    if os.path.exists(q): continue
    ns["pose"](f);bpy.context.scene.render.filepath=q;bpy.ops.render.render(write_still=True);n+=1
print("PREVIEW DONE",n,"frames",round((time.time()-t)/max(n,1),2),"s each",flush=True)
