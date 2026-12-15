"""Low-res frames from a timer in the open Blender, one per tick. rs_start(frames,out,w,h,samples); rs_stop()."""
import bpy,os,time
def rs_start(frames,out,w=432,h=768,samples=10,ext="jpg"):
    os.makedirs(out,exist_ok=True);sc=bpy.context.scene;r=sc.render;r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100;r.image_settings.file_format="JPEG";r.image_settings.quality=93;r.use_motion_blur=False;r.use_persistent_data=True;sc.eevee.taa_render_samples=samples
    Q=dict(todo=[f for f in frames if not os.path.exists(f"{out}/f{f:04d}.{ext}")],out=out,stop=False,err=0,log=[]);bpy.app.driver_namespace["RS"]=Q;ns=bpy.app.driver_namespace["rc"]
    for x in("DONE.txt","error.txt"):
        if os.path.exists(f"{out}/{x}"):os.remove(f"{out}/{x}")
    def tick():
        if bpy.app.driver_namespace.get("RS") is not Q:return None
        if Q["stop"] or not Q["todo"] or Q["err"]>4:
            r.resolution_x,r.resolution_y=1080,1920;open(f"{out}/DONE.txt","w").write(f"left={len(Q['todo'])} err={Q['err']} stop={Q['stop']}");return None
        f=Q["todo"][0]
        try:
            t=time.time();ns["go"](f);r.filepath=f"{out}/tmp.{ext}";bpy.ops.render.render(write_still=True);os.replace(f"{out}/tmp.{ext}",f"{out}/f{f:04d}.{ext}");Q["todo"].pop(0);Q["log"].append((f,round(time.time()-t,1)))
        except Exception as e:
            import traceback;Q["err"]+=1;open(f"{out}/error.txt","a").write(f"{f} {traceback.format_exc()}\n")
        return .05
    bpy.app.timers.register(tick,first_interval=1.);return len(Q["todo"])
def rs_stop():bpy.app.driver_namespace["RS"]["stop"]=True
