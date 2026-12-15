import bpy, numpy as np
for n in ("Earth_Cutaway_Block", "HERO_PitLidFaceL"):
    o = bpy.data.objects[n]; me = o.data
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    ca = me.color_attributes["cA"]; c = np.zeros(len(ca.data) * 4); ca.data.foreach_get("color", c); c = c.reshape(-1, 4)
    for x0 in (3.30, 3.60):
        sel = np.abs(co[:, 0] - x0) < 0.025
        idx = np.argsort(-co[sel, 2])[:12:3]
        print("CA", n, x0, [(round(z, 2), round(y, 3), tuple(np.round(v, 2))) for z, y, v in zip(co[sel, 2][idx], co[sel, 1][idx], c[sel][idx])])
    print("MAT", n, [m.name for m in me.materials], "norm_y", me.polygons[len(me.polygons)//2].normal.y, o.hide_render)
