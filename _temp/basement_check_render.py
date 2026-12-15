import bpy, sys, math, time
from mathutils import Vector
sc = bpy.context.scene
sc.render.resolution_percentage = 50
try: sc.eevee.taa_render_samples = 16
except Exception: pass
sc.render.image_settings.file_format = "PNG"
out = r"D:\3d shorts\_temp\basement_checks"
cams = []
# A: the real Camera_Main (frame 1 loop pose)
cams.append(("A_camera_main", sc.camera))
# B: temporary 75 mm telephoto square to the cutaway face (not saved)
cd = bpy.data.cameras.new("TMP_Tele"); cd.lens = 75
ct = bpy.data.objects.new("TMP_Tele", cd); sc.collection.objects.link(ct)
ct.location = (0.4, -19.0, -0.4); ct.rotation_euler = (math.radians(91.0), 0, 0)
cams.append(("B_tele_cutaway", ct))
for tag, cam in cams:
    sc.camera = cam
    sc.render.filepath = f"{out}\\{tag}.png"
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"RENDERED {tag} in {time.time()-t:.1f}s", flush=True)
