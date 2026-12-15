"""Gate 5c: Beat-8 emotional twilight upgrade (f1430-1560 only). Idempotent; called at the end of dm_anim (rebuilds) and runnable
standalone on the baked dam.blend:
  blender -b dam.blend --python dm_b8_twilight.py -- [--save] [--still <out.png> <frame>]   (--still = 540x960 / 16 spp / RT ON preview, never saved)
Beats 1-7 are untouched by construction: every change is either gated by scene['night'] / ['vlit'] (exactly 0 before f1430 / f1505)
or keyed so the value is identical to the old one until Beat 8 (exposure, glare strength, twilight key)."""
import bpy, os, sys, json, math
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_keys as K, dm_layout as L
from dm_mats import hx

P = dict(exp=0.32,            # exposure at f1530 (was 0.55): ~30 % less ambient light on the hills
         sky_str=1.0,         # twilight sky strength (unchanged; the ramp itself is the new luminous sapphire)
         twi=1.5,             # cool twilight key at f1530 (was 2.2)
         win=40.0,            # cottage interior emission when lit (was 9.0)
         bounce=(240.0, 210.0),   # warm shadowless village bounce areas at f1549 (was 45 W at f1546), no volume scatter
         rim=90.0,            # warm-gold rim on the Pelton wheel / dynamo (new, shadowless, 40 deg spread)
         glare=0.36,          # glare strength by f1549 (was 0.18 everywhere; keyed so Beats 1-7 keep 0.18)
         dusk=1.6)            # warm dusk key at f1530 (unchanged)
P.update(json.loads(os.environ.get("B8P", "{}")))
SKY = [(0.00, "#FFB060"), (0.035, "#F59A5C"), (0.075, "#C77A9A"), (0.13, "#6E6FC8"), (0.24, "#3C67CF"), (0.45, "#2A4CB0"), (1.00, "#14246A")]   # amber strip -> violet -> luminous sapphire
if "sky" in P: SKY = [tuple(x) for x in P["sky"]]


def _world(sc):
    nt = sc.world.node_tree
    ramp = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    while len(els) > 1: els.remove(els[-1])                                          # rebuild the stops (elements re-sort on edit)
    els[0].position = SKY[0][0]; els[0].color = (*hx(SKY[0][1]), 1.0)
    for p, c in SKY[1:]: e = els.new(p); e.color = (*hx(c), 1.0)
    ms = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeMixShader")
    ms.inputs[2].links[0].from_node.inputs[1].default_value = P["sky_str"]          # night (twilight) background only


def _interior():
    m = bpy.data.materials["M_Interior"]; nt = m.node_tree
    for n in nt.nodes:                                                              # 'on * 9 + 0.04' -> brighter when lit only
        if n.bl_idname == "ShaderNodeMath" and n.operation == "MULTIPLY":
            for i_, s in enumerate(n.inputs[:2]):
                if not s.is_linked and (n.get("b8_win_idx") == i_ or ("b8_win_idx" not in n and abs(s.default_value - 9.0) < 1e-4)):
                    n["b8_win_idx"] = i_; s.default_value = P["win"]
        if n.bl_idname == "ShaderNodeMix" and getattr(n, "data_type", "") == "RGBA":   # warm golden-amber #FFB347 interior glow
            a, b = n.inputs[6], n.inputs[7]
            if not a.is_linked and not b.is_linked: a.default_value = (*hx("#FFB347"), 1); b.default_value = (*hx("#FFA436"), 1)


def _glare(sc, N):
    ng = sc.compositing_node_group; gl = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeGlare")
    path = gl.inputs["Strength"].path_from_id("default_value")
    K.keys(ng, path, [(1, 0.18), (1504, 0.18), (1549, P["glare"]), (N, P["glare"])], interp="LINEAR", handle="VECTOR")


def _rim(sc, N):
    import dm_light as LT
    cam = sc.camera; f0 = sc.frame_current; sc.frame_set(1548)
    cp = cam.matrix_world.translation.copy(); sc.frame_set(f0)
    W = Vector(L.WHEEL_C); d = W - cp; d.z = 0.0; d.normalize(); side = Vector((-d.y, d.x, 0.0))
    pos = W + d * 1.7 + side * 0.6 + Vector((0, 0, 1.1))
    o = LT.light("LT_WheelRim", "AREA", pos, 0.0, (1.0, 0.72, 0.38), size=0.7, shadow=False, direction=W + Vector((0, 0, 0.2)) - pos)
    o.data.volume_factor = 0.0; o.data.spread = math.radians(P.get("rim_spread", 40.0))   # tight: catches wheel + coils, not the lawn
    K.keys(o.data, "energy", [(1430, 0.0), (1495, P["rim"]), (N, P["rim"])])
    K.vis(o, [(1430, N)], N)


def apply(sc=None):
    sc = sc or bpy.context.scene; N = sc.frame_end
    _world(sc); _interior()
    K.keys(sc, "view_settings.exposure", [(1430, 0.0), (1530, P["exp"])])
    K.keys(bpy.data.objects["LT_TwilightKey"].data, "energy", [(1430, 0.0), (1530, P["twi"])])
    K.keys(bpy.data.objects["LT_DuskKey"].data, "energy", [(1440, 0.0), (1530, P["dusk"])])            # warm low sunset rake (was 1.6)
    for k, e in enumerate(P["bounce"]):
        o = bpy.data.objects[f"LT_VillageBounce_{k}"]; o.data.color = tuple(P.get("bcol", (1.0, 0.62, 0.24)))   # warm #FFB347 gold
        o.data.volume_factor = 0.0                                                     # pools land on surfaces, no milky haze glow
        K.keys(o.data, "energy", [(1505, 0.0), (1549, e)]); K.vis(o, [(1503, N)], N)
    _glare(sc, N); _rim(sc, N)
    sc["b8_twilight"] = json.dumps(P)
    print("B8 twilight applied", json.dumps(P))


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sc = bpy.context.scene; apply(sc)
    if "--save" in a:
        bpy.ops.wm.save_mainfile(filepath=bpy.data.filepath); print("B8 SAVED", bpy.data.filepath)
    if "--still" in a:
        i = a.index("--still"); out, fr = a[i + 1], int(a[i + 2])
        import dm_perf as PF
        PF.apply(sc); r = sc.render; ee = sc.eevee
        r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100; ee.taa_render_samples = 16; ee.use_raytracing = True
        r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"
        sc.frame_set(fr); r.filepath = out; bpy.ops.render.render(write_still=True); print("B8 STILL", out)
