"""Gate 4 earthy art direction: forest asset retint (emerald pines, brown bark, mossy rocks; baked frost hooked to
scene['frost'] so it only appears in S10-S12) + lightweight forest-floor dressing (grass tufts, fallen twigs; GN,
no shadow casting). bpy.data only."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
import cv_common as C, cv_set as S
from cv_common import NB


def _srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def _luma_remap(mat, lo, hi, gain=1.0):
    """Base Color -> luminance -> palette ramp (keeps the texture's detail, enforces our colours)."""
    nt = mat.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or b.get("retinted"): return
    bc = b.inputs["Base Color"]
    if not bc.is_linked: return
    src = bc.links[0].from_socket; g = NB(nt); g.x = 300
    bw = g.n("ShaderNodeRGBToBW"); g.l(src, bw.inputs[0])
    lum = g.maprange(bw.outputs[0], 0.02, 0.6, 0.0, 1.0)
    col = g.ramp(lum, [(0.0, tuple(c * gain for c in lo)), (1.0, tuple(c * gain for c in hi))])
    g.l(col, bc); b["retinted"] = 1


def _hook_frost(mat):
    """The asset prep baked a 'snow dust' mix (B = 0.78,0.80,0.84): scale its factor by scene['frost']."""
    nt = mat.node_tree; g = NB(nt)
    for n in list(nt.nodes):
        if n.type == "MIX" and getattr(n, "data_type", "") == "RGBA" and not n.get("frost_hooked"):
            v = tuple(n.inputs[7].default_value)[:3]
            if all(abs(a - b) < 0.01 for a, b in zip(v, (0.78, 0.80, 0.84))):
                fac = n.inputs[0]; src = fac.links[0].from_socket if fac.is_linked else None
                at = g.n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name="frost")
                m = g.math("MULTIPLY", src if src is not None else fac.default_value, at.outputs["Fac"])
                g.l(m, fac); n["frost_hooked"] = 1


def retint_assets():
    out = {}
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        n = m.name
        if n.startswith("fir_sapling_medium_branches_dead"):
            _luma_remap(m, _srgb("1E2412"), _srgb("3E4426"))
        elif n.startswith("fir_sapling_medium_branches"):
            _luma_remap(m, _srgb("13281A"), _srgb("2F5A2E"), gain=1.2)        # lush deep-green pines (#224424)
        elif n.startswith("fir_sapling_medium_twigs"):
            _luma_remap(m, _srgb("21140B"), _srgb("4A301C"), gain=1.2)        # warm dark-brown bark
        elif n.startswith("namaqualand_rocks"):
            _luma_remap(m, _srgb("3E2A1B"), _srgb("A47F58"), gain=1.15)       # sandstone ceiling boulders + splinters
        elif n.startswith("rock_moss_set"):
            _luma_remap(m, _srgb("23281A"), _srgb("6B6C4C"), gain=1.1)        # background mossy ridge rocks
        elif n.startswith("stone_01"):
            _luma_remap(m, _srgb("1C1E12"), _srgb("4A4F30"), gain=1.2)        # dark mossy rocks
        else:
            continue
        _hook_frost(m); out[n] = 1
    return sorted(out)


def _tuft_mesh():
    bm = bmesh.new(); r = random.Random(3)
    for k in range(7):
        a = k / 7 * 2 * math.pi + r.uniform(-0.3, 0.3); h = r.uniform(0.09, 0.17); w = 0.011
        lean = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(0.02, 0.06); side = Vector((-math.sin(a), math.cos(a), 0)) * w
        base = Vector((math.cos(a), math.sin(a), 0)) * 0.012
        vs = [bm.verts.new(base - side), bm.verts.new(base + side), bm.verts.new(base + lean + Vector((0, 0, h)))]
        bm.faces.new(vs)
    me = bpy.data.meshes.new("_tuft"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("FOREST_TuftSrc", me); return o


def _twig_mesh():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.009, radius2=0.005, depth=0.35, matrix=Matrix.Rotation(math.pi / 2, 4, "Y"))
    me = bpy.data.meshes.new("_twig"); bm.to_mesh(me); bm.free()
    return bpy.data.objects.new("FOREST_TwigSrc", me)


