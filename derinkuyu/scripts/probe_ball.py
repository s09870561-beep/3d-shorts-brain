import bpy
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
for f in (1895, 2085):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        e = o.evaluated_get(dg); n = len(e.data.vertices)
        if n not in (12, 42, 162, 642) and not o.name.startswith(("Smoke", "Lamp", "DustPuff", "WallDust", "CarveDust")): continue
        c = e.matrix_world.translation; sz = max(e.dimensions)
        cv = world_to_camera_view(sc, sc.camera, c)
        if sz > 0.3 and 0 <= cv.x <= 1 and 0 <= cv.y <= 1 and cv.z > 0:
            print("BALL", f, o.name, "verts", n, "size", round(sz, 2), "at", [round(x, 1) for x in c], "hide_render", o.hide_render,
                  "mats", [m.name for m in o.data.materials if m][:1])
