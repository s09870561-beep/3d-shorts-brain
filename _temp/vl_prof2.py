import bpy, time
sc = bpy.context.scene; r = sc.render; e = sc.eevee; r.use_overwrite = True
def run(tag, f=2150):
    sc.frame_set(f); r.filepath = "D:/3d shorts/_temp/bench/prof2_%s.png" % tag; t = time.time(); bpy.ops.render.render(write_still=True)
    print("PF2|", tag, round(time.time() - t, 1), flush=True)
run("warm"); run("base")
groups = {"trees": ("Tree_Yard",), "bush_shrub": ("Bush_", "Yard_Shrub"), "grass_clumps": ("Grass_Clump",), "grass_lip": ("Grass_Lip",), "fence_sil": ("Yard_Fence", "BG_TreeSil")}
for tag, pref in groups.items():
    obs = [o for o in bpy.data.objects if o.name.startswith(pref)]
    for o in obs: o.hide_render = True
    run("no_" + tag)
    for o in obs: o.hide_render = False
t = bpy.data.objects["Tree_Yard_01"]; print("PF2| tree mats", [m.name for m in t.data.materials], [m.surface_render_method for m in t.data.materials if m], "faces", len(t.data.polygons))
