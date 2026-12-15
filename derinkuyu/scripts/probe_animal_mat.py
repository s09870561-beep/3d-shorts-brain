import bpy
an = bpy.data.objects["AN_donkey"]
for m in [o for o in an.children_recursive if o.type == "MESH"]:
    print("MESH", m.name, "visible_get", m.visible_get(), "| hide_render", m.hide_render, "| display", m.display_type,
          "| holdout", getattr(m, "is_holdout", None), "| ray vis", [getattr(m, a, None) for a in ("visible_camera", "visible_shadow")])
    for s in m.material_slots:
        mt = s.material
        b = next((n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mt and mt.use_nodes else None
        print("  MAT", mt.name if mt else None, "| render method", getattr(mt, "surface_render_method", None),
              "| alpha", round(b.inputs["Alpha"].default_value, 3) if b else None,
              "| alpha linked", b.inputs["Alpha"].is_linked if b else None)
arm = next(o for o in an.children_recursive if o.type == "ARMATURE")
print("ARM", arm.name, "visible_get", arm.visible_get(), "| parent", arm.parent.name)
lc = bpy.context.view_layer.layer_collection
def walk(l, d=0):
    if l.collection.name in ("CAST",) or d == 0:
        print("  " * d, l.collection.name, "exclude", l.exclude, "holdout", l.holdout, "indirect", l.indirect_only, "hide_render", l.collection.hide_render)
    for c in l.children: walk(c, d + 1)
walk(lc)
