import os
exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS + "leg/a_sec2.py").read())
for f in [int(x) for x in os.environ["FR"].split(",")]: t0 = time.time(); apply(f); t1 = time.time(); still("D:/3d shorts/_temp/leg_v2/e_%04d.png" % f, int(os.environ.get("PCT", "40")), int(os.environ.get("SPP", "8"))); print("f", f, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)
