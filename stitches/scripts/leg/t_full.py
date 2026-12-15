exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS + "leg/a_sec2.py").read())
import os
e=sc.eevee; print("EEVEE",{k:getattr(e,k) for k in ("use_raytracing","ray_tracing_method","shadow_pool_size","shadow_ray_count","shadow_step_count","use_shadow_jitter_viewport","shadow_resolution_scale","use_fast_gi","fast_gi_resolution") if hasattr(e,k)}, e.ray_tracing_options.resolution_scale, r.use_motion_blur, sc.view_settings.view_transform)
for f in map(float,os.environ["FR"].split(",")):
    apply(f); print("T",f,still("D:/3d shorts/_temp/leg_v2/F_%07.2f.png"%f,100,int(os.environ.get("SPP","32"))),flush=True)
