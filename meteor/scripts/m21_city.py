# Meteor reel - real Soviet panel blocks replace the CITY_Block boxes.
# Model: "LowPoly Panelka psX" by Ferya1L (Sketchfab, CC BY-SA 4.0) - credit in the post.
# Each old block (length L, height H, axis angle) becomes n = round(L/60) tiled panelkas, height scaled to H.
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
D = bpy.data
random.seed(2013)

# ---------- source collection (excluded) ----------
SRC = D.collections.get('_CITY_SRC') or D.collections.new('_CITY_SRC')
if SRC.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(SRC)
parts = [D.objects[n] for n in ('Panelka_PanelkaMat_0', 'Pipes_PanelkaMat_0', 'Vsor_PanelkaMat_0') if n in D.objects]
for o in parts:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for c in list(o.users_collection): c.objects.unlink(o)
    SRC.objects.link(o)
# drop the import scaffolding + the unused 9-storey facade model
for rn in ('Sketchfab_model', 'Sketchfab_model.001'):
    r = D.objects.get(rn)
    if r:
        for o in [r] + list(r.children_recursive):
            if o not in parts: D.objects.remove(o, do_unlink=True)
bpy.context.view_layer.layer_collection.children[SRC.name].exclude = True

# ---------- material cleanup + distance haze ----------
m = D.materials['PanelkaMat']; nt = m.node_tree; N, L = nt.nodes, nt.links
if not N.get('CITY_HAZE'):
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Emission Strength'].default_value = 0.0
    if bs.inputs['Roughness'].is_linked:
        src = bs.inputs['Roughness'].links[0].from_socket
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 0.92
        L.new(src, mr.inputs['Value']); L.new(mr.outputs[0], bs.inputs['Roughness'])
    else:
        bs.inputs['Roughness'].default_value = 0.8
    bs.inputs['Metallic'].default_value = 0.0
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    cd = N.new('ShaderNodeCameraData')
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = -1100.0
    L.new(cd.outputs['View Distance'], dv.inputs[0])
    ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; L.new(dv.outputs[0], ex.inputs[0])
    fac = N.new('ShaderNodeMath'); fac.operation = 'SUBTRACT'; fac.inputs[0].default_value = 0.92; fac.use_clamp = True
    L.new(ex.outputs[0], fac.inputs[1])
    hz = N.new('ShaderNodeEmission'); hz.name = 'CITY_HAZE'; hz.inputs['Color'].default_value = (0.66, 0.70, 0.76, 1)
    hz.inputs['Strength'].default_value = 1.0
    mx = N.new('ShaderNodeMixShader')
    L.new(fac.outputs[0], mx.inputs[0]); L.new(bs.outputs[0], mx.inputs[1]); L.new(hz.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])

# ---------- one collection instance per tile ----------
CITY = D.collections.get('CITY_Panelka') or D.collections.new('CITY_Panelka')
if CITY.name not in D.collections['01_Terrain'].children: D.collections['01_Terrain'].children.link(CITY)
for o in list(CITY.objects): D.objects.remove(o, do_unlink=True)
LEN = 60.0; BODY_H = 24.0
blocks = [o for o in D.objects if o.name.startswith('CITY_Block') and o.type == 'MESH']
count = 0
for b in blocks:
    co = np.array([b.matrix_world @ v.co for v in b.data.vertices])
    xy = co[:, :2]; c = xy.mean(0)
    u, s, vt = np.linalg.svd(xy - c, full_matrices=False)
    ax = vt[0]; ang = math.atan2(ax[1], ax[0])
    proj = (xy - c) @ ax; Lb = proj.max() - proj.min()
    H = co[:, 2].max() - co[:, 2].min(); z0 = co[:, 2].min()
    n = max(1, round(Lb / LEN)); sx = Lb / (n * LEN)
    sz = max(0.62, min(1.15, H / BODY_H)) * random.uniform(0.95, 1.05)
    # the entrance side (model -Y) toward the school (-Y world)
    if math.cos(ang) < 0: ang += math.pi
    for i in range(n):
        off = (i + 0.5 - n / 2) * LEN * sx
        p = Vector((c[0] + math.cos(ang) * off, c[1] + math.sin(ang) * off, z0))
        e = D.objects.new(f'CITY_P{count:03d}', None); CITY.objects.link(e)
        e.instance_type = 'COLLECTION'; e.instance_collection = SRC
        e.location = p; e.rotation_euler = (0, 0, ang); e.scale = (sx, 1.0, sz)
        count += 1
    b.hide_render = True; b.hide_viewport = True
print('city ok', count, 'tiles from', len(blocks), 'blocks')
