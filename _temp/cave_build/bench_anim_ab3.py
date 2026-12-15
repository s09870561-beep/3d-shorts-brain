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
LABEL = {1830: "warm", 1831: "opt2 base", 1832: "(compile) noise octaves capped 4", 1833: "octaves capped 4",
         1834: "(compile) + AO node bypassed", 1835: "+ AO bypassed", 1836: "+ volumetric_end 40 m", 1837: "+ VOL_Blizzard_Top hidden"}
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


def knobs(s, *a):
    f = s.frame_current
    if f == 1832 and f not in done: cap_octaves(); done.add(f)
    if f == 1834 and f not in done: bypass_ao(); done.add(f)
    if f == 1836: ee.volumetric_end = 40.0
    if f == 1837: bpy.data.objects["VOL_Blizzard_Top"].hide_render = True


_t = {}
def pre(s, *a): _t[s.frame_current] = time.time()
def post(s, *a):
    f = s.frame_current; print(f"AB f{f} {LABEL.get(f, ''):34s} {time.time()-_t.get(f, time.time()):7.2f}s", flush=True)


bpy.app.handlers.frame_change_pre.append(knobs)
bpy.app.handlers.render_pre.append(pre)
bpy.app.handlers.render_write.append(post)
