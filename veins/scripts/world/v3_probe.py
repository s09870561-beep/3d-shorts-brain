# probe landmarks for v3 camera design (bg, no render)
import bpy, json
g = {"__name__": "vbg"}
exec(open("D:/3d shorts/veins/scripts/world/bg_init.py", encoding="utf-8").read(), g)
FR = bpy.data.objects["WIN_FRAME"]; inv = FR.matrix_world.inverted()
out = {}
out["tq_c0_w"] = list(bpy.app.driver_namespace["vw_tq"]["c0"])
out["cot_pos"] = list(g["cot_pos"]())
out["EXIT"] = list(g["EXIT"]); out["ENTRY"] = list(g["ENTRY"])
rig = bpy.data.objects["ARM_RIG"]
for b in rig.pose.bones:
    out["bone_" + b.name] = [list(inv @ (rig.matrix_world @ b.head)), list(inv @ (rig.matrix_world @ b.tail))]
out["hand_bones"] = [b.name for b in bpy.data.objects["GHAND_RIG"].pose.bones]
out["nest"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in bpy.app.driver_namespace["vw_nest"].items()}
out["vw_hand"] = {k: list(v) for k, v in bpy.app.driver_namespace["vw_hand"].items()}
for n in ("START", "ARM", "ARM2", "CROOK", "TQV", "GLIDE", "THUMB", "SKIN", "HERO", "WIDE"):
    out["pose_" + n] = g[n]
sc = bpy.context.scene
out["render"] = dict(spp=sc.eevee.taa_render_samples, mb=sc.render.use_motion_blur, pct=sc.render.resolution_percentage,
                     rt=getattr(sc.eevee, "use_raytracing", None), view=sc.view_settings.view_transform, look=sc.view_settings.look)
out["fmt"] = [sc.render.image_settings.file_format, sc.render.image_settings.color_depth, sc.render.image_settings.color_management]
json.dump(out, open("D:/3d shorts/_temp/vbench/probe.json", "w"), indent=1, default=str)
print("PROBE OK")
