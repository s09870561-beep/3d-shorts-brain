"""blender -b --factory-startup --python preview.py -- PCT SPP OUTDIR A B   quick frame range, one sample per frame, resumable"""
import bpy,sys,time,os
a=sys.argv[sys.argv.index("--")+1:];ns={"__name__":"ing"};exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"ing_anim.py"),encoding="utf8").read(),"ing_anim.py","exec"),ns)
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
ns["build_all"]();ns["mx"]["settings"](int(a[0]),int(a[1]));os.makedirs(a[2],exist_ok=True);t=time.time();n=0
for f in range(int(a[3]),int(a[4])+1):
    p=f"{a[2]}/p{f:04d}.png"
    if os.path.exists(p): continue
    ns["pose"](f);bpy.context.scene.render.filepath=p;bpy.ops.render.render(write_still=True);n+=1
print("PREVIEW DONE",n,"frames",round((time.time()-t)/max(n,1),2),"s each",flush=True)