def forest_floor():
    """Surface strips (plateau + slope left of the cliff) near the cut, GN-scattered tufts and twigs."""
    bm = bmesh.new(); res = 0.45
    def strip(xs, ys, zf):
        V = [[bm.verts.new((x, y, zf(x, y) + 0.005)) for x in xs] for y in ys]
        for j in range(len(ys) - 1):
            for i in range(len(xs) - 1): bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
    ys = [0.05 + res * j for j in range(int(7.0 / res))]
    xp = [S.xc(0.0) + 0.9 + res * i for i in range(int((9.0 - S.xc(0.0) - 0.9) / res))]
    strip(xp, ys, lambda x, y: S.ztop(y, x))
    xt = [-9.0 + res * i for i in range(int((S.xc(0.0) - 0.9 + 9.0) / res))]
    strip(xt, ys, lambda x, y: S.tz(x, y))
    # keep the flue / chimney-cap patch clear
    def near_runoff(c):
        for (ax, ay), (bx, by) in zip(S.RUNOFF, S.RUNOFF[1:]):
            a = Vector((ax, ay)); b = Vector((bx, by)); v = Vector((c.x, c.y)); t = max(0.0, min(1.0, (v - a).dot(b - a) / max((b - a).length_squared, 1e-6)))
            if (v - (a + (b - a) * t)).length < 0.5: return True
        return False
    kill = [f for f in bm.faces if (abs(f.calc_center_median().x - S.HX) < 0.7 and f.calc_center_median().y < S.FLUE_XY.y + 0.7)
            or near_runoff(f.calc_center_median())]                     # no tufts floating over the carved runoff channel
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    o = C.obj_from_bm("FOREST_Floor", bm, "05_Foliage", None); o.visible_shadow = False
    tuft = _tuft_mesh(); twig = _twig_mesh()
    for src in (tuft, twig):                      # sources must live in the scene for Object Info; never rendered themselves
        C.coll("05_Foliage").objects.link(src); src.hide_render = True; src.visible_shadow = False
    grass = bpy.data.materials.get("M_ForestGrass")
    if grass is None:
        grass, nt, b = C.new_mat("M_ForestGrass"); g = NB(nt)
        tc = g.n("ShaderNodeTexCoord"); nz = g.n("ShaderNodeTexNoise", Scale=0.8); nz.inputs["Detail"].default_value = 2
        g.l(tc.outputs["Generated"], nz.inputs["Vector"])
        g.l(g.ramp(nz.outputs[0], [(0.3, _srgb("3F4B22")), (0.7, _srgb("586631"))]), b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.8
        at = g.n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name="frost")
        g.l(g.mix(at.outputs["Fac"], b.inputs["Base Color"].links[0].from_socket, (0.6, 0.64, 0.68)), b.inputs["Base Color"])
        grass.use_backface_culling = False
    bark = C.flat_mat("M_ForestTwig", tuple(c * 1.3 for c in _srgb("3A2618")), rough=0.85)
    tuft.data.materials.append(grass); twig.data.materials.append(bark)
    ng = bpy.data.node_groups.new("GN_ForestFloor", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L_ = ng.nodes, ng.links.new
    gi = N_.new("NodeGroupInput"); go = N_.new("NodeGroupOutput"); jn = N_.new("GeometryNodeJoinGeometry")
    for src, dens, smin, smax, seed, lie in ((tuft, 16.0, 0.7, 1.5, 11, False), (twig, 1.2, 0.6, 1.4, 5, True)):
        dp = N_.new("GeometryNodeDistributePointsOnFaces"); dp.inputs["Density"].default_value = dens; dp.inputs["Seed"].default_value = seed
        L_(gi.outputs[0], dp.inputs["Mesh"])
        oi = N_.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = src
        ip = N_.new("GeometryNodeInstanceOnPoints"); L_(dp.outputs["Points"], ip.inputs["Points"]); L_(oi.outputs["Geometry"], ip.inputs["Instance"])
        rs = N_.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; rs.inputs["Seed"].default_value = seed + 1
        next(x for x in rs.inputs if x.name == "Min" and x.type == "VALUE").default_value = smin
        next(x for x in rs.inputs if x.name == "Max" and x.type == "VALUE").default_value = smax
        L_(next(x for x in rs.outputs if x.type == "VALUE"), ip.inputs["Scale"])
        rr = N_.new("FunctionNodeRandomValue"); rr.data_type = "FLOAT_VECTOR"; rr.inputs["Seed"].default_value = seed + 2
        next(x for x in rr.inputs if x.name == "Min" and x.type == "VECTOR").default_value = (0, 0, 0)
        next(x for x in rr.inputs if x.name == "Max" and x.type == "VECTOR").default_value = (0.25 if not lie else 0.1, 0.25 if not lie else 0.1, 6.28)
        L_(next(x for x in rr.outputs if x.type == "VECTOR"), ip.inputs["Rotation"])
        L_(ip.outputs[0], jn.inputs[0])
    L_(jn.outputs[0], go.inputs[0])
    md = o.modifiers.new("forest", "NODES"); md.node_group = ng
    return o
