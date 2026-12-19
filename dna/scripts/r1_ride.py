"""S08-S12 ride: one path from the rope base above Eric's head, straight up through the clouds, past the
Moon, Sun, Jupiter, Saturn (through the rings) and Neptune, ending by New Horizons and Pluto (space set at Z=8000).
exec in Blender after g1_thread (+ g1b_taper, g1c_trimstart). Build: build_path(), rope(), planets(), clouds().
The path polyline + cumulative length live in driver_namespace['dna_ride'] for the animation script."""
import bpy, math, mathutils
from mathutils.geometry import interpolate_bezier
V = mathutils.Vector

TEX = r"D:\3d shorts\assets\dna\planets"
CTRL = [V(p) for p in [(-0.181, -0.276, 1.490), (-0.05, 0.0, 2.9), (0, 0.10, 420), (0, -380, 3000), (0, -1500, 5900),
                       (0, -1500, 7600), (-0.5, -700, 7999), (-30, -150, 8020), (-20, 25, 8015),
                       (-4.25, 5.11, 8005.12), (-1.4, 1.19, 8001.6), (-0.48, -0.74, 7999.7)]]
COL = "05_Space"


def _col(name):
    return bpy.data.collections[name]


def _link(ob, cname):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    _col(cname).objects.link(ob)


def build_path(step_pts=600):
    """Catmull-Rom-like smooth path through CTRL via auto-handle Beziers; returns (pts, cum)."""
    cu = bpy.data.curves.get("_ride_tmp") or bpy.data.curves.new("_ride_tmp", "CURVE")
    cu.splines.clear(); cu.dimensions = "3D"
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(CTRL) - 1)
    for bp, c in zip(sp.bezier_points, CTRL):
        bp.co = c; bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.update_tag()
    bps = sp.bezier_points
    pts = []
    for a, b in zip(bps[:-1], bps[1:]):
        seg = interpolate_bezier(a.co, a.handle_right, b.handle_left, b.co, step_pts)
        pts += seg if not pts else seg[1:]
    cum = [0.0]
    for p, q in zip(pts[:-1], pts[1:]):
        cum.append(cum[-1] + (q - p).length)
    bpy.app.driver_namespace["dna_ride"] = {"pts": [tuple(p) for p in pts], "cum": cum}
    return pts, cum


def at(s):
    """position and unit tangent at arc length s along the ride path"""
    R = bpy.app.driver_namespace["dna_ride"]; pts, cum = R["pts"], R["cum"]
    s = max(0.0, min(cum[-1], s))
    lo, hi = 0, len(cum) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if cum[m] <= s: lo = m
        else: hi = m
    t = (s - cum[lo]) / max(1e-9, cum[hi] - cum[lo])
    p = V(pts[lo]).lerp(V(pts[hi]), t)
    d = (V(pts[hi]) - V(pts[lo])).normalized()
    return p, d


def rope(name="THREAD_RIDE"):
    R = bpy.app.driver_namespace["dna_ride"]
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old)
    if bpy.data.curves.get(name):
        bpy.data.curves.remove(bpy.data.curves[name])
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"
    # decimate the dense polyline to ~2 m spacing (keeps every point near the ends)
    pts, cum = R["pts"], R["cum"]
    keep, last = [], -1e9
    for p, s in zip(pts, cum):
        if s - last >= 2.0 or s < 40 or s > cum[-1] - 60:
            keep.append(p); last = s
    if keep[-1] != pts[-1]:
        keep.append(pts[-1])
    sp = cu.splines.new("POLY"); sp.points.add(len(keep) - 1)
    for pt, p in zip(sp.points, keep):
        pt.co = (*p, 1)
    ob = bpy.data.objects.new(name, cu); _col("04_DNA_Thread").objects.link(ob)
    g1 = bpy.app.driver_namespace["dna_g1"]
    g1["make_thread"](ob, **{"Helix Radius": 0.12, "Strand Radius": 0.03, "Turns per Metre": 1.5,
                              "Rung Spacing": 0.06, "Resolution per Metre": 50.0, "Trim End": 1.0})
    return ob


