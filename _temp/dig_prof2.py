import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
dm = bpy.data.materials["Mat_Dust_Dig"]
dust = sorted([o for o in bpy.data.objects if o.name.startswith("DIG_Dust")], key=lambda o: o.name)
def rend(tag, f=30):
    sc.frame_set(f); r.filepath = f"D:/3d shorts/_temp/bench/dq_{tag}.png"; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
def hide(objs, h):
    for o in objs:
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            if fc.data_path == "hide_render": fc.mute = h
        if h: o.hide_render = True
rend("warm")
res = ["blended10 %.1f" % rend("b10")]
hide(dust, True); res.append("nodust %.1f" % rend("none")); hide(dust, False)
dm.surface_render_method = "DITHERED"; res.append("dithered10 %.1f" % rend("d10")); dm.surface_render_method = "BLENDED"
hide(dust[::2], True); res.append("blended5 %.1f" % rend("b5"))
dm.surface_render_method = "DITHERED"; res.append("dithered5 %.1f" % rend("d5"))
print("DQ|", " | ".join(res))
