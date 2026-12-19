"""S04 micro set: cutaway cell (Sketchfab CC BY, dav169) at X=+3000, DNA thread THREAD_S04 that
super-coils by curve shape keys (straight -> spring -> yarn ball) and shrinks into a speck in the nucleus.
exec in Blender after g1_thread. Functions: thread_s04(), lights()."""
import bpy, math, mathutils
V = mathutils.Vector

P_N = V((2999.63, 2.08, 1.0))           # speck target inside the nucleus chromatin
START = P_N + V((-5.5, -7.0, 7.5))        # where the thread enters frame (towards the fingertip we dived through)
NPTS = 900


def _col(name):
    return bpy.data.collections[name]


def thread_s04():
    g1 = bpy.app.driver_namespace["dna_g1"]
    name = "THREAD_S04"
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    if bpy.data.curves.get(name):
        bpy.data.curves.remove(bpy.data.curves[name])
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(NPTS - 1)
    axis = (P_N - START)
    L = axis.length; u = axis.normalized()
    # orthonormal frame around the axis
    a = u.cross(V((0, 0, 1))).normalized(); b = u.cross(a).normalized()
    # positions are relative to the object origin at P_N
    straight, spring, ball = [], [], []
    for i in range(NPTS):
        t = i / (NPTS - 1)
        p = START + axis * t - P_N
        straight.append(p)
        # spring: 7 turns, radius 0.55, compressed to the last 45 % of the axis
        th = 2 * math.pi * 7 * t
        q = (START + axis * (0.55 + 0.45 * t)) - P_N + (a * math.cos(th) + b * math.sin(th)) * 0.55
        spring.append(q)
        # yarn ball radius 0.55 around the origin
        f1, f2 = 2 * math.pi * 9.0 * t, 2 * math.pi * 3.37 * t
        r = 0.55 * (0.55 + 0.45 * math.sin(math.pi * t))
        ball.append(V((math.sin(f1) * math.cos(f2), math.sin(f1) * math.sin(f2), math.cos(f1))) * r)
    for pt, p in zip(sp.points, straight):
        pt.co = (*p, 1)
    ob = bpy.data.objects.new(name, cu); ob.location = P_N
    _col("09_Micro").objects.link(ob)
    ob.shape_key_add(name="Basis")
    for kname, pts in (("spring", spring), ("ball", ball)):
        k = ob.shape_key_add(name=kname, from_mix=False)
        for d, p in zip(k.data, pts):
            d.co = p
    g1["make_thread"](ob, **{"Helix Radius": 0.11, "Strand Radius": 0.026, "Turns per Metre": 1.6,
                              "Rung Spacing": 0.075, "Resolution per Metre": 60.0, "Trim End": 1.0})
    return ob


def lights():
    """local key + rim for the micro set (area lights, so they do not reach the lawn or space sets)"""
    out = []
    for name, loc, energy, size, col in (("MICRO_KEY", P_N + V((-6, -8, 10)), 9000, 6.0, (1.0, 0.96, 0.92)),
                                         ("MICRO_RIM", P_N + V((7, 9, 6)), 4000, 5.0, (0.75, 0.88, 1.0))):
        ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, "AREA")
        ld.energy = energy; ld.size = size; ld.color = col
        ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, ld)
        if ob.name not in _col("09_Micro").objects:
            _col("09_Micro").objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (P_N - loc).to_track_quat("-Z", "Y").to_euler()
        out.append(ob)
    return out
