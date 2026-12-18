import bpy,time
def load():
    ns={"__name__":"arm_anim"};exec(compile(open(r"D:\3d shorts\skintag\scripts\arm_anim.py",encoding="utf8").read(),"arm_anim.py","exec"),ns);bpy.app.driver_namespace["aa"]=ns;r=ns["build"]();ns["fit_hand"]();return r
def shots(frames,pct=25,spp=8,out=r"D:\3d shorts\_temp\t"):
    import os;os.makedirs(out,exist_ok=True);ns=bpy.app.driver_namespace["aa"];ns["mx"]["settings"](pct,spp);SC=bpy.context.scene;SC.camera=ns["G"]["cam"];t=time.time()
    for f in frames: ns["pose"](f);SC.render.filepath=out+r"\a%04d.png"%f;bpy.ops.render.render(write_still=True)
    return round((time.time()-t)/len(frames),2)
