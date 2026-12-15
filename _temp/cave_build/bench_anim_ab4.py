"""A/B inside ONE real animation render (-s 1830 -e 1835 -a, persistent data): one knob change per frame via
frame_change_pre, per-frame wall time from render_pre -> render_write. Never saves the blend.
f1830 warm | f1831 opt1 | f1832 +volshadow 8 | f1833 +rim sun no shadow | f1834 +sun max-res coarser | f1835 repeat"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM

sc = bpy.context.scene; ee = sc.eevee; r = sc.render
ST.apply("cozy_payoff"); CM.set_pose("cozy_payoff")
r.filepath = "D:/3d shorts/_temp/bench/ab_####"; r.use_overwrite = True; r.use_persistent_data = True
for o in bpy.data.objects:
    if o.name.startswith("fir_sapling_medium"): o.visible_shadow = False
KEEP = {"SUN_Key", "SUN_Rim_Cool", "POINT_Fire_A", "SPOT_Flue_Rim"}
for o in bpy.data.objects:
    if o.type == "LIGHT":
        if o.name not in KEEP: o.data.use_shadow = False
        o.hide_render = o.data.energy <= 0.0
sun = bpy.data.objects["SUN_Key"].data; rim = bpy.data.objects["SUN_Rim_Cool"].data
print("AB sun shadow attrs", [a for a in dir(sun) if "shadow" in a], "volshadow", ee.volumetric_shadow_samples, flush=True)
rim.use_shadow = False
for L in (sun, rim): L.shadow_maximum_resolution = 0.02
LABEL = {1830: "warm", 1831: "(compile) opt3 = opt2 + oct4 + AO bypass", 1832: "opt3", 1833: "(compile) + chips F1 (not smooth)",
         1834: "+ chips F1", 1835: "(compile) + chip term out of bump", 1836: "+ chip term out", 1837: "+ minor lights volume_factor 0"}
done = set()


def cap_octaves():
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type == "TEX_NOISE" and n.inputs["Detail"].default_value > 4: n.inputs["Detail"].default_value = 4


def bypass_ao():
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree
        for n in [n for n in nt.nodes if n.type == "AMBIENT_OCCLUSION"]:
            src = n.inputs["Color"].links[0].from_socket if n.inputs["Color"].links else None
            for l in list(n.outputs["Color"].links):
                to = l.to_socket; nt.links.remove(l)
                if src: nt.links.new(src, to)


def chips(mode):
    nt = bpy.data.materials["M_Limestone"].node_tree
    ch = next(n for n in nt.nodes if n.type == "TEX_VORONOI" and n.feature == "SMOOTH_F1" or (n.type == "TEX_VORONOI" and n.get("chip")))
    ch["chip"] = 1
    if mode == "f1": ch.feature = "F1"
    else:
        for l in list(ch.outputs["Distance"].links):
            mr = l.to_node                                   # chip map-range: pin its value to 0.5 (constant)
            for l2 in list(mr.outputs[0].links):
                nt.links.remove(l2)


def knobs(s, *a):
    f = s.frame_current
    if f == 1831 and f not in done: cap_octaves(); bypass_ao(); done.add(f)
    if f == 1833 and f not in done: chips("f1"); done.add(f)
    if f == 1835 and f not in done: chips("out"); done.add(f)
    if f == 1837:
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.name.startswith(("POINT_Candle", "AREA_", "POINT_Flue", "SPOT_Flue_Warm", "POINT_Fire_Spill")):
                o.data.volume_factor = 0.0


_t = {}
def pre(s, *a): _t[s.frame_current] = time.time()
def post(s, *a):
    f = s.frame_current; print(f"AB f{f} {LABEL.get(f, ''):34s} {time.time()-_t.get(f, time.time()):7.2f}s", flush=True)


bpy.app.handlers.frame_change_pre.append(knobs)
bpy.app.handlers.render_pre.append(pre)
bpy.app.handlers.render_write.append(post)
