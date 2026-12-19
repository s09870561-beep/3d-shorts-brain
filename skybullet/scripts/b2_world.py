# Sky-bullet world: HDRI upper sky only (our own city fills the ground), haze below the horizon,
# night mix for the Puerto Rico beat (scene prop "night", 0..1), camera-ray saturation lift.
import bpy, math
D = bpy.data; sc = bpy.context.scene
W = sc.world; nt = W.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
img = D.images.get("homecoming_center_rooftop_4k.hdr") or next(i for i in D.images if i.name.startswith("homecoming"))
if "night" not in sc: sc["night"] = 0.0
tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(164))
env = N("ShaderNodeTexEnvironment"); env.image = img; L(tc.outputs["Generated"], mp.inputs[0]); L(mp.outputs[0], env.inputs[0])
cl = N("ShaderNodeVectorMath"); cl.operation = "MINIMUM"; cl.inputs[1].default_value = (3.2, 3.2, 3.4); L(env.outputs["Color"], cl.inputs[0])
# horizon: below z = 0.02 -> haze; sky colour graded toward haze near the horizon
sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -.01; mr.inputs[2].default_value = .10; L(sp.outputs[2], mr.inputs[0])
def mix(a, b, f, name=""):
    m = N("ShaderNodeMix"); m.data_type = "RGBA"; cs = [s for s in m.inputs if s.type == "RGBA"]
    for s, v in ((cs[0], a), (cs[1], b), (m.inputs[0], f)):
        if hasattr(v, "links"): L(v, s)
        elif isinstance(v, (int, float)): s.default_value = v
        else: s.default_value = v
    return next(o for o in m.outputs if o.type == "RGBA")
haze = (.50, .58, .68, 1)
day = mix(haze, cl.outputs[0], mr.outputs[0])
# night: deep blue gradient + sparse stars, warm city glow at the horizon
mrn = N("ShaderNodeMapRange"); mrn.inputs[1].default_value = -.02; mrn.inputs[2].default_value = .45; L(sp.outputs[2], mrn.inputs[0])
nsky = mix((.10, .07, .09, 1), (.012, .02, .055, 1), mrn.outputs[0])
vo = N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260; L(tc.outputs["Generated"], vo.inputs["Vector"])
lt = N("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .045; L(vo.outputs["Distance"], lt.inputs[0])
up = N("ShaderNodeMath"); up.operation = "GREATER_THAN"; up.inputs[1].default_value = .12; L(sp.outputs[2], up.inputs[0])
st = N("ShaderNodeMath"); st.operation = "MULTIPLY"; L(lt.outputs[0], st.inputs[0]); L(up.outputs[0], st.inputs[1])
st2 = N("ShaderNodeMath"); st2.operation = "MULTIPLY"; st2.inputs[1].default_value = .8; L(st.outputs[0], st2.inputs[0])
nsky = mix(nsky, (1, .95, .85, 1), st2.outputs[0])
# Miami 1919: clean gradient sky (the HDRI horizon has a modern skyline), scene prop "miami"
if "miami" not in sc: sc["miami"] = 0.0
mrm = N("ShaderNodeMapRange"); mrm.inputs[1].default_value = -.01; mrm.inputs[2].default_value = .42; L(sp.outputs[2], mrm.inputs[0])
pw = N("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = .6; L(mrm.outputs[0], pw.inputs[0])
msky = mix((.60, .68, .76, 1), (.16, .36, .72, 1), pw.outputs[0])
ma = N("ShaderNodeAttribute"); ma.attribute_type = "VIEW_LAYER"; ma.attribute_name = "miami"
day = mix(day, msky, ma.outputs["Fac"])
at = N("ShaderNodeAttribute"); at.attribute_type = "VIEW_LAYER"; at.attribute_name = "night"
col = mix(day, nsky, at.outputs["Fac"])
# camera rays: saturation lift (AgX greys skies)
hs = N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.35; hs.inputs["Value"].default_value = 1.12; L(col, hs.inputs["Color"])
lp = N("ShaderNodeLightPath"); camc = mix(col, hs.outputs["Color"], lp.outputs["Is Camera Ray"])
# strength: day .75, night .25
sm = N("ShaderNodeMapRange"); sm.inputs[3].default_value = .75; sm.inputs[4].default_value = .25; L(at.outputs["Fac"], sm.inputs[0])
bg = N("ShaderNodeBackground"); L(camc, bg.inputs["Color"]); L(sm.outputs[0], bg.inputs["Strength"])
out = N("ShaderNodeOutputWorld"); L(bg.outputs[0], out.inputs[0])
try: W.sun_threshold = 1e9
except Exception: pass
# volumetric haze is done per-shot with a mist pass; keep the world simple
print("world ok", img.name)
