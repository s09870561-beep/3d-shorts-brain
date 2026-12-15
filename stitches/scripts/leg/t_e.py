import os
exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read())
for f in [int(x) for x in os.environ["FR"].split(",")]: apply_ext(f); still("D:/3d shorts/_temp/leg_v2/e_%04d.png" % f, int(os.environ.get("PCT", "40")), int(os.environ.get("SPP", "8"))); print("f", f, flush=True)
