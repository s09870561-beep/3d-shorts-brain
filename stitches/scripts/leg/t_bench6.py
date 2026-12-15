exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS + "leg/a_sec2.py").read())
o = "D:/3d shorts/_temp/leg_v2/bench.png"
def go(tag, f=566, n=2):
    for i in range(n): apply(f + i) if tag != "keep" else None; t = still(o, 50, 12)
    print(tag, t, flush=True)

go("base")
def H(tag, names):
    global world_set
    g = G0
    def ws(s): g(s)
    ap = apply_sec0
    def a2(f):
        ap(f)
        for n in names:
            for ob in D.objects:
                if ob.name.startswith(n): ob.hide_render = True
    globals()["apply_sec"] = a2; go(tag); globals()["apply_sec"] = ap
G0 = world_set; apply_sec0 = apply_sec
H("no cells", ["CELL"]); H("no ghost", ["SEC_GHOST"]); H("no slab", ["SEC_L", "SEC_R", "SEC_CAP"]); H("no back", ["SEC_BACK"]); H("no fill", ["SEC_FILL_"]); H("no rope", ["SEC_ROPE"]); H("no skin", ["SEC_SKIN"]); H("no bed", ["SEC_BED"]); H("no far", ["LEG_FAR", "SHORTS", "SHOE_FAR", "SOCK_FAR"]); H("only sky", ["SEC_", "CELL"])
