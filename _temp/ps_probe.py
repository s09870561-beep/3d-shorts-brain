import bpy
sc = bpy.context.scene
for f in (110, 150):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for n in ("Fallout_emitter", "Fallout_close"):
        o = bpy.data.objects.get(n)
        if not o: continue
        e = o.evaluated_get(dg)
        for ps in e.particle_systems:
            alive = [p for p in ps.particles if p.alive_state == "ALIVE"]
            zs = sorted(p.location.z for p in alive)
            print("PS", f, n, ps.name, "alive", len(alive), "z range", (round(zs[0], 1), round(zs[-1], 1)) if zs else None,
                  "cache baked", ps.point_cache.is_baked, "render_type", ps.settings.render_type, "inst", ps.settings.instance_object.name if ps.settings.instance_object else None,
                  "show", o.show_instancer_for_render, ps.settings.display_method)
g = bpy.data.objects.get("Grain"); print("GRAIN", g.hide_render, tuple(g.scale), g.location[:], [m.name for m in g.data.materials])
