# Veins v2 animation: load every helper (no rebuild of the static world) into one namespace.
# g = {"__name__": "vload"}; exec(open(r"D:\3d shorts\veins\scripts\world\nsload.py").read(), g)
WSD = "D:/3d shorts/veins/scripts/world/"
def _src(name, cut=None, drop_exec=True):
    t = open(WSD + name, encoding="utf-8").read()
    if cut: t = t.split(cut)[0]
    if drop_exec:
        t = "\n".join(l for l in t.splitlines() if not l.startswith("exec(open("))
    return t
exec(open(WSD + "common_w.py", encoding="utf-8").read())
exec(_src("skin.py"))
exec(_src("anatomy.py", "# ---------------- build ----------------"))
exec(_src("props.py", "\nsteel()\n"))
exec(_src("camsys.py"))
exec(_src("tourniquet.py", "if __name__ != "))
