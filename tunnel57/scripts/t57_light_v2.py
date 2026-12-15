exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math
sc = bpy.context.scene
O = bpy.data.objects
w = sc.world; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); L = t.links
day = bpy.data.images["sunflowers_puresky_2k"] if "sunflowers_puresky_2k" in bpy.data.images else next(i for i in bpy.data.images if i.name.startswith("sunflowers"))
dusk = bpy.data.images["qwantani_dusk_1_puresky_2k"]
tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(200)
L.new(tc.outputs['Generated'], mp.inputs['Vector'])
e1 = t.nodes.new('ShaderNodeTexEnvironment'); e1.image = day; L.new(mp.outputs[0], e1.inputs[0])
e2 = t.nodes.new('ShaderNodeTexEnvironment'); e2.image = dusk; L.new(mp.outputs[0], e2.inputs[0])
night_tint = t.nodes.new('ShaderNodeMix'); night_tint.data_type = 'RGBA'; night_tint.blend_type = 'MULTIPLY'
night_tint.inputs[7].default_value = (0.35, 0.45, 0.85, 1); L.new(e2.outputs[0], night_tint.inputs[6])
mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = "DayNight"
L.new(e1.outputs[0], mx.inputs[6]); L.new(night_tint.outputs[2], mx.inputs[7])
bg = t.nodes.new('ShaderNodeBackground'); bg.name = "BG"; L.new(mx.outputs[2], bg.inputs[0])
out = t.nodes.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0], out.inputs[0])

def W(f, fac, nt, strength):
    mx.inputs[0].default_value = fac; mx.inputs[0].keyframe_insert("default_value", frame=f)
    night_tint.inputs[0].default_value = nt; night_tint.inputs[0].keyframe_insert("default_value", frame=f)
    bg.inputs['Strength'].default_value = strength; bg.inputs['Strength'].keyframe_insert("default_value", frame=f)

sun = O["KeySun"]; sun.animation_data_clear(); sun.data.animation_data_clear()
def S(f, energy, col, pitch, yaw):
    sun.data.energy = energy; sun.data.keyframe_insert("energy", frame=f)
    sun.data.color = col; sun.data.keyframe_insert("color", frame=f)
    sun.rotation_euler = (math.radians(pitch), 0, math.radians(yaw)); sun.keyframe_insert("rotation_euler", frame=f)
sun.data.angle = math.radians(2.0)
DAY = (1.0, 0.94, 0.84); GOLD = (1.0, 0.72, 0.42); MOON = (0.62, 0.74, 1.0)
# day for the opening and the dig
W(1, 0.0, 0.0, 1.1); S(1, 4.2, DAY, 48, -28)
W(C("months", -0.2), 0.0, 0.0, 1.1); S(C("months", -0.2), 4.2, DAY, 48, -28)
# time-lapse: day <-> night x3
f0, f1 = C("months"), C("east", -0.7); n = 3
for i in range(n):
    a = int(f0 + (f1 - f0) * i / n); b = int(a + (f1 - f0) / (2 * n))
    W(a, 1.0, 1.0, 0.35); S(a, 0.6, MOON, 35, -60 + i * 120)
    W(b, 0.0, 0.0, 1.2); S(b, 4.5, DAY, 50, i * 120)
# golden hour at the breakthrough
W(f1, 0.55, 0.0, 0.9); S(f1, 3.0, GOLD, 18, 40)
W(C("night", -0.7), 0.55, 0.0, 0.9); S(C("night", -0.7), 3.0, GOLD, 18, 40)
# moonlit night (readable, cinematic blue)
W(C("night"), 1.0, 1.0, 0.45); S(C("night"), 1.4, MOON, 58, -20)
W(F(54), 1.0, 1.0, 0.45); S(F(54), 1.4, MOON, 58, -20)
for idb in (w.node_tree, sun, sun.data):
    for fc in fcurves(idb):
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'
# rim + cutaway fill
rim = O["WarmRim"]; rim.data.animation_data_clear()
fill = O["CutFill"]; fill.data.animation_data_clear()
for f, er, ef in ((1, 0.8, 700), (C("night", -0.7), 0.8, 700), (C("night"), 0.25, 1400), (F(54), 0.25, 1400)):
    rim.data.energy = er; rim.data.keyframe_insert("energy", frame=f)
    fill.data.energy = ef; fill.data.keyframe_insert("energy", frame=f)
fill.data.color = (1.0, 0.86, 0.72)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
# brighter, cleaner daytime facades like the reference
for n, c in (("PlasterWest", (0.86, 0.80, 0.70)), ("PlasterEast", (0.72, 0.70, 0.66)), ("PlasterEast2", (0.80, 0.70, 0.58))):
    mxn = next(x for x in bpy.data.materials[n].node_tree.nodes if x.type == 'MIX')
    mxn.inputs[6].default_value = (*[v * 0.95 for v in c], 1); mxn.inputs[7].default_value = (*c, 1)
bpy.ops.wm.save_mainfile()
print("light v2 ok")
