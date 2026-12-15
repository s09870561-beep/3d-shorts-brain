exec(open("D:/3d shorts/stitches/scripts/leg/shots.py").read())
import os; names = os.environ.get("SHOTS", "med").split(","); pct = int(os.environ.get("PCT", "50")); spp = int(os.environ.get("SPP", "24")); tag = os.environ.get("TAG", "r_")
if os.environ.get("LOOK"): exec(open(WS + "leg/look_l.py").read()); exec(open(WS + "leg/relook.py").read())
w = load_w(); setup_scene()
for c in list(D.collections):
    if c.name not in COLLS and not c.objects: D.collections.remove(c)
for n in names: shot(n, w); print(n, still(TMP + tag + n + ".png", pct, spp), "s")
