"""Upgrade mannequins -> stylized characters (keeps existing rig/animation)."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, bmesh, math, random
random.seed(9)
O = bpy.data.objects
PP = bpy.data.collections["People"]
EYE = mat("Eye", (0.03, 0.03, 0.035), 0.2)
EYEW = mat("EyeWhite", (0.95, 0.95, 0.93), 0.3)
HAIRS = [mat("Hair_Black", (0.03, 0.025, 0.02), 0.5), mat("Hair_Brown", (0.16, 0.08, 0.04), 0.5),
         mat("Hair_Blonde", (0.75, 0.55, 0.28), 0.5), mat("Hair_Grey", (0.45, 0.44, 0.42), 0.5)]
BELT = mat("Belt", (0.08, 0.06, 0.05), 0.4)
COLLAR = mat("Collar", (0.92, 0.9, 0.86), 0.6)

def sphere(name, r, m, parent, loc, scale=(1, 1, 1), half=False, seg=20):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=r)
    if half:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -r * 0.15], context='VERTS')
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    o = bpy.data.objects.new(name, me); PP.objects.link(o); o.parent = parent; o.location = loc; o.scale = scale
    return o

def torus(name, R, r, m, parent, loc, scale=(1, 1, 1)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_circle(bm, segments=20, radius=R)
    bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new(name, me); PP.objects.link(o); o.parent = parent; o.location = loc; o.scale = scale
    sk = o.modifiers.new("t", 'SCREW') if False else None
    sol = o.modifiers.new("w", 'WIREFRAME'); sol.thickness = r * 2
    return o

roots = [o for o in PP.objects if o.type == 'EMPTY' and o.parent is None and (o.name + "_neck") in O and not o.name.startswith("Family")]
for root in roots:
    n = root.name
    head_j = O[n + "_neck"]; spine = O[n + "_spine"]
    head = O[n + "_head"]
    # smoother, slightly larger head
    me = head.data; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    head.location = (0, 0, 0.13); head.scale = (0.118, 0.112, 0.135)
    # face (character faces +X)
    for s in (-1, 1):
        sphere(f"{n}_eyeW", 0.026, EYEW, head_j, (0.098, s * 0.042, 0.15), (0.6, 1, 1.15))
        sphere(f"{n}_eye", 0.016, EYE, head_j, (0.112, s * 0.042, 0.15), (0.6, 1, 1.15))
        sphere(f"{n}_ear", 0.03, bpy.data.materials["Skin"], head_j, (0.0, s * 0.112, 0.13), (0.6, 0.35, 1))
    sphere(f"{n}_nose", 0.022, bpy.data.materials["Skin"], head_j, (0.125, 0, 0.115), (1.1, 0.8, 1.2))
    has_cap = (n + "_cap") in O
    if not has_cap:
        sphere(f"{n}_hair", 0.125, random.choice(HAIRS), head_j, (-0.012, 0, 0.155), (1.0, 1.0, 1.0), half=True)
    else:
        cap = O[n + "_cap"]; cap.scale = (1.25, 1.1, 1.0); cap.location = (0.0, 0, 0.235)
    # collar + belt
    sphere(f"{n}_collar", 0.105, COLLAR if not n.startswith(("Guard", "Soldier")) else bpy.data.materials[n + "_Top"], spine, (0, 0, 0.6), (0.8, 1.15, 0.35))
    sphere(f"{n}_belt", 0.155, BELT, spine, (0, 0, 0.03), (0.86, 1.22, 0.22))
    if n.startswith(("Guard", "Soldier")):
        strap = box(f"{n}_strap", -0.02, 0.02, -0.04, 0.04, -0.33, 0.33, BELT, PP); strap.parent = spine
        strap.location = (0.13, 0, 0.32); strap.rotation_euler = (math.radians(35), 0, 0)
    # sleeves/legs read better with slightly slimmer, smoother limbs
    for part in ("uarmL", "uarmR", "farmL", "farmR"):
        o = O.get(f"{n}_{part}")
        if o: o.scale = (0.9, 0.9, 1.0)
bpy.ops.wm.save_mainfile()
print("characters upgraded:", len(roots))
