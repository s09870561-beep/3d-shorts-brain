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

import time as _t
for nm in ("CELL0_0","CELL1_0","CELL2_0"):
    pass
for m in ("CellBody","CellNuc"):
    mm=D.materials[m]; print(m, mm.surface_render_method, mm.use_raytrace_refraction, [(n.type) for n in mm.node_tree.nodes])
_a=_t.time(); apply(567); bpy.context.view_layer.update(); print("apply cpu", round(_t.time()-_a,2))
for ob_ in D.objects:
    if ob_.name.startswith("CELL"):
        for m in ob_.modifiers: m.show_render=False
def noop(*a): pass
H("with nothing", ["ZZZ"]); H("cells no subsurf", ["ZZZ"])
for m in ("CellBody","CellNuc"):
    for n in D.materials[m].node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED": n.inputs["Subsurface Weight"].default_value=0.
H("cells no sss", ["ZZZ"])
for m in ("CellBody","CellNuc"):
    for n in D.materials[m].node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED":
            for l in list(n.inputs["Normal"].links)+list(n.inputs["Alpha"].links): D.materials[m].node_tree.links.remove(l)
H("cells no bump", ["ZZZ"]); H("no cell bodies", ["CELL0_0","CELL1_0","CELL2_0"]); H("no nuclei", ["CELL0_1","CELL1_1","CELL2_1"])
