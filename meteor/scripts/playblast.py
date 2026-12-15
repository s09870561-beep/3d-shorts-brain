# Meteor reel - fast viewport preview (Gate 2). Runs inside the OPEN Blender (OpenGL viewport, no second process).
#   exec(open(...).read()); pb_run(range(1, 1144), out, shading='MATERIAL')
# Restores every setting it touches. JPG frames; mux with the locked VO via mux_playblast.sh
import bpy, os, time
D = bpy.data
WORLD = True     # scene world = our sky; scene lights stay off (shadows cost 26 s/frame)
def pb_run(frames, out, shading='MATERIAL', size=(540, 960), hide=(), budget=150.0):
    """renders frames that do not exist yet until `budget` seconds are used (MCP calls die at 180 s). returns (done, left, s/frame)"""
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene; r = sc.render; ee = sc.eevee
    win = bpy.context.window_manager.windows[0]
    area = next(a for a in win.screen.areas if a.type == 'VIEW_3D'); sp = area.spaces.active
    reg = next(x for x in area.regions if x.type == 'WINDOW')
    cam = D.objects['CAM_Main']
    keep = dict(f=sc.frame_current, x=r.resolution_x, y=r.resolution_y, p=r.resolution_percentage, fp=r.filepath, mb=r.use_motion_blur,
                cmp=r.use_compositing, fmt=r.image_settings.file_format, taa=ee.taa_samples, sh=sp.shading.type, ov=sp.overlay.show_overlays,
                cam=sc.camera, persp=sp.region_3d.view_perspective, simp=r.use_simplify, dof=cam.data.dof.use_dof, giz=sp.show_gizmo)
    hid = []
    todo = [f for f in frames if not os.path.exists(f"{out}/f{f:04d}.jpg")]; n = 0; t0 = time.time()
    try:
        r.resolution_x, r.resolution_y = size; r.resolution_percentage = 100; r.use_motion_blur = False
        r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
        ee.taa_samples = 4; cam.data.dof.use_dof = False; sc.camera = cam
        sp.shading.type = shading; sp.overlay.show_overlays = False; sp.show_gizmo = False; sp.region_3d.view_perspective = 'CAMERA'
        if shading == 'MATERIAL': sp.shading.use_scene_lights = False; sp.shading.use_scene_world = WORLD
        for nm in hide:
            for o in D.objects:
                if o.name.startswith(nm) and not o.hide_get(): o.hide_set(True); hid.append(o)
        for f in todo:
            sc.frame_set(f); r.filepath = f"{out}/f{f:04d}.jpg"
            with bpy.context.temp_override(window=win, area=area, region=reg, space_data=sp):
                bpy.ops.render.opengl(write_still=True, view_context=True)
            n += 1
            if time.time() - t0 > budget: break
    finally:
        for o in hid: o.hide_set(False)
        r.image_settings.file_format = keep['fmt']; r.resolution_x = keep['x']; r.resolution_y = keep['y']; r.resolution_percentage = keep['p']
        r.filepath = keep['fp']; r.use_motion_blur = keep['mb']; ee.taa_samples = keep['taa']; sp.shading.type = keep['sh']
        sp.overlay.show_overlays = keep['ov']; sp.show_gizmo = keep['giz']; sc.camera = keep['cam']; cam.data.dof.use_dof = keep['dof']
        sp.region_3d.view_perspective = keep['persp']; sc.frame_set(keep['f'])
    dt = time.time() - t0
    return n, len(todo) - n, round(dt / max(n, 1), 2)

def pb_start(frames, out, size=(540, 960)):
    """non-blocking: one frame per timer tick inside the open Blender. Progress = files in `out`; stop with pb_stop()"""
    os.makedirs(out, exist_ok=True)
    todo = [f for f in frames if not os.path.exists(f"{out}/f{f:04d}.jpg")]
    st = dict(todo=todo, out=out, stop=False, err=0); bpy.app.driver_namespace['PB'] = st
    def tick():
        if st['stop'] or not st['todo']:
            open(os.path.join(out, 'DONE.txt'), 'w').write(f"stopped={st['stop']} left={len(st['todo'])} err={st['err']}"); return None
        chunk = st['todo'][:6]
        try:
            pb_run(chunk, out, size=size, budget=1e9); st['todo'] = st['todo'][6:]
        except Exception as e:
            st['err'] += 1; open(os.path.join(out, 'error.txt'), 'a').write(repr(e) + '\n')
            if st['err'] > 5: st['stop'] = True
        return 0.3
    bpy.app.timers.register(tick, first_interval=0.5); return len(todo)
def pb_stop(): bpy.app.driver_namespace['PB']['stop'] = True
