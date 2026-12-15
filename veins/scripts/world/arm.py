# Veins v2 "Zack world": cut the left arm out of the CC0 Human Base Meshes realistic male.
# Run inside Blender (MCP): exec(open(r"D:\3d shorts\veins\scripts\world\arm.py").read())
import bpy, bmesh, numpy as np
from mathutils import Vector

SRC = "GEO-body_male_realistic"
LEVEL = 3  # multires level baked into the arm (close-ups need it)

def build_arm():
    src = bpy.data.objects[SRC]
    mr = src.modifiers[0]
    mr.levels = LEVEL
    dg = bpy.context.evaluated_depsgraph_get()
    ev = src.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, depsgraph=dg)
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()

    # upper-arm axis, shoulder -> elbow (object space, measured from slices)
    sh = Vector((0.205, -0.03, 1.38)); el = Vector((0.290, -0.03, 1.07))
    ax = (el - sh).normalized()
    p0 = sh + ax * ((1.19 - sh.z) / ax.z)  # cut ~13 cm above the elbow crease
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p0, plane_no=ax, clear_inner=True)  # clear_inner drops the -normal (shoulder) side

    # keep only the island containing the fingertip
    bm.verts.ensure_lookup_table()
    HAND = Vector((0.425, -0.112, 0.712))  # measured left fingertip (level 0)
    tip = min(bm.verts, key=lambda v: (v.co - HAND).length)
    seen = {tip}; stack = [tip]
    while stack:
        v = stack.pop()
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in seen:
                seen.add(w); stack.append(w)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in seen], context='VERTS')
    # cap the cut so the arm is closed (cap is out of frame, but keeps normals/booleans sane)
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        res = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bm.to_mesh(me); bm.free()
    me.name = "ARM_mesh"
    for p in me.polygons: p.use_smooth = True

    old = bpy.data.objects.get("ARM")
    if old: bpy.data.objects.remove(old, do_unlink=True)
    arm = bpy.data.objects.new("ARM", me)
    bpy.data.collections["01_Arm"].objects.link(arm)
    arm.matrix_world = src.matrix_world.copy()
    src.hide_set(True); src.hide_render = True
    return arm, p0, ax

arm, cut_p, cut_ax = build_arm()
print("ARM verts", len(arm.data.vertices), "faces", len(arm.data.polygons), "dims", tuple(round(d, 3) for d in arm.dimensions))
