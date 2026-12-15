# Fast motion-test: viewport render of one clip inside the open Blender. Set CLIP=(name,a,b) before exec.
import bpy, os, time
sc = bpy.context.scene
exec(bpy.data.texts["t57_handlers.py"].as_string())
sc.render.resolution_percentage = 50; sc.eevee.taa_samples = 4
ims = sc.render.image_settings; ims.media_type = 'IMAGE'; ims.file_format = 'PNG'
win = bpy.context.window_manager.windows[0]
area = next(a for a in win.screen.areas if a.type == 'VIEW_3D'); sp = area.spaces.active
sp.shading.type = 'RENDERED'; sp.overlay.show_overlays = False; sp.region_3d.view_perspective = 'CAMERA'
region = next(r for r in area.regions if r.type == 'WINDOW')
name, a, b = CLIP
d = os.path.join(r"D:\3d shorts\tunnel57\renders\clips", name); os.makedirs(d, exist_ok=True)
for f in os.listdir(d): os.remove(os.path.join(d, f))
sc.frame_start, sc.frame_end = a, b; sc.render.filepath = os.path.join(d, "f_")
t = time.time()
with bpy.context.temp_override(window=win, area=area, region=region):
    bpy.ops.render.opengl(animation=True)
sc.frame_start, sc.frame_end = 1, 1614; sc.render.resolution_percentage = 100
sp.shading.type = 'SOLID'
print(name, round(time.time() - t, 1), "s", len(os.listdir(d)), "frames")
