exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read())
pose(); bpy.context.view_layer.update(); sc.view_settings.exposure = 0; r.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.show_cavity = True; sh.color_type = "OBJECT"
for o in D.objects:
    if o.type == "MESH": o.color = (.8, .55, .4, 1) if "LEG" in o.name else (.55, .55, .6, 1) if "SHORT" in o.name else (.9, .9, .88, 1)
for n in ("med", "wide"): setcam(n, False); still(TMP + "fit_" + n + ".png", 60, 4)
