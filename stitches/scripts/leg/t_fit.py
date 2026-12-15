exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read())
pose(); D.objects["BODY_LO"].hide_render = True; sc.view_settings.exposure = 0
for n in ("med", "close", "wide"): setcam(n, False); D.objects["SUN"].data.energy = 3; print(n, still(TMP + "fit_" + n + ".png", 50, 4))
