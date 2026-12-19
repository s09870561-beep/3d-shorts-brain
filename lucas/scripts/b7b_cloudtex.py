# LUCAS b7b (2026-12-18): the camera cloud card was one flat white (f580-588 = 0.3 s of a blank frame).
# Adds billowing interior shading: 4D noise (W driven by the card's "fade") -> soft grey-blue to white ramp,
# plus a drifting large-scale shadow, so the white-out reads as flying THROUGH a cloud, not a blank screen.
import bpy
def cloud_texture(m):
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    for n in [n for n in nt.nodes if n.name.startswith("CT_")]: nt.nodes.remove(n)
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    at = next(n for n in nt.nodes if n.type == "ATTRIBUTE")
    def node(t, name):
        n = N(t); n.name = name; return n
    w = node("ShaderNodeMath", "CT_W"); w.operation = "MULTIPLY"; w.inputs[1].default_value = 2.2; L(at.outputs["Fac"], w.inputs[0])
    nz = node("ShaderNodeTexNoise", "CT_BILLOW"); nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 11; nz.inputs["Detail"].default_value = 9; nz.inputs["Roughness"].default_value = .62
    L(tc.outputs["Object"], nz.inputs["Vector"]); L(w.outputs[0], nz.inputs["W"])
    big = node("ShaderNodeTexNoise", "CT_SHADOW"); big.noise_dimensions = "4D"
    big.inputs["Scale"].default_value = 3.2; big.inputs["Detail"].default_value = 2
    L(tc.outputs["Object"], big.inputs["Vector"]); L(w.outputs[0], big.inputs["W"])
    mix = node("ShaderNodeMath", "CT_MIX"); mix.operation = "MULTIPLY_ADD"; mix.inputs[1].default_value = .65
    L(nz.outputs["Fac"], mix.inputs[0])
    b2 = node("ShaderNodeMath", "CT_B2"); b2.operation = "MULTIPLY"; b2.inputs[1].default_value = .35; L(big.outputs["Fac"], b2.inputs[0]); L(b2.outputs[0], mix.inputs[2])
    cr = node("ShaderNodeValToRGB", "CT_RAMP"); r = cr.color_ramp
    r.elements[0].position = .41; r.elements[0].color = (.46, .54, .66, 1)
    r.elements[1].position = .60; r.elements[1].color = (.93, .95, .98, 1)
    L(mix.outputs[0], cr.inputs["Fac"]); L(cr.outputs["Color"], em.inputs["Color"])

if __name__ == "__main__":
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if argv and argv[0] == "test":
        # isolated test: rebuild the card material in an empty scene, render it full-screen at three fades
        sc = bpy.context.scene
        exec(open(r"D:\3d shorts\lucas\scripts\b7_air.py").read().split("# rigging lines")[0]
             .replace('D.collections["05_FX"].objects.link(cc)', 'sc.collection.objects.link(cc)')
             .replace('cc.parent = D.objects["CAM"]; ', ''), {"bpy": bpy, "bmesh": __import__("bmesh"), "math": __import__("math"), "sc": sc})
        m = bpy.data.materials["M_CloudCard"]; cloud_texture(m)
        cc = bpy.data.objects["CLOUD_CARD"]; cc.hide_render = False; cc.location = (0, 0, 0)
        cam = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(cam); sc.camera = cam
        cam.location = (0, 0, .25); cam.data.lens = 24
        for o in list(sc.objects):
            if o.type not in ("CAMERA",) and o.name != "CLOUD_CARD": bpy.data.objects.remove(o)
        sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 270, 480
        sc.view_settings.view_transform = "AgX"
        for fd in (.5, .85, 1.0):
            cc["fade"] = fd; sc.render.filepath = rf"D:\3d shorts\_temp\cloudtest_{int(fd*100)}.png"
            bpy.ops.render.render(write_still=True)
    else:
        cloud_texture(bpy.data.materials["M_CloudCard"])
        bpy.ops.wm.save_mainfile()
        print("cloud texture saved")
