import bpy, sys, json
sc = bpy.context.scene; r = sc.render; ee = sc.eevee; out = {}
ng = sc.compositing_node_group; gl = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeGlare")
for f in (1, 135, 444, 760, 1004, 1186, 1300, 1411, 1429, 1500, 1548):
    sc.frame_set(f)
    out[f] = {"exp": round(sc.view_settings.exposure, 5), "glare": round(gl.inputs["Strength"].default_value, 5),
              "night": round(sc.get("night", 0), 5), "vlit": round(sc.get("vlit", 0), 5),
              "lights": {o.name: (round(o.data.energy, 4), o.hide_render) for o in sc.objects if o.type == "LIGHT" and not o.hide_render}}
prod = {"res": [r.resolution_x, r.resolution_y, r.resolution_percentage], "spp": ee.taa_render_samples, "rt": ee.use_raytracing,
        "mb": r.use_motion_blur, "shutter": r.motion_blur_shutter, "shadows": getattr(ee, "use_shadows", None),
        "rt_scale": getattr(getattr(ee, "ray_tracing_options", None), "resolution_scale", None),
        "forest_L2_hidden": sum(1 for o in sc.objects if o.name.startswith("FOL_") and o.name.endswith("L2") and o.hide_render)}
json.dump({"frames": out, "prod": prod}, open(sys.argv[sys.argv.index("--") + 1], "w"), indent=0, default=str)
