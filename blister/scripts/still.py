"""blender -b --factory-startup --python still.py -- PCT SPP ABS_OUTDIR f1,f2,..."""
import bpy,sys,time,os
a=sys.argv[sys.argv.index("--")+1:];p=r"D:\3d shorts\blister\scripts\bl_"+os.environ.get("SET","foot")+"_anim.py";ns={"__name__":"bl","__file__":p}
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
exec(compile(open(p,encoding="utf8").read(),p,"exec"),ns);t=time.time();print("BUILT",ns["build_all"](),round(time.time()-t,1),"s",flush=True);ns["mx"]["settings"](int(a[0]),int(a[1]));os.makedirs(a[2],exist_ok=True)
for f in a[3].split(","):
    t=time.time();ns["pose"](float(f));bpy.context.view_layer.update();bpy.context.scene.render.filepath=f"{a[2]}/f{int(float(f)):04d}.png";bpy.ops.render.render(write_still=True);print("STILL",f,round(time.time()-t,1),"s",flush=True)
