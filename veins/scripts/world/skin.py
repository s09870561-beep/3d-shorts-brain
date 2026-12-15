# Veins v2: skin-height queries in WIN_FRAME space (uncut arm, posed).
# skin_h(x, y) -> z of the skin surface above (x, y); used to keep vessels/props under or on the skin.
from mathutils.bvhtree import BVHTree as _BVH

def skin_bvh(force=False):
    ns = bpy.app.driver_namespace
    if not force and ns.get("vw_skin_bvh") is not None:
        return ns["vw_skin_bvh"]
    arm = D.objects["ARM"]
    bools = [m for m in arm.modifiers if m.type == 'BOOLEAN']
    st = [m.show_viewport for m in bools]
    for m in bools: m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = arm.evaluated_get(dg); me = ev.to_mesh()
    fr_inv = D.objects["WIN_FRAME"].matrix_world.inverted() @ arm.matrix_world
    bvh = _BVH.FromPolygons([fr_inv @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    ev.to_mesh_clear()
    for m, s_ in zip(bools, st): m.show_viewport = s_
    ns["vw_skin_bvh"] = bvh
    return bvh

def skin_h(x, y, default=0.0):
    bvh = skin_bvh()
    xs = np.atleast_1d(np.asarray(x, float)); ys = np.broadcast_to(np.asarray(y, float), xs.shape)
    out = np.empty(xs.shape)
    for i, (a, b) in enumerate(zip(xs, ys)):
        hit = bvh.ray_cast(V((a, b, 0.08)), V((0, 0, -1)), 0.2)
        out[i] = hit[0].z if hit[0] is not None else default
    return out

def skin_n(x, y):
    hit = skin_bvh().ray_cast(V((x, y, 0.08)), V((0, 0, -1)), 0.2)
    return hit[1] if hit[0] is not None else V((0, 0, 1))