def _planet_mat(name, tex, emission=0.0, rough=0.85):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ("OUTPUT_MATERIAL", "BSDF_PRINCIPLED"):
            nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(f"{TEX}\\{tex}", check_existing=True)
    tn.location = (-500, 200)
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0; mul.inputs["B"].default_value = (0.8, 0.8, 0.8, 1); mul.location = (-250, 200)
    nt.links.new(tn.outputs["Color"], mul.inputs["A"]); nt.links.new(mul.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emission:
        nt.links.new(tn.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emission
    return m


def _sphere(name, radius, mat, loc, segs=(128, 64)):
    import bmesh
    ob = bpy.data.objects.get(name)
    if ob is None:
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        bm.loops.layers.uv.new()
        bmesh.ops.create_uvsphere(bm, u_segments=segs[0], v_segments=segs[1], radius=1.0, calc_uvs=True)
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(name, me); _col(COL).objects.link(ob)
    ob.scale = (radius,) * 3; ob.location = loc
    ob.data.materials.clear(); ob.data.materials.append(mat)
    return ob


def _ring(name, r_in, r_out, mat, segs=256):
    import bmesh
    ob = bpy.data.objects.get(name)
    if ob:
        return ob
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    vin, vout = [], []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        vin.append(bm.verts.new((r_in * math.cos(a), r_in * math.sin(a), 0)))
        vout.append(bm.verts.new((r_out * math.cos(a), r_out * math.sin(a), 0)))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((vin[i], vout[i], vout[j], vin[j]))
        for lp in f.loops:
            lp[uv].uv = (0.0 if lp.vert in vin else 1.0, 0.5)   # ring texture runs along U (inner -> outer)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); _col(COL).objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def _ring_mat():
    m = bpy.data.materials.get("M_SaturnRing") or bpy.data.materials.new("M_SaturnRing")
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ("OUTPUT_MATERIAL", "BSDF_PRINCIPLED"):
            nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(f"{TEX}\\8k_saturn_ring_alpha.png", check_existing=True)
    nt.links.new(tn.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tn.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.9
    m.surface_render_method = "DITHERED"
    try:
        m.use_backface_culling = False
    except Exception:
        pass
    return m


# cue frame -> (body, radius, side clearance, texture, emission)
BODIES = [("MOON", 60, 55, "2k_moon.jpg", 0.0), ("SUN_BODY", 420, 330, "2k_sun.jpg", 8.0),
          ("JUPITER", 210, 140, "8k_jupiter.jpg", 0.0), ("SATURN", 170, 0, "8k_saturn.jpg", 0.0),
          ("NEPTUNE", 85, 60, "2k_neptune.jpg", 0.0)]


def planets(s_at_cue, sides):
    """s_at_cue: arc length of the camera at each body's cue; sides: unit side vectors (world) to place them."""
    out = []
    for (name, r, clear, tex, emis), s, side in zip(BODIES, s_at_cue, sides):
        p, d = at(s)
        side = V(side); side = (side - d * side.dot(d)).normalized()
        if name == "SATURN":
            # path pierces the ring plane at radius ~1.65 R: centre offset sideways, ring plane holds the side axis
            c = p + side * (1.65 * r)
            ob = _sphere(name, r, _planet_mat("M_" + name, tex), c)
            ring = _ring("SATURN_RING", 1.24, 2.27, _ring_mat())
            ring.parent = ob; ring.location = (0, 0, 0)
            # ring normal ~ along the path direction, tilted 20 deg so it reads as a disc
            q = (d.lerp(side.cross(d), 0.35)).normalized().to_track_quat("Z", "Y")
            ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = q
        else:
            c = p + side * (r + clear)
            ob = _sphere(name, r, _planet_mat("M_" + name, tex, emis, 1.0 if emis else 0.85), c)
        if emis:
            ob.visible_shadow = False
        out.append(ob)
    return out


def clouds(z0=330.0, n=5, size=2600.0):
    """flat cloud cards the rising camera punches through (procedural noise alpha, soft white)."""
    m = bpy.data.materials.get("M_CloudCard") or bpy.data.materials.new("M_CloudCard")
    m.use_nodes = True; nt = m.node_tree
    for nn in list(nt.nodes):
        nt.nodes.remove(nn)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 14.0; ns.inputs["Detail"].default_value = 8
    ns.inputs["Roughness"].default_value = 0.62
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.48; cr.color_ramp.elements[1].position = 0.70
    pr = nt.nodes.new("ShaderNodeBsdfPrincipled"); pr.inputs["Base Color"].default_value = (0.78, 0.80, 0.82, 1)
    pr.inputs["Roughness"].default_value = 1.0
    pr.inputs["Emission Color"].default_value = (0.95, 0.97, 1.0, 1); pr.inputs["Emission Strength"].default_value = 0.9
    try:
        pr.inputs["Subsurface Weight"].default_value = 0.0
    except Exception:
        pass
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"]); nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(pr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "BLENDED"
    obs = []
    for i in range(n):
        name = f"CLOUD_{i}"
        ob = bpy.data.objects.get(name)
        if ob is None:
            me = bpy.data.meshes.new(name)
            h = 0.5
            me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)])
            ob = bpy.data.objects.new(name, me); _col("01_Terrain").objects.link(ob)
            ob.data.materials.append(m)
        ob.scale = (size, size, 1); ob.location = (37.0 * i, -23.0 * i, z0 + 32.0 * i)
        ob.rotation_euler = (0, 0, 0.7 * i)
        ob.visible_shadow = False
        obs.append(ob)
    return obs
