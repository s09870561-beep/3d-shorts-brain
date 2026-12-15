"""Hand-dug look: rough displaced cutter shapes revealed by the animated box cutters (GN Mesh Boolean Intersect)."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, bmesh, math
from mathutils import Vector, noise
sc = bpy.context.scene
O = bpy.data.objects
K = bpy.data.collections["Cutters"]

# full world extents of each dig (x0,x1,y0,y1,z0,z1) and roughness amplitude
SPECS = {
    "Cut_ShaftW": ((-31.45, -29.95), (-1.3, 1.32), (-9.85, -3.05), 0.10),
    "Cut_Stub":   ((-30.25, -25.6), (-1.2, 1.12), (-6.25, -5.05), 0.09),
    "Cut_Tunnel": ((-31.05, 36.45), (-1.1, 1.06), (-9.72, -8.56), 0.08),
    "Cut_ShaftE": ((35.55, 36.95), (-1.4, 1.32), (-8.8, 0.2), 0.10),
}
STEP = 0.16


def rough_box(name, xr, yr, zr, amp):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((xr[0] if v.co.x < 0 else xr[1], yr[0] if v.co.y < 0 else yr[1], zr[0] if v.co.z < 0 else zr[1]))
    # subdivide to ~STEP spacing per axis
    ex = [xr[1] - xr[0], yr[1] - yr[0], zr[1] - zr[0]]
    cuts = max(int(max(ex) / STEP), 1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); K.objects.link(o)
    # remesh to uniform grid then displace outward along normals with fractal noise
    rm = o.modifiers.new("remesh", 'REMESH'); rm.mode = 'SHARP'; rm.octree_depth = 0
    rm.mode = 'VOXEL'; rm.voxel_size = STEP; rm.use_smooth_shade = False
    dg = bpy.context.evaluated_depsgraph_get()
    eo = o.evaluated_get(dg); nm = bpy.data.meshes.new_from_object(eo)
    o.modifiers.clear(); old = o.data; o.data = nm; bpy.data.meshes.remove(old)
    nm.name = name
    for v in nm.vertices:
        p = v.co
        if p.y < yr[0] + 0.05:          # keep the camera-side face flat (it is outside the ground anyway)
            continue
        big = noise.fractal(p * 0.85, 0.55, 2.0, 3)          # chunky gouges
        small = noise.noise(p * 4.5) * 0.35                   # crumbly detail
        v.co = p + v.normal * (0.04 + amp * 2.2 * (big + small))
    o.display_type = 'WIRE'; o.hide_render = True
    return o


def gn_dig(name, rough, boxcut):
    ng = bpy.data.node_groups.new(name + "_GN", 'GeometryNodeTree')
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, Lk = ng.nodes, ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    a = N.new('GeometryNodeObjectInfo'); a.transform_space = 'RELATIVE'; a.inputs['Object'].default_value = rough
    b = N.new('GeometryNodeObjectInfo'); b.transform_space = 'RELATIVE'; b.inputs['Object'].default_value = boxcut
    mb = N.new('GeometryNodeMeshBoolean'); mb.operation = 'INTERSECT'
    try: mb.solver = 'EXACT'
    except Exception: pass
    Lk.new(a.outputs['Geometry'], mb.inputs[1]); Lk.new(b.outputs['Geometry'], mb.inputs[1])
    Lk.new(mb.outputs[0], go.inputs[0])
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); K.objects.link(o)
    m = o.modifiers.new("dig", 'NODES'); m.node_group = ng
    o.display_type = 'WIRE'; o.hide_render = True
    return o


for cname, (xr, yr, zr, amp) in SPECS.items():
    for old in (f"Rough_{cname}", f"Dig_{cname}"):
        if old in O: bpy.data.objects.remove(O[old], do_unlink=True)
    r = rough_box(f"Rough_{cname}", xr, yr, zr, amp)
    d = gn_dig(f"Dig_{cname}", r, O[cname])
    for gname in ("Ground", "Street_West", "DeathStrip", "Yard_East"):
        g = O[gname]
        for mdf in g.modifiers:
            if mdf.type == 'BOOLEAN' and mdf.name == "Cut_" + cname:
                mdf.object = d; mdf.use_self = True; mdf.use_hole_tolerant = True
    print(cname, len(r.data.polygons), "faces")

for f in (330, 420, 560, 760, 900, 1000):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    print(f, len(O["Ground"].evaluated_get(dg).data.vertices))
bpy.ops.wm.save_mainfile()
print("rough dig ok")
