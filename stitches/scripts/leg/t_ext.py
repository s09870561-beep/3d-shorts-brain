import os
exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS+"leg/a_sec.py").read())
fr=[int(x) for x in os.environ["FR"].split(",")]; pct=int(os.environ.get("PCT","25")); spp=int(os.environ.get("SPP","4"))
for f in fr: apply(f); still(D_ if False else "D:/3d shorts/_temp/leg_anim/e_%04d.png"%f,pct,spp); print("f",f,flush=True)
