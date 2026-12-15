import bpy
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
for f in (1120, 1180, 1230):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for n in ("AN_donkey", "AN_cow"):
        c = bpy.data.objects[n]
        ms = [o for o in c.children_recursive if o.type == "MESH"]
        pts = [o.evaluated_get(dg).matrix_world @ v.co for o in ms for v in o.evaluated_get(dg).data.vertices]
        mn = [round(min(p[i] for p in pts), 2) for i in range(3)]; mx = [round(max(p[i] for p in pts), 2) for i in range(3)]
        cv = world_to_camera_view(sc, sc.camera, c.matrix_world.translation)
        print(f, n, "ctl", [round(v, 2) for v in c.matrix_world.translation], "scale", round(c.matrix_world.to_scale()[0], 4),
              "| mesh bbox", mn, mx, "| cam", round(cv.x, 2), round(cv.y, 2), round(cv.z, 1), "| hide", [o.hide_render for o in ms])
