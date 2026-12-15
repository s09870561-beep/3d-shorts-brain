"""#3 World life: parked/driving 1960s cars, trees, washing line, West-street pedestrians."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math, random
from mathutils import Vector, Matrix
random.seed(1961)
O = bpy.data.objects
WL = coll("WorldLife")

def group_top(top_name, new_name):
    top = O[top_name]; top.name = new_name
    for o in [top] + list(top.children_recursive):
        for c in list(o.users_collection): c.objects.unlink(o)
        WL.objects.link(o)
    return top

def ground(top, z=0.0):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in top.children_recursive if o.type == 'MESH' for c in o.bound_box]
    top.location.z += z - min(p.z for p in pts)

def dup(top, name):
    n = top.copy(); WL.objects.link(n); n.name = name; m = {top: n}
    for o in top.children_recursive:
        c = o.copy(); WL.objects.link(c); m[o] = c
    for o, c in m.items():
        if o.parent in m: c.parent = m[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    return n

def recolor(top, col):
    for o in top.children_recursive:
        if o.type != 'MESH': continue
        for s in o.material_slots:
            m = s.material
            if not m or "wheel" in o.name.lower() or "glass" in m.name.lower(): continue
            s.link = 'OBJECT'
            nm = m.copy(); s.material = nm
            b = next((x for x in nm.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
            if b and not b.inputs['Base Color'].is_linked:
                b.inputs['Base Color'].default_value = (*col, 1)
            elif b:
                mul = nm.node_tree.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
                nm.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket, mul.inputs[6]); mul.inputs[7].default_value = (*col, 1)
                nm.node_tree.links.new(mul.outputs[2], b.inputs['Base Color'])

# ---------------- cars
vw = group_top("Sketchfab_model", "Car_VW_A")             # beetle: long axis Y
tr = group_top("Sketchfab_model.001", "Car_Trabant_A")    # trabant: long axis X
vw.rotation_euler.z = math.radians(90); ground(vw); vw.location.x, vw.location.y = (-48.0, -1.6)
tr.rotation_euler.z = 0.0; ground(tr); tr.location.x, tr.location.y = (44.0, 4.5)
vw2 = dup(vw, "Car_VW_B"); vw2.location = (-62.0, -1.6, vw.location.z); recolor(vw2, (0.95, 0.55, 0.25))
vw3 = dup(vw, "Car_VW_C"); vw3.location = (-14.5, -1.6, vw.location.z); recolor(vw3, (0.9, 0.85, 0.75))
tr2 = dup(tr, "Car_Trabant_B"); tr2.location = (52.0, 4.5, tr.location.z); recolor(tr2, (0.55, 0.75, 0.85))
# one beetle drives through the opening shots (West street, toward camera-left)
vw.location = (-5.0, -1.6, vw.location.z); vw.keyframe_insert("location", frame=1)
vw.location = (-75.0, -1.6, vw.location.z); vw.keyframe_insert("location", frame=C("breakin"))
set_interp(vw, 'LINEAR')
for w in [o for o in vw.children_recursive if o.name.lower().startswith("wheel") and o.type != 'MESH']:
    d = w.driver_add("rotation_euler", 0).driver; d.expression = "frame*0.45"

# ---------------- trees (Poly Haven model imported separately -> 'Tree_*'), fallback stylized trees
TM_leaf = mat("Z_Leaves", (0.32, 0.62, 0.25), 0.7); TM_bark = mat("Z_Bark", (0.35, 0.22, 0.14), 0.8)
def toon_tree(x, y, s=1.0):
    t = box("TreeTrunk", -0.15 * s, 0.15 * s, -0.15 * s, 0.15 * s, 0, 2.6 * s, TM_bark, WL); t.location = (x, y, 0)
    for k in range(3):
        me = bpy.data.meshes.new("Crown"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.3 * s)
        for v in bm.verts: v.co *= 1 + 0.12 * math.sin(v.co.x * 5 + k)
        bm.to_mesh(me); bm.free(); me.materials.append(TM_leaf)
        for p in me.polygons: p.use_smooth = True
        c = bpy.data.objects.new("TreeCrown", me); WL.objects.link(c)
        c.location = (x + random.uniform(-0.5, 0.5) * s, y + random.uniform(-0.4, 0.4) * s, (2.9 + k * 0.6) * s)
        c.scale = (1 - k * 0.2,) * 3
import bmesh
for x in (-70, -54, -38, -18):
    toon_tree(x, -2.6, random.uniform(0.9, 1.2))
for x in (24, 31, 58):
    toon_tree(x, 6.5, random.uniform(0.8, 1.0))

# ---------------- washing line in the East yard
rope = mat("Z_Rope", (0.85, 0.82, 0.75), 0.8)
for x in (25.5, 33.5):
    box("LinePole", x - 0.05, x + 0.05, 5.95, 6.05, 0, 2.2, TM_bark, WL)
box("LineRope", 25.5, 33.5, 5.99, 6.01, 2.1, 2.12, rope, WL)
cloth_cols = [(0.95, 0.95, 0.92), (0.55, 0.75, 0.95), (0.95, 0.6, 0.55), (0.95, 0.9, 0.55), (0.7, 0.9, 0.7)]
x = 26.0
while x < 33.0:
    w = random.uniform(0.4, 0.9); h = random.uniform(0.5, 0.9)
    c = box("Laundry", x, x + w, 5.97, 6.03, 2.1 - h, 2.1, mat(f"Z_Cloth{len(cloth_cols)}", random.choice(cloth_cols), 0.9), WL)
    sway = c.driver_add("rotation_euler", 0).driver; sway.expression = f"0.08*sin(frame*0.07+{x:.1f})"
    x += w + random.uniform(0.15, 0.4)
bpy.ops.wm.save_mainfile()
print("world life ok")
