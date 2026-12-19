# Street + park trees: point clouds instanced with TREE_SRC (Sketchfab simonustal "Low Poly Tree", CC BY) via a GN group.
import bpy, math, numpy as np
D = bpy.data; rng = np.random.default_rng(5)
STREET = -18.0; BLK = 64.0; ROAD = 12.0
col = D.collections["01_Terrain"]
src = D.objects["TREE_SRC"]; src.hide_render = False; src.hide_viewport = False; src.location = (0, 0, -600)   # kept evaluated, parked under the ground

def coast(x): return 1100 + 200 * math.sin(x / 700) + 90 * math.sin(x / 230 + 1.3)

# park blocks are flat quads in CITY_parks
pk = D.objects["CITY_parks"].data
parks = [tuple(np.mean([pk.vertices[v].co[:2] for v in p.vertices], 0)) for p in pk.polygons]
park_set = {(round(x / BLK), round(y / BLK)) for x, y in parks}

pts = {"near": [], "far": []}
HOT = [(0.0, 0.0), (-1024.0, -2816.0)]
n = int(3600 // BLK) + 1
for i in range(-n, n + 1):
    for j in range(-n, n + 1):
        cx, cy = i * BLK, j * BLK; d = min(math.hypot(cx - hx, cy - hy) for hx, hy in HOT)
        if d > 1500 or cy > coast(cx) - BLK / 2: continue
        if (i, j) in park_set:
            h = BLK / 2 - ROAD / 2 - 2
            for _ in range(rng.integers(14, 26)):
                pts["near" if d < 260 else "far"].append((cx + rng.uniform(-h, h), cy + rng.uniform(-h, h), STREET + .03))
            continue
        if d > 950 or rng.random() < .35: continue          # not every street is tree-lined
        e = BLK / 2 - ROAD / 2 + 1.4                        # on the sidewalk, 1.4 m outside the lot line
        for s in np.arange(-e + 4, e - 3, rng.uniform(8, 11)):
            for (x, y) in ((cx + s, cy - e), (cx + s, cy + e), (cx - e, cy + s), (cx + e, cy + s)):
                if abs(x) < 16 and abs(y) < 16: continue
                if math.hypot(x - (-1030.0), y - (-2843.3)) < 40: continue      # keep the S08b close-up on the person clear
                if rng.random() < .8: pts["near" if d < 260 else "far"].append((x, y, STREET + .16))

# GN group: instance TREE_SRC with random yaw and scale
g = D.node_groups.get("GN_Trees")
if g: D.node_groups.remove(g)
g = D.node_groups.new("GN_Trees", "GeometryNodeTree")
g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
N = g.nodes.new; L = g.links.new
gi = N("NodeGroupInput"); go = N("NodeGroupOutput")
m2p = N("GeometryNodeMeshToPoints")
oi = N("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = src; oi.inputs["As Instance"].default_value = True
iop = N("GeometryNodeInstanceOnPoints")
ry = N("FunctionNodeRandomValue"); ry.data_type = "FLOAT_VECTOR"; ry.inputs["Min"].default_value = (0, 0, 0); ry.inputs["Max"].default_value = (0, 0, 6.283); ry.inputs["Seed"].default_value = 3
rs = N("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; [i for i in rs.inputs if i.name == "Min" and i.type == "VALUE"][0].default_value = .65; [i for i in rs.inputs if i.name == "Max" and i.type == "VALUE"][0].default_value = 1.25; rs.inputs["Seed"].default_value = 9
L(gi.outputs[0], m2p.inputs["Mesh"]); L(m2p.outputs[0], iop.inputs["Points"]); L(oi.outputs["Geometry"], iop.inputs["Instance"])
L([o for o in ry.outputs if o.type == "VECTOR"][0], iop.inputs["Rotation"]); L([o for o in rs.outputs if o.type == "VALUE"][0], iop.inputs["Scale"]); L(iop.outputs[0], go.inputs[0])

for k, P in pts.items():
    name = "TREES_" + k
    if name in D.objects: D.objects.remove(D.objects[name])
    me = D.meshes.new(name); me.from_pydata(P, [], []); o = D.objects.new(name, me); col.objects.link(o)
    md = o.modifiers.new("trees", "NODES"); md.node_group = g
    print(name, len(P))
