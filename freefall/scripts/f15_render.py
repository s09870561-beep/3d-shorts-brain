"""Half-res preview frames from a timer inside the open Blender, one frame per tick. rs_start(frames,out); rs_stop()."""
import bpy, os, time
FAST=[(28,36),(64,73),(102,104),(128,141),(486,490),(1083,1095)]
def steps(f): return 8 if 917<=f<=949 else 6 if any(a<=f<=b for a,b in FAST) else 1
def rs_start(frames,out,w=540,h=960,samples=20,ext='jpg'):
    os.makedirs(out,exist_ok=True); sc=bpy.context.scene; r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100; r.image_settings.file_format='JPEG' if ext=='jpg' else 'PNG'; r.image_settings.color_mode='RGB'; r.image_settings.quality=93; r.image_settings.compression=40; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.use_persistent_data=True; sc.eevee.taa_render_samples=samples
    S=dict(todo=[f for f in frames if not os.path.exists(f'{out}/f{f:04d}.{ext}')],out=out,stop=False,err=0); bpy.app.driver_namespace['RS']=S
    for x in('DONE.txt','error.txt'):
        if os.path.exists(f'{out}/{x}'): os.remove(f'{out}/{x}')
    def tick():
        if bpy.app.driver_namespace.get('RS') is not S: return None   # a newer batch took over
        if S['stop'] or not S['todo'] or S['err']>4:
            r.resolution_x,r.resolution_y=1080,1920; open(f'{out}/DONE.txt','w').write(f"left={len(S['todo'])} err={S['err']} stop={S['stop']}"); return None
        f=S['todo'][0]
        try:
            sc.eevee.motion_blur_steps=steps(f); sc.frame_set(f); r.filepath=f'{out}/tmp.{ext}'; bpy.ops.render.render(write_still=True); os.replace(f'{out}/tmp.{ext}',f'{out}/f{f:04d}.{ext}'); S['todo'].pop(0)
        except Exception as e: S['err']+=1; open(f'{out}/error.txt','a').write(f'{f} {e!r}\n')
        return .05
    bpy.app.timers.register(tick,first_interval=1.); return len(S['todo'])
def rs_stop(): bpy.app.driver_namespace['RS']['stop']=True
