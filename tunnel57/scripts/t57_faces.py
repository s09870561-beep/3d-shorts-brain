"""Sculpted facial shape keys (Smile / BrowsUp / Worry) on the CC head meshes + per-character animation."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math
from mathutils import Vector
O = bpy.data.objects

def part(tpl, prefix):
    return next(o for o in O[tpl].children if o.type == 'MESH' and any(s.material and s.material.name.startswith(prefix) for s in o.material_slots))

def sculpt(tpl):
    a = O[tpl]; head = part(tpl, "Std_Skin_Head"); me = head.data
    up_t = [v.co for v in part(tpl, "Std_Upper_Teeth").data.vertices]
    tz = min(v.z for v in up_t); tyf = min(v.y for v in up_t)
    eye = next(b for b in a.data.bones if b.name.startswith("CC_Base_L_Eye") and "scaleComp" not in b.name).head_local
    V = [v.co.copy() for v in me.vertices]
    def surf(x, z):   # front-most skin point near (x, z)
        c = [p for p in V if abs(p.x - x) < 0.007 and abs(p.z - z) < 0.007]
        return min(c, key=lambda p: p.y) if c else Vector((x, tyf - 0.02, z))
    front_lim = eye.y + 0.03
    if not me.shape_keys: head.shape_key_add(name="Basis", from_mix=False)
    def key(name, blobs):
        kb = me.shape_keys.key_blocks.get(name) or head.shape_key_add(name=name, from_mix=False)
        for i, p in enumerate(V):
            d = Vector()
            if p.y < front_lim:
                for c, sx, sz, disp in blobs:
                    w = math.exp(-(((p.x - c.x) / sx) ** 2 + ((p.z - c.z) / sz) ** 2 + ((p.y - c.y) / 0.02) ** 2))
                    d += disp * w
            kb.data[i].co = p + d
        kb.slider_max = 1.2
    mz = tz - 0.004
    for s in (1, -1):
        pass
    cL, cR = surf(0.029, mz), surf(-0.029, mz)
    chL, chR = surf(0.036, mz + 0.028), surf(-0.036, mz + 0.028)
    bL, bR = surf(eye.x, eye.z + 0.024), surf(-eye.x, eye.z + 0.024)
    biL, biR = surf(0.011, eye.z + 0.020), surf(-0.011, eye.z + 0.020)
    key("Smile", [(cL, 0.014, 0.011, Vector((0.0065, 0.005, 0.0115))), (cR, 0.014, 0.011, Vector((-0.0065, 0.005, 0.0115))),
                  (chL, 0.017, 0.013, Vector((0.001, -0.003, 0.006))), (chR, 0.017, 0.013, Vector((-0.001, -0.003, 0.006))),
                  (surf(0.0, mz), 0.018, 0.008, Vector((0.0, 0.001, 0.0045)))])
    key("BrowsUp", [(bL, 0.024, 0.010, Vector((0, -0.001, 0.0065))), (bR, 0.024, 0.010, Vector((0, -0.001, 0.0065)))])
    key("Worry", [(biL, 0.012, 0.009, Vector((0, -0.001, 0.005))), (biR, 0.012, 0.009, Vector((0, -0.001, 0.005))),
                  (cL, 0.010, 0.009, Vector((0.0, 0.001, -0.004))), (cR, 0.010, 0.009, Vector((0.0, 0.001, -0.004)))])
    return head

if __name__ == "__main__" or True:
    for tpl in ("Toon_Template", "Girl_Template"):
        sculpt(tpl)
    print("sculpted")
