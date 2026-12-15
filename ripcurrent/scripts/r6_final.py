"""Full-res final: 1080x1920 PNG, EEVEE 32 spp, motion blur (shutter .5) with per-frame steps from render_full/blur_plan.json.
The frame handler rc_frame calls go(frame+subframe), so the blur sees the code-driven motion. Every 8th frame first, then the rest.
rf_start(); rf_stop(). Resumable: skips frames already written."""
import bpy,os,time,json
OUT=r"D:\3d shorts\ripcurrent\render_full"
def rc_frame(scene,dg=None):
    f=scene.frame_current+scene.frame_subframe
    if 1<=f<1118:bpy.app.driver_namespace["rc"]["go"](min(max(f,1.),1117.))
def install():
    H=bpy.app.handlers.frame_change_pre
    for h in list(H):
        if getattr(h,"__name__","")=="rc_frame":H.remove(h)
    H.append(rc_frame)
def rf_start(frames=None,samples=32):
    install();os.makedirs(OUT,exist_ok=True);sc=bpy.context.scene;r=sc.render
    r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,100;r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=40
    r.use_motion_blur=True;r.motion_blur_shutter=.5;r.use_persistent_data=True;sc.eevee.taa_render_samples=samples
    st={int(k):v for k,v in json.load(open(OUT+"/blur_plan.json"))["steps"].items()}
    fr=frames or list(range(1,1118));fr=[f for f in fr if f%8==1]+[f for f in fr if f%8!=1]
    Q=dict(todo=[f for f in fr if not os.path.exists(f"{OUT}/f{f:04d}.png")],stop=False,err=0);bpy.app.driver_namespace["RF"]=Q
    for x in("DONE.txt","error.txt"):
        if os.path.exists(f"{OUT}/{x}"):os.remove(f"{OUT}/{x}")
    def tick():
        if bpy.app.driver_namespace.get("RF") is not Q:return None
        if Q["stop"] or not Q["todo"] or Q["err"]>6:
            open(f"{OUT}/DONE.txt","w").write(f"left={len(Q['todo'])} err={Q['err']} stop={Q['stop']}");return None
        f=Q["todo"][0]
        try:
            t=time.time();sc.eevee.motion_blur_steps=st.get(f,1);sc.frame_set(f);r.filepath=f"{OUT}/tmp.png";bpy.ops.render.render(write_still=True);os.replace(f"{OUT}/tmp.png",f"{OUT}/f{f:04d}.png");Q["todo"].pop(0)
            open(f"{OUT}/log.txt","a").write(f"{f} {st.get(f,1)} {time.time()-t:.1f} {time.strftime('%H:%M:%S')}\n")
        except Exception as e:
            import traceback;Q["err"]+=1;open(f"{OUT}/error.txt","a").write(f"{f} {traceback.format_exc()}\n")
        return .05
    bpy.app.timers.register(tick,first_interval=1.);return len(Q["todo"])
def rf_stop():bpy.app.driver_namespace["RF"]["stop"]=True
