# World W_VEST: street HDRI / garden HDRI / lab gradient, switched by scene props garden, lab (Attribute VIEW_LAYER).
# Sun lamp SUN = key; HDRI suns clamped (MINIMUM) so EEVEE does not extract a second sun.
import bpy, math
from mathutils import Vector as V
D = bpy.data; S = bpy.context.scene
for k, v in (("garden", 0.0), ("lab", 0.0), ("wstr", 1.0)):
    if k not in S: S[k] = v
w = D.worlds.get("W_VEST") or D.worlds.new("W_VEST"); w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
N, L = nt.nodes.new, nt.links.new
def attr(name):
    a = N("ShaderNodeAttribute"); a.attribute_type = "VIEW_LAYER"; a.attribute_name = name; return a.outputs["Fac"]
tc = N("ShaderNodeTexCoord")
def env(img, rotz_deg, clamp):
    mp = N("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rotz_deg)); L(tc.outputs["Generated"], mp.inputs["Vector"])
    t = N("ShaderNodeTexEnvironment"); t.image = D.images[img]; L(mp.outputs[0], t.inputs["Vector"])
    mn = N("ShaderNodeVectorMath"); mn.operation = "MINIMUM"; mn.inputs[1].default_value = (clamp, clamp, clamp); L(t.outputs["Color"], mn.inputs[0])
    return mn.outputs[0], mp
def mix(a, b, fac):
    m = N("ShaderNodeMix"); m.data_type = "RGBA"; cs = [s for s in m.inputs if s.type == "RGBA"]
    L(a, cs[0]); L(b, cs[1]); L(fac, m.inputs[0]); return next(o for o in m.outputs if o.type == "RGBA")
st, mps = env("urban_street_04_4k", 198.5, 3.0); mps.name = "MAP_STREET"
gd, mpg = env("suburban_garden_4k", 160.0, 3.0); mpg.name = "MAP_GARDEN"
# lab: soft studio gradient (cool grey top, warm floor bounce)
sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
cr = N("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[0].color = (.30, .28, .26, 1)
cr.color_ramp.elements[1].position = .75; cr.color_ramp.elements[1].color = (.55, .60, .66, 1)
mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; mr.inputs[2].default_value = 1; L(sp.outputs["Z"], mr.inputs[0]); L(mr.outputs[0], cr.inputs[0])
c = mix(st, gd, attr("garden")); c = mix(c, cr.outputs["Color"], attr("lab"))
bg = N("ShaderNodeBackground"); L(c, bg.inputs["Color"])
ms = N("ShaderNodeMath"); ms.operation = "MULTIPLY"; ms.inputs[1].default_value = .55; L(attr("wstr"), ms.inputs[0]); L(ms.outputs[0], bg.inputs["Strength"])
out = N("ShaderNodeOutputWorld"); L(bg.outputs[0], out.inputs["Surface"])
S.world = w
try: w.sun_threshold = 1e6
except Exception: pass
for n in ("PolyHaven suburban_garden", "PolyHaven urban_street_04", "World"):
    if n in D.worlds and D.worlds[n].users == 0: D.worlds.remove(D.worlds[n])

# sun: street key from camera-left/front, 34 deg up (matches the rotated HDRI sun)
sun = D.objects.get("SUN")
if sun is None:
    ld = D.lights.new("SUN", "SUN"); sun = D.objects.new("SUN", ld); D.collections["07_Lights"].objects.link(sun)
sun.data.energy = 4.2; sun.data.angle = math.radians(.6); sun.data.color = (1, .96, .9)
d = V((.5, -.7, 0)).normalized(); el = math.radians(31)
sun.rotation_mode = "QUATERNION"; sun.rotation_quaternion = V((d.x * math.cos(el), d.y * math.cos(el), math.sin(el))).to_track_quat("Z", "Y")
try: sun.data.shadow_maximum_resolution = .0005
except Exception: pass
print("WORLD OK")
