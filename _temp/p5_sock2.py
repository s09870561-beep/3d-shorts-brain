import bpy
ng = bpy.data.node_groups.new("tmp", "GeometryNodeTree")
for t in ("GeometryNodeDistributePointsOnFaces","GeometryNodeInputNamedAttribute","GeometryNodeCollectionInfo"):
    n = ng.nodes.new(t); print("SK|", t, [(s.name, s.type, s.enabled) for s in n.inputs], [s.name for s in n.outputs])
