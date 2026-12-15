import bpy
ng = bpy.data.node_groups.new("tmp", "GeometryNodeTree")
for dt in ("INT","FLOAT_VECTOR","FLOAT"):
    n = ng.nodes.new("FunctionNodeRandomValue"); n.data_type = dt
    print("SK|", dt, [(s.name, s.type, s.enabled, getattr(s,"is_available",None)) for s in n.inputs], [(s.name, s.type, s.enabled) for s in n.outputs])
n = ng.nodes.new("GeometryNodeInstanceOnPoints"); print("SK| iop", [(s.name, s.type) for s in n.inputs])
