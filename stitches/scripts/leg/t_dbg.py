exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS + "leg/a_sec2.py").read())
O="D:/3d shorts/_temp/leg_v2/d_%d_%s.png"
for f in (641,):
    for tag in ("base","SEC_SKIN","SEC_BED","SEC_BACK","SEC_FILL","SEC_L"):
        apply(f)
        for ob in D.objects:
            if ob.name.startswith(tag): ob.hide_render=True
        still(O%(f,tag),50,10)
print([ (o.name,o.hide_render) for o in D.objects if o.name.startswith("SEC_")])
