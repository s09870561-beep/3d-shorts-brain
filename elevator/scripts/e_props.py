"""Zero-g props in the cab: mug (+coffee blob), phone, 3 paper sheets drifting/tumbling during the fall shots.
Motion uses a loop-continuous clock so S12 -> S1 matches."""
import bpy, math, random, bmesh
from mathutils import Vector, Matrix, Euler
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data; sc = bpy.context.scene; END = sc.frame_end
PC = clear_coll("Props")
rig = D.objects["CarRig"]
def take(root_name, new_name):
    r = D.objects[root_name]
    for o in [r] + list(r.children_recursive):
        for c in list(o.users_collection): c.objects.unlink(o)
        PC.objects.link(o)
    # wrap in an empty at the object's bbox centre so we can rotate it about its middle
    pts = [o.matrix_world @ Vector(v) for o in [r] + list(r.children_recursive) if o.type == 'MESH' for v in o.bound_box]
    cen = sum(pts, Vector()) / len(pts)
    e = D.objects.new(new_name, None); PC.objects.link(e); e.location = cen
    bpy.context.view_layer.update()
    mw = r.matrix_world.copy(); r.parent = e; r.matrix_parent_inverse = e.matrix_world.inverted(); r.matrix_world = mw
    return e
mug = take("Sketchfab_model", "Prop_Mug")
phone = take("Sketchfab_model.004", "Prop_Phone")
M_PAPER = mat("E_Paper", (0.92, 0.92, 0.9), 0.7)
papers = []
for i in range(3):
    me = D.meshes.new(f"Paper{i}"); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=4, y_segments=5, size=0.5); bm.to_mesh(me); bm.free()
    p = D.objects.new(f"Prop_Paper{i}", me); PC.objects.link(p); me.materials.append(M_PAPER)
    p.scale = (0.21, 0.297, 1)
    sd = p.modifiers.new("bend", 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.angle = math.radians(25 + 15 * i); sd.deform_axis = 'Y'
    sol = p.modifiers.new("sol", 'SOLIDIFY'); sol.thickness = 0.002
    papers.append(p)
props = [mug, phone] + papers
random.seed(21)
SHOW = [(1, 99), (175, 570), (1218, END)]
def vis(f): return any(a <= f <= b for a, b in SHOW)
def vclock(f): return f if f < 1218 else f - END - 0.0   # S12 end (END) == S1 start (~0)
spots = [(-0.62, -0.45, 1.55), (0.62, -0.35, 1.25), (-0.55, 0.55, 2.0), (0.55, 0.45, 1.9), (0.1, -0.6, 2.25)]
params = [(random.uniform(0.6, 1.2), random.uniform(0, 6.28), random.uniform(0.012, 0.025)) for _ in props]
for o, sp, (sr, ph, rs) in zip(props, spots, params):
    o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4)
    for f in range(1, END + 1):
        v = vclock(f)
        o.location = (sp[0] + 0.08 * math.sin(v * 0.021 * sr + ph), sp[1] + 0.06 * math.cos(v * 0.017 * sr + ph), sp[2] + 0.10 * math.sin(v * 0.013 * sr + ph * 2))
        o.rotation_euler = (v * rs + ph, v * rs * 0.7, v * rs * 0.45 + ph)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        hide = not vis(f)
        o.hide_render = hide; o.keyframe_insert("hide_render", frame=f)
    set_interp(o, 'LINEAR'); set_interp(o, 'CONSTANT', path="hide_render")
    for c in o.children_recursive:
        c.hide_render = False
# children follow the parent's hide via driver-free approach: mirror keys
for o in props:
    for c in o.children_recursive:
        c.animation_data_clear()
        for f in range(1, END + 1):
            if f == 1 or vis(f) != vis(f - 1):
                c.hide_render = not vis(f); c.keyframe_insert("hide_render", frame=f)
        set_interp(c, 'CONSTANT', path="hide_render")
print("props:", [o.name for o in props])
