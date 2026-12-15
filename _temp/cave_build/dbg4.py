import bpy
o = bpy.data.objects["Earth_Cutaway_Block"]; mods = {m.name: m for m in o.modifiers}
def count():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); return len(o.evaluated_get(dg).data.polygons)
def only(names, solver=None):
    for m in o.modifiers: m.show_viewport = m.name in names
    if solver:
        for n in names: mods[n].solver = solver
    return count()
print("intake+flue", only(["LIVE_CUT_Intake", "LIVE_CUT_Flue"]))
print("trench+flue", only(["LIVE_CUT_Trench", "LIVE_CUT_Flue"]))
print("flue+niche1", only(["LIVE_CUT_Flue", "LIVE_CUT_Niche_1"]))
print("niche1+crack1", only(["LIVE_CUT_Niche_1", "LIVE_CUT_Crack_1"]))
for s in ("MANIFOLD", "FLOAT"):
    try: print(s, "all", only(list(mods), s))
    except Exception as e: print(s, e)
