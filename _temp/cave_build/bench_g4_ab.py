"""In-animation A/B on the animated cave.blend (payoff f1830..1837, never saved): one candidate per frame."""
import bpy, time
sc = bpy.context.scene; r = sc.render
r.filepath = "D:/3d shorts/_temp/bench/ab4_####"; r.use_overwrite = True
bz = bpy.data.objects["FX_Blizzard"]; ds = bz["density_socket"]
inp = getattr(bz.modifiers["blizzard"].properties.inputs, ds)
steam = [o for o in bpy.data.objects if o.name.startswith("FXA_Steam")]
planks = [o for o in bpy.data.objects if o.name.startswith("FLOOR_P")]
BV = bpy.data.materials["M_Vol_Blizzard"].node_tree.nodes["DENSITY_SCALE"].outputs[0]
LAB = {1830: "warm", 1831: "base", 1832: "base again", 1833: "blizzard density 0.75 (was 1.0)", 1834: "+ steam cards hidden",
       1835: "+ plank bevels off", 1836: "+ blizzard volume density 1.0 (was 1.8)", 1837: "all of the above again"}
def knobs(s, *a):
    f = s.frame_current
    if bz.animation_data: bz.animation_data.action = bz.animation_data.action  # keep keys; overridden below after eval
def post_eval(s, *a):
    f = s.frame_current
    if f >= 1833: inp.value = 0.75
    if f >= 1834:
        for o in steam: o.hide_render = True
    if f >= 1835:
        for o in planks:
            for m in o.modifiers: m.show_render = False
    if f >= 1836: BV.default_value = 1.0
_t = {}
def pre(s, *a): _t[s.frame_current] = time.time()
def post(s, *a): print(f"AB4 f{s.frame_current} {LAB.get(s.frame_current, ''):40s} {time.time() - _t[s.frame_current]:6.2f}s", flush=True)
bpy.app.handlers.frame_change_post.append(post_eval)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_write.append(post)
