import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera; o = bpy.data.objects["OUT_RadonVent"]
for f in (1846, 1847, 1848):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
    P = [(lambda v: (v.x * 1080, (1 - v.y) * 1920))(w2c(sc, cam, ev.matrix_world @ v.co)) for v in me.vertices]
    xs = []
    for e in me.edges:
        a, b = P[e.vertices[0]], P[e.vertices[1]]
        for k in range(41):
            t = k / 40; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
            if 985 <= y <= 1089: xs.append(round(x))
    print("OV4| f", f, "stroke x in caption band:", (min(xs), max(xs)) if xs else None, "| motion-blurred? camera moving")
    ev.to_mesh_clear()
