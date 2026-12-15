import bpy
c = bpy.data.collections.get("SET_BigFir")
for ch in c.children:
    for o in ch.all_objects:
        if o.type != 'MESH': continue
        m = o.data
        print("OBJ", o.name, "mesh", m.name, "v", len(m.vertices), "f", len(m.polygons), "loops", len(m.loops),
              "uv", [u.name for u in m.uv_layers], "attrs", [(a.name, a.domain, a.data_type) for a in m.attributes if not a.name.startswith('.')],
              "mats", [s.material.name if s.material else None for s in o.material_slots], "mods", [md.type for md in o.modifiers], "scale", tuple(round(s,3) for s in o.scale))
