exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS + "leg/a_sec2.py").read())
o = "D:/3d shorts/_temp/leg_v2/bench.png"
def go(tag, f=446, n=2):
    for i in range(n): apply(f + i) if tag != "keep" else None; t = still(o, 50, 12)
    print(tag, t, flush=True)
go("ext", 246); go("ext2", 20); go("base")
sc.eevee.use_raytracing = False; go("noRT"); sc.eevee.use_raytracing = True
sc.eevee.use_fast_gi = False; go("noGI"); sc.eevee.use_fast_gi = True
sc.eevee.shadow_resolution_scale = .4; go("shadow.4"); sc.eevee.shadow_resolution_scale = 1.
g0 = world_set
def world_set(s): g0(s); D.objects["SEC_LEG"].hide_render = True
go("noleg")
def world_set(s): g0(s); [setattr(D.objects[n], "hide_render", True) for n in ("SEC_L", "SEC_R", "SEC_CAPH")]
go("base-ish")
world_set = g0
for n in ("CellBody",): D.materials[n].node_tree
sc.render.use_persistent_data = False; go("nopersist"); sc.render.use_persistent_data = True
sc.eevee.use_shadows = False; go("noshadow")
