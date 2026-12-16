"""blender -b --factory-startup --python still.py -- PCT SPP OUTDIR f1,f2,...  quick stills"""
import bpy,sys,time,os
a=sys.argv[sys.argv.index("--")+1:];ns={"__name__":"ing"};exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"ing_anim.py"),encoding="utf8").read(),"ing_anim.py","exec"),ns)
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
t=time.time();print("BUILT",ns["build_all"](),round(time.time()-t,1),"s",flush=True);ns["mx"]["settings"](int(a[0]),int(a[1]));os.makedirs(a[2],exist_ok=True)
for f in a[3].split(","):
    t=time.time();ns["pose"](float(f));bpy.context.view_layer.update();bpy.context.scene.render.filepath=f"{a[2]}/f{int(float(f)):04d}.png";bpy.ops.render.render(write_still=True);print("STILL",f,round(time.time()-t,1),"s tip",[round(float(x),2) for x in ns["G"].get("tip",[])],flush=True)
