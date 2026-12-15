# half-size preview frames. env: FA, FB (inclusive), PCT, SPP, OUT. Existing frames are skipped, so it can be restarted.
import os
exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS + "leg/a_sec.py").read())
A, B = int(os.environ["FA"]), int(os.environ["FB"]); OUT = os.environ.get("OUT", "D:/3d shorts/_temp/leg_anim/half/"); t0 = time.time(); n = 0
for f in range(A, B + 1):
    p = OUT + "f_%04d.png" % f
    if os.path.exists(p): continue
    apply(f); still(OUT + "tmp.png", int(os.environ.get("PCT", "50")), int(os.environ.get("SPP", "12"))); os.replace(OUT + "tmp.png", p); n += 1; print("DONE", f, round((time.time() - t0) / n, 2), flush=True)
