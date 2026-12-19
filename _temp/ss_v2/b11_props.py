"""Small FX props for S05 (snow into the mouth) and S09/S10 (ice glaze).
SNOW_LUMP: a lumpy fist-sized snow ball carried in the left mitten. SNOW_CRUMB_0..9: crumbs that fall off the lips.
All parked at z -100 and hidden from render; s_shots drives them.
"""
import bpy, bmesh, math, random
from mathutils import Vector, noise

C = {c.name: c for c in bpy.data.collections}
snow_mat = bpy.data.materials['MAT_SNOW']
rnd = random.Random(5)


def lumpy(name, radius, subdiv, amp, seed):
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    for v in bm.verts:
        n = v.co.normalized()
        k = noise.noise(n * 2.3 + Vector((seed, seed * 0.7, seed * 1.3)))
        k2 = noise.noise(n * 6.0 + Vector((seed * 2, 1.1, 0.3)))
        v.co = n * radius * (1.0 + amp * k + amp * 0.4 * k2)
    v_ = [v for v in bm.verts if v.co.z < -radius * 0.55]
    for v in v_:                                 # flattened where it sat in the mitten
        v.co.z = -radius * 0.55 + (v.co.z + radius * 0.55) * 0.3
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.clear()
    me.materials.append(snow_mat)
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, me)
    if not ob.users_collection:
        C['05_FX'].objects.link(ob)
    ob.location = (0, 0, -100)
    ob.hide_render = True
    return ob


lumpy('SNOW_LUMP', 0.032, 3, 0.22, 1.7)
for i in range(10):
    lumpy('SNOW_CRUMB_%d' % i, rnd.uniform(0.004, 0.009), 1, 0.3, i * 1.9)
print('b11 ok')
