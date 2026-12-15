import bpy, numpy as np
for mn in ("VeinGlass", "VeinInner"):
    m = bpy.data.materials[mn]; nt = m.node_tree
    print("MAT", mn, m.surface_render_method, "nodes", len(nt.nodes))
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for s in b.inputs:
        if s.links: print("   in", s.name, "<-", s.links[0].from_node.type, s.links[0].from_node.label)
        elif s.name in ("Base Color", "Alpha", "Emission Strength", "Emission Color", "Transmission Weight", "Roughness"):
            print("   val", s.name, tuple(s.default_value) if hasattr(s.default_value, "__len__") else s.default_value)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    print("   out <-", out.inputs[0].links[0].from_node.type if out.inputs[0].links else None)
for on in ("VEIN", "VEIN_INNER"):
    o = bpy.data.objects[on]; co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    print(on, "parent", o.parent.name if o.parent else None, "x range", co[:, 0].min(), co[:, 0].max(), "mat_basis_id", o.matrix_basis == o.matrix_basis.Identity(4),
          "attrs", [a.name for a in o.data.attributes][:12])
