# blender -b meteor.blend -P render_hero.py -- 56 520 685     full-res hero frames (never saves the .blend)
import bpy, sys, time
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.eevee.taa_render_samples = 64; r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.image_settings.file_format = 'PNG'; sc.camera = bpy.data.objects['CAM_Main']
for a in sys.argv[sys.argv.index('--') + 1:]:
    f = int(a); t = time.time(); sc.frame_set(f)
    r.filepath = rf"D:\3d shorts\meteor\previews\hero\HERO_f{f:03d}_v2.png"
    bpy.ops.render.render(write_still=True); print('HERO', f, round(time.time() - t), 's', flush=True)
