# Meteor reel - kid (Sketchfab "Crying child rig", CC-BY 1266shin) look-dev + per-copy variation.
import bpy

def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

M = bpy.data.materials
skin = bsdf(M['mat8mat'])
skin.inputs['Roughness'].default_value = 0.5
skin.inputs['Subsurface Weight'].default_value = 0.18
skin.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.25)
skin.inputs['Subsurface Scale'].default_value = 0.012
for n, r, col in (('mat5mat', 0.12, (0.78, 0.77, 0.75)), ('mat4mat', 0.25, None), ('mat11mat', 0.08, None), ('mat10mat', 0.3, None)):
    b = bsdf(M[n]); b.inputs['Roughness'].default_value = r
    if col: b.inputs['Base Color'].default_value = (*col, 1)

def vary(matname, hue_amt, val_lo, val_hi, sat=1.0):
    m = M[matname]; nt = m.node_tree; b = bsdf(m)
    if any(n.name == 'KID_VARY' for n in nt.nodes): return
    src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
    oi = nt.nodes.new('ShaderNodeObjectInfo'); oi.location = (b.location.x - 700, b.location.y + 300)
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.name = 'KID_VARY'; hs.location = (b.location.x - 250, b.location.y + 200)
    hue = nt.nodes.new('ShaderNodeMapRange'); hue.location = (b.location.x - 500, b.location.y + 400)
    hue.inputs['To Min'].default_value = 0.5 - hue_amt; hue.inputs['To Max'].default_value = 0.5 + hue_amt
    nt.links.new(oi.outputs['Random'], hue.inputs['Value'])
    val = nt.nodes.new('ShaderNodeMapRange'); val.location = (b.location.x - 500, b.location.y + 150)
    val.inputs['To Min'].default_value = val_lo; val.inputs['To Max'].default_value = val_hi
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; fr.location = (b.location.x - 650, b.location.y + 100)
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 7.31
    mu.location = (b.location.x - 800, b.location.y + 100)
    nt.links.new(oi.outputs['Random'], mu.inputs[0]); nt.links.new(mu.outputs[0], fr.inputs[0])
    nt.links.new(fr.outputs[0], val.inputs['Value'])
    nt.links.new(hue.outputs['Result'], hs.inputs['Hue']); nt.links.new(val.outputs['Result'], hs.inputs['Value'])
    hs.inputs['Saturation'].default_value = sat
    if src: nt.links.new(src, hs.inputs['Color'])
    else: hs.inputs['Color'].default_value = b.inputs['Base Color'].default_value
    nt.links.new(hs.outputs['Color'], b.inputs['Base Color'])

vary('mat0mat', 0.03, 0.55, 1.6)     # hair: dark brown .. dark blond
vary('mat1mat', 0.45, 0.8, 1.5)      # shirt: any colour
vary('mat6mat', 0.06, 0.6, 1.2)      # trousers
vary('mat9mat', 0.04, 0.85, 1.1)
print('kid lookdev ok')
