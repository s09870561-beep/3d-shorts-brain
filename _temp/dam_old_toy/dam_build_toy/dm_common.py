"""Shared helpers for the dam build (headless, bpy.data only). Adapted from cave_build/cv_common.py."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, noise

ROOT = "D:/3d shorts"
DAM = os.path.join(ROOT, "dam")
KENNEY = os.path.join(ROOT, "assets", "kenney")
COLLS = ["01_Terrain", "02_Cutters", "03_Build", "04_Props", "05_Foliage", "06_Lights", "07_FX_Overlays", "08_Asset_Anchors"]

# ----------------------------------------------------------------- scene / collections
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


def link(obj, cname):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll(cname).objects.link(obj)
    return obj


def wipe_collection(name):
    c = bpy.data.collections.get(name)
    if not c:
        return
    for o in list(c.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)


def obj_from_bm(name, bm, cname, mat=None, smooth=False):
    me = bpy.data.meshes.get(name)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name)
    if mat is not None:
        me.materials.append(mat)
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, me)
    coll(cname).objects.link(ob)
    return ob


def empty(name, cname, loc=(0, 0, 0), kind="PLAIN_AXES", size=0.3):
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = kind; e.empty_display_size = size; e.location = loc
    coll(cname).objects.link(e)
    return e


# ----------------------------------------------------------------- geometry
def box_bm(bm, x0, x1, y0, y1, z0, z1, matrix=None):
    vs = [bm.verts.new(Vector(p)) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    if matrix is not None:
        for v in vs: v.co = matrix @ v.co
    F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return [bm.faces.new([vs[i] for i in f]) for f in F]


def hide(ob, render=True):
    ob.hide_set(True); ob.hide_render = render


# ----------------------------------------------------------------- materials
def img(path, noncolor=True):
    name = os.path.basename(path)
    im = bpy.data.images.get(name) or bpy.data.images.load(path, check_existing=True)
    if noncolor: im.colorspace_settings.name = "Non-Color"
    return im


def tex_path(tid, kind):
    d = os.path.join(ROOT, "assets", "polyhaven", tid)
    for f in sorted(os.listdir(d)):
        if f"_{kind}_" in f: return os.path.join(d, f)
    raise FileNotFoundError(f"{tid} {kind}")


def new_mat(name):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m, nt, bsdf


class NB:
    """Tiny node-builder."""
    def __init__(self, nt): self.nt = nt; self.x = -1400
    def n(self, t, **kw):
        nd = self.nt.nodes.new(t); nd.location = (self.x, 0); self.x += 40
        for k, v in kw.items():
            if k in nd.bl_rna.properties: setattr(nd, k, v)
            else: nd.inputs[k].default_value = v
        return nd
    def l(self, a, b): self.nt.links.new(a, b); return b
    def math(self, op, a, b=None, clamp=False):
        m = self.n("ShaderNodeMath", operation=op); m.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: self.l(v, m.inputs[i])
        return m.outputs[0]
    def mix(self, fac, a, b, blend="MIX"):
        m = self.n("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for sock, v in ((m.inputs[0], fac), (m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, (int, float)): sock.default_value = v
            elif isinstance(v, tuple): sock.default_value = v if len(v) == 4 else (*v, 1)
            else: self.l(v, sock)
        return m.outputs[2]
    def mixf(self, fac, a, b):
        m = self.n("ShaderNodeMix", data_type="FLOAT")
        for sock, v in ((m.inputs[0], fac), (m.inputs[2], a), (m.inputs[3], b)):
            if isinstance(v, (int, float)): sock.default_value = v
            else: self.l(v, sock)
        return m.outputs[0]
    def ramp(self, fac, stops, interp="LINEAR"):
        r = self.n("ShaderNodeValToRGB"); cr = r.color_ramp; cr.interpolation = interp
        while len(cr.elements) > 1: cr.elements.remove(cr.elements[-1])
        cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
        for p, c in stops[1:]:
            e = cr.elements.new(p); e.color = (*c, 1)
        self.l(fac, r.inputs[0]); return r.outputs[0]
    def maprange(self, v, a, b, c, d, clamp=True):
        m = self.n("ShaderNodeMapRange"); m.clamp = clamp
        self.l(v, m.inputs[0]); m.inputs[1].default_value, m.inputs[2].default_value = a, b
        m.inputs[3].default_value, m.inputs[4].default_value = c, d
        return m.outputs[0]
    def tex(self, path, vec, noncolor=True, blend=0.25):
        t = self.n("ShaderNodeTexImage"); t.image = img(path, noncolor); t.projection = "BOX"; t.projection_blend = blend
        self.l(vec, t.inputs[0]); return t
    def normal_map(self, col, strength=1.0):
        nm = self.n("ShaderNodeNormalMap"); nm.inputs[0].default_value = strength
        self.l(col, nm.inputs[1]); return nm.outputs[0]


def simple_tex_mat(name, tid, scale=1.0, tint=None, rough=(0.55, 0.92), nstr=1.0, diffuse=True, obj=None):
    """Box-projected PBR material from a Poly Haven texture set (Object coords)."""
    m, nt, b = new_mat(name); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord")
    if obj is not None: tc.object = obj
    mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    g.l(tc.outputs["Object"], mp.inputs[0]); vec = mp.outputs[0]
    if diffuse:
        col = g.tex(tex_path(tid, "diff"), vec, noncolor=False).outputs[0]
        if tint is not None: col = g.mix(1.0, col, tint, "MULTIPLY")
        g.l(col, b.inputs["Base Color"])
    elif tint is not None:
        b.inputs["Base Color"].default_value = (*tint, 1)
    try:
        r = g.tex(tex_path(tid, "rough"), vec).outputs[0]
        g.l(g.maprange(r, 0, 1, rough[0], rough[1]), b.inputs["Roughness"])
    except FileNotFoundError:
        b.inputs["Roughness"].default_value = sum(rough) / 2
    try:
        g.l(g.normal_map(g.tex(tex_path(tid, "nor_gl"), vec).outputs[0], nstr), b.inputs["Normal"])
    except FileNotFoundError:
        pass
    return m


def flat_mat(name, col, rough=0.7, metal=0.0, emit=None, estr=0.0, alpha=1.0):
    m, nt, b = new_mat(name)
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def kelvin(t):
    """Approximate blackbody -> linear RGB (normalised)."""
    t = t / 100.0
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    c = [max(0, min(255, x)) / 255 for x in (r, g, b)]
    c = [x ** 2.2 for x in c]; mx = max(c)
    return tuple(x / mx for x in c)
