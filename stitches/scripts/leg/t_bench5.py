exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS + "leg/a_sec2.py").read())
o = "D:/3d shorts/_temp/leg_v2/bench.png"
def go(tag, f=446, n=2):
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
H("no cells", ["CELL"]); H("no ghost", ["SEC_GHOST"]); H("no slab", ["SEC_L", "SEC_R", "SEC_CAP"]); H("no back", ["SEC_BACK"]); H("no rope", ["SEC_ROPE"]); H("only sky", ["SEC_", "CELL"])
def a3(f): apply_sec0(f); sc.camera.data.dof.use_dof = False
apply_sec = a3; go("no dof"); apply_sec = apply_sec0
D.objects["LEG"].data.materials
def a4(f): apply_sec0(f); D.objects["LEG"].data.materials[0] = D.materials["SkinB_leg"]
apply_sec = a4; go("leg noclip"); apply_sec = apply_sec0
def a5(f): apply_sec0(f); D.objects["WOUND_IN"].hide_render = True
apply_sec = a5; go("no woundin")
