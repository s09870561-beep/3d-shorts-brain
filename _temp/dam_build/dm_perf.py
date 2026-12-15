"""Render-time perf pass (applied at render time, no rebuild):
alpha-leaf cards cast SOLID shadows (alpha-tested shadow maps redrawn every TAA sample for 3.5M leaf faces
x every shadowed sun = minutes per frame and the UVMLiteController GPU fault); faint sky-rim sun unshadowed."""
import bpy
def apply(sc, rim_shadow=False):
    n = 0
    for m in bpy.data.materials:
        if not (m.use_nodes and m.use_transparent_shadow): continue
        b = next((x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
        if b and b.inputs["Alpha"].is_linked:
            m.use_transparent_shadow = False; n += 1
    rim = bpy.data.objects.get("LT_SkyRim")
    if rim: rim.data.use_shadow = rim_shadow
    print(f"PERF solid-shadow mats {n}, rim shadow {rim_shadow}", flush=True)
