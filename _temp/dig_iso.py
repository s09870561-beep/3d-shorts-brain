import bpy, numpy as np
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(1); r = sc.render; r.resolution_percentage = 50; sc.eevee.taa_render_samples = 4; r.use_overwrite = True
r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.3, 0.7, 0.30, 0.36
cands = []
for o in bpy.data.objects:
    if o.hide_render or o.type not in ("MESH", "CURVE", "VOLUME"): continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; mn = [min(p[i] for p in bb) for i in range(3)]; mx = [max(p[i] for p in bb) for i in range(3)]
    if mn[0] < 1 and mx[0] > -1 and mn[1] < 0.6 and mx[1] > -0.6 and mn[2] < 0.5 and mx[2] > -0.5: cands.append(o)
print("ISO| cands", [o.name for o in cands])
def val():
    r.filepath = "D:/3d shorts/_temp/bench/iso.png"; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load("D:/3d shorts/_temp/bench/iso.png", check_existing=False); a = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4)
    y = im.size[1] - 1 - 645; v = a[y, 270, :3].mean() * 255; bpy.data.images.remove(im); return v
print("ISO| base", round(val(), 1))
for o in cands:
    o.hide_render = True; print("ISO| without", o.name, round(val(), 1), flush=True); o.hide_render = False
