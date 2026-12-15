# background preview render: blender -b veins.blend --python render_preview.py -- <pct> <spp> <a> <b> [<a> <b> ...]
import bpy,sys,os,time
argv=sys.argv[sys.argv.index("--")+1:]; pct,spp=int(argv[0]),int(argv[1]); rngs=[(int(argv[i]),int(argv[i+1])) for i in range(2,len(argv),2)]
ns={"__name__":"veins_bg"}
for f_ in("set_inside","look_inside","anim_inside"):
    exec(open(f"D:/3d shorts/veins/scripts/{f_}.py",encoding="utf-8").read(),ns)
sc=bpy.context.scene; r=sc.render; r.resolution_percentage=pct; sc.eevee.taa_render_samples=spp; r.use_motion_blur=False
OUT=os.environ.get("VOUT","D:/3d shorts/veins/preview/frames/"); os.makedirs(OUT,exist_ok=True); log=open("D:/3d shorts/veins/preview/render.log","a")
for a,b in rngs:
    for f in range(a,b+1):
        fp=OUT+f"f_{f:04d}.png"
        if os.path.exists(fp): continue
        t=time.time(); ns["state"](f); t1=time.time(); r.filepath=fp; bpy.ops.render.render(write_still=True)
        log.write(f"{f} state {t1-t:.2f} render {time.time()-t1:.2f}\n"); log.flush()
log.write("DONE\n"); log.close()
