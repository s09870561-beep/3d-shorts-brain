import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
def rend(f, tag):
    sc.frame_set(f); r.filepath = f"D:/3d shorts/_temp/bench/dp_{tag}.png"; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
def setvis(pref, hide):
    for o in [o for o in bpy.data.objects if o.name.startswith(pref)]:
        ad = o.animation_data
        for fc in ad.action.layers[0].strips[0].channelbags[0].fcurves:
            if fc.data_path == "hide_render": fc.mute = hide
        if hide: o.hide_render = True
rend(30, "warm")
for f in (30, 500):
    base = rend(f, f"base{f}"); out = [f"f{f} all-on {base:.1f}"]
    for tag, pref in (("dust", "DIG_Dust"), ("clods", ("DIG_Clod", "DIG_Turf")), ("mound", "DIG_SpoilMound"), ("all", "DIG_")):
        setvis(pref, True); t = rend(f, f"{tag}{f}"); setvis(pref, False); out.append(f"-{tag} {t:.1f}")
    print("DPF|", " | ".join(out), flush=True)
