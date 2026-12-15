# Meteor reel - age pass: 40-year-old Soviet school window paint (brush strokes, chips to wood, corner grime),
# stained ceiling, radiator yellowing + drips, brass window latches. World-space procedural, EEVEE-safe.
import bpy, math
from mathutils import Vector
D = bpy.data

def wear(name, paint, under, grime, chip=0.60, chip_low=None, rough=(0.45, 0.80), stroke=(6, 6, 45), ao=0.06, ao_fac=0.55, stain=0.0):
    """paint tone noise -> grime in cavities (AO) -> chips showing the under layer -> roughness + bump follow"""
    m = D.materials[name]; nt = m.node_tree; nt.nodes.clear(); L = nt.links
    def n(t, **k):
        x = nt.nodes.new(t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def rng(src, a, b, c=0.0, d=1.0):
        r = n('ShaderNodeMapRange'); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b
        r.inputs['To Min'].default_value = c; r.inputs['To Max'].default_value = d; L.new(src, r.inputs['Value']); return r.outputs[0]
    def mix(f, a, b, blend='MIX'):
        x = n('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        for key, v in (('Factor', f), ('A', a), ('B', b)):
            if isinstance(v, (int, float)): x.inputs[key].default_value = v
            elif isinstance(v, tuple): x.inputs[key].default_value = v + (1,)
            else: L.new(v, x.inputs[key])
        return x.outputs['Result']
    def mul(a, b, op='MULTIPLY'):
        x = n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x.outputs[0]
    out = n('ShaderNodeOutputMaterial'); bs = n('ShaderNodeBsdfPrincipled'); L.new(bs.outputs[0], out.inputs[0])
    geo = n('ShaderNodeNewGeometry'); P = geo.outputs['Position']
    def noise(scale, detail=5, stretch=None, dist=0.0):
        t = n('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
        t.inputs['Distortion'].default_value = dist
        if stretch:
            mp = n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(P, mp.inputs[0]); L.new(mp.outputs[0], t.inputs['Vector'])
        else: L.new(P, t.inputs['Vector'])
        return t.outputs['Fac']
    tone = rng(noise(2.2, 4), 0.3, 0.7, 0.88, 1.03)
    cr = n('ShaderNodeCombineColor'); [L.new(tone, cr.inputs[i]) for i in range(3)]
    col = mix(1.0, paint, cr.outputs[0], 'MULTIPLY')
    # yellow-brown water stains
    if stain: col = mix(mul(rng(noise(0.9, 6, dist=1.2), 0.56, 0.66), stain), col, (0.46, 0.37, 0.24))
    # grime where surfaces meet
    aon = n('ShaderNodeAmbientOcclusion'); aon.inputs['Distance'].default_value = ao
    g = mul(rng(aon.outputs['AO'], 0.35, 0.95, 1.0, 0.0), rng(noise(14, 4), 0.25, 0.65, 0.4, 1.0))
    col = mix(mul(g, ao_fac), col, grime)
    # chips: small flakes that gather on exposed (convex) edges and low down where water sits. The inside-AO
    # term finds convex edges in EEVEE. Old cream paint shows first, bare wood/metal only in the chip centre.
    ea = n('ShaderNodeAmbientOcclusion', inside=True); ea.inputs['Distance'].default_value = 0.012
    edge = rng(ea.outputs['AO'], 0.45, 0.95, 1.0, 0.0)
    f = noise(48, 8, dist=0.8)
    f = mul(f, mul(edge, 0.10), 'ADD')
    f = mul(f, mul(rng(noise(2.6, 2), 0.45, 0.70), 0.07), 'ADD')
    if chip_low:
        sep = n('ShaderNodeSeparateXYZ'); L.new(P, sep.inputs[0])
        f = mul(f, rng(sep.outputs['Z'], chip_low[0], chip_low[1], 0.05, 0.0), 'ADD')
    ch = rng(f, chip, chip + 0.012)
    old = tuple(0.55 * p_ + 0.45 * u_ for p_, u_ in zip(paint, under))
    col = mix(ch, col, old)
    col = mix(rng(f, chip + 0.030, chip + 0.042), col, under)
    L.new(col, bs.inputs['Base Color'])
    r = rng(noise(8, 4), 0.3, 0.7, *rough); rr = n('ShaderNodeMix', data_type='FLOAT')
    L.new(ch, rr.inputs['Factor']); L.new(r, rr.inputs['A']); rr.inputs['B'].default_value = 0.88
    L.new(rr.outputs[0], bs.inputs['Roughness'])
    b1 = n('ShaderNodeBump'); b1.inputs['Strength'].default_value = 0.18; b1.inputs['Distance'].default_value = 0.002
    L.new(noise(9, 3, stroke), b1.inputs['Height'])
    b2 = n('ShaderNodeBump', invert=True); b2.inputs['Strength'].default_value = 0.6; b2.inputs['Distance'].default_value = 0.0015
    L.new(ch, b2.inputs['Height']); L.new(b1.outputs[0], b2.inputs['Normal']); L.new(b2.outputs[0], bs.inputs['Normal'])

wear('M_WindowFrame', (0.70, 0.68, 0.62), (0.27, 0.18, 0.11), (0.16, 0.13, 0.10), chip=0.685, chip_low=(0.92, 1.12))
wear('M_Ceiling', (0.72, 0.71, 0.68), (0.50, 0.47, 0.42), (0.34, 0.31, 0.27), chip=0.80, rough=(0.80, 0.92),
     stroke=(12, 12, 12), ao=0.5, ao_fac=0.45, stain=0.45)
rad = sorted({m.name for o in D.objects if o.name.startswith('RAD_') and o.type == 'MESH' for m in o.data.materials if m and m.name != 'M_WindowFrame'})
print('radiator mats', rad)
for r_ in rad:
    wear(r_, (0.68, 0.66, 0.59), (0.24, 0.11, 0.06), (0.17, 0.13, 0.09), chip=0.685, chip_low=(0.10, 0.35), ao=0.05)

# latches: small turned-brass espagnolette handle on every inner meeting stile
for o in [o for o in D.objects if o.name.startswith('WIN_Latch')]: D.objects.remove(o, do_unlink=True)
bm_ = D.materials.get('M_Brass') or D.materials.new('M_Brass'); bm_.use_nodes = True
b = next(n for n in bm_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value = (0.42, 0.29, 0.12, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.55
inner = [o for o in D.objects if o.name.startswith('WIN_W0in') and o.type == 'MESH']
ymin = min((o.matrix_world @ Vector(c)).y for o in inner for c in o.bound_box)
col_ = inner[0].users_collection[0]
def box(nm, c, s):
    x, y, z = s; v = [(a * x / 2, e * y / 2, f * z / 2) for a in (-1, 1) for e in (-1, 1) for f in (-1, 1)]
    me = D.meshes.new(nm); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(bm_); o = D.objects.new(nm, me); o.location = c; col_.objects.link(o)
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = 0.004; bv.segments = 3; return o
for i, cx in enumerate((-2.35, 0.0, 2.35)):
    for j, z in enumerate((1.30, 1.95)):
        box(f'WIN_Latch{i}{j}_P', (cx + 0.02, ymin - 0.003, z), (0.028, 0.008, 0.085))
        box(f'WIN_Latch{i}{j}_H', (cx + 0.02, ymin - 0.022, z - 0.035), (0.016, 0.016, 0.085))
print('wear ok, inner frame y', round(ymin, 3))
