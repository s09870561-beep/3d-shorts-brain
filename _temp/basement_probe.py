import bpy, numpy as np
sc = bpy.context.scene
t = bpy.data.objects["Tree_Yard_01"]; me = t.data
print("TREE mesh", me.name, "users", me.users, "faces", len(me.polygons), "verts", len(me.vertices), "uv", [u.name for u in me.uv_layers])
mi = np.zeros(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("material_index", mi)
for i, m in enumerate(me.materials):
    print("  mat", i, m.name if m else None, "faces", int((mi == i).sum()))
lt = np.zeros(len(me.polygons), dtype=np.int32); me.polygons.foreach_get("loop_total", lt)
print("  loop_total hist", {int(k): int(v) for k, v in zip(*np.unique(lt, return_counts=True))})
# compositor API
print("HAS compositing_node_group", hasattr(sc, "compositing_node_group"), "use_nodes" , getattr(sc, "use_nodes", None))
ng = bpy.data.node_groups.new("probe", "CompositorNodeTree")
for t_ in ("CompositorNodeGlare", "CompositorNodeLensdist", "CompositorNodeColorBalance", "CompositorNodeEllipseMask", "CompositorNodeBlur", "CompositorNodeMixRGB", "ShaderNodeMix", "CompositorNodeRLayers", "CompositorNodeComposite", "NodeGroupOutput", "CompositorNodeViewer"):
    try:
        n = ng.nodes.new(t_)
        props = [p.identifier for p in n.bl_rna.properties if not p.is_readonly and p.identifier not in ("name","label","location","width","height","color","select","hide","mute","show_options","show_preview","show_texture","use_custom_color","parent","width_hidden","location_absolute","warning_propagation")]
        print("NODE", t_, "| props", props[:14], "| in", [s.name for s in n.inputs][:14], "| out", [s.name for s in n.outputs][:4])
    except Exception as e:
        print("NODE", t_, "ERR", e)
bpy.data.node_groups.remove(ng)
ee = sc.eevee
print("EEVEE", [p for p in ("taa_render_samples","use_raytracing","ray_tracing_method","use_shadows","volumetric_tile_size","use_gtao","fast_gi_method","use_volumetric_shadows") if hasattr(ee, p)])
print("RT opts", [p.identifier for p in ee.ray_tracing_options.bl_rna.properties][:12] if hasattr(ee, "ray_tracing_options") else None)
cat = [o for o in bpy.data.objects if o.name.startswith("CHAR_Cat")]
print("CAT", [(o.name, len(o.data.polygons), [m.name for m in o.data.materials]) for o in cat])
print("HAZE mats", [(m.name, [n.type for n in m.node_tree.nodes]) for m in bpy.data.objects["FX_Haze_Basement"].data.materials])
