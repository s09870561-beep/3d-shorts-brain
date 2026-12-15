"""World: Poly Haven HDRI lights the scene, camera sees a clean stylised gradient sky. Key sun + fill."""
import bpy, math
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data; sc = bpy.context.scene
w = sc.world; t = w.node_tree; N = t.nodes; L = t.links
env = next(n for n in N if n.type == 'TEX_ENVIRONMENT')
out = next(n for n in N if n.type == 'OUTPUT_WORLD')
for n in [n for n in N if n.name.startswith("W_")]: N.remove(n)
def nd(tp, name, x, y):
    n = N.new(tp); n.name = "W_" + name; n.location = (x, y); return n
bg_light = nd('ShaderNodeBackground', "light", 200, 300); bg_light.inputs[1].default_value = 0.9
L.new(env.outputs[0], bg_light.inputs[0])
tc = nd('ShaderNodeTexCoord', "tc", -600, -100)
sep = nd('ShaderNodeSeparateXYZ', "sep", -400, -100); L.new(tc.outputs['Window'], sep.inputs[0])
ramp = nd('ShaderNodeValToRGB', "ramp", -200, -100)
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*hexcol("#DCEBF5"), 1)
ramp.color_ramp.elements[1].position = 0.85; ramp.color_ramp.elements[1].color = (*hexcol("#6FA8DC"), 1)
L.new(sep.outputs['Y'], ramp.inputs[0])
bg_cam = nd('ShaderNodeBackground', "cam", 200, 0); bg_cam.inputs[1].default_value = 1.0
L.new(ramp.outputs[0], bg_cam.inputs[0])
lp = nd('ShaderNodeLightPath', "lp", 200, 600)
mix = nd('ShaderNodeMixShader', "mix", 450, 200)
L.new(lp.outputs['Is Camera Ray'], mix.inputs[0]); L.new(bg_light.outputs[0], mix.inputs[1]); L.new(bg_cam.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], out.inputs[0])
# lights
LC = coll("Lights")
tmp = D.objects.get("TMP_Sun")
if tmp: D.objects.remove(tmp, do_unlink=True)
def light(name, kind, energy, col, rot=None, loc=None, size=None):
    o = D.objects.get(name)
    if not o:
        o = D.objects.new(name, D.lights.new(name, kind)); LC.objects.link(o)
    o.data.energy = energy; o.data.color = col
    if rot: o.rotation_euler = [math.radians(a) for a in rot]
    if loc: o.location = loc
    if size is not None:
        if kind == 'SUN': o.data.angle = math.radians(size)
        elif kind == 'AREA': o.data.size = size
    return o
light("Sun_Key", 'SUN', 4.0, (1.0, 0.95, 0.88), rot=(52, 0, -28), size=1.5)
print("world + sun set")
