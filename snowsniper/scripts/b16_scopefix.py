"""Scope anchors from the mesh. b3 guessed SCOPE_EYEPIECE (y -0.82) and SCOPE_LENS (y -0.52) in rifle-local space,
but the PU scope of this Mosin pack is a short tube over the receiver: about y -1.00 (eyepiece) to -0.84 (objective),
centre z ~0.075. The old LENS anchor floated 30 cm forward over the bare barrel, so the glint, LENS_E and the S11
frost macro sat on nothing. Measures the tube per scoped rifle and moves both anchors onto its ends.
Run after b3; then re-run b12 (frost), b13 (LENS_E), b8 (enemy + shooting lane)."""
import bpy
from mathutils import Vector, Matrix

O = bpy.data.objects


def world(o):
    if o.parent is None:
        return o.matrix_basis.copy()
    return world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis


def set_local(child, parent, local):
    """Put child at rifle-local `local` (world = parent @ mpi @ basis)."""
    child.matrix_basis = child.matrix_parent_inverse.inverted() @ Matrix.Translation(local)


for rn in ('RIFLE_SCOPE', 'RIFLE_E'):
    rs = O[rn]
    Ri = world(rs).inverted()
    tube = []
    for c in rs.children_recursive:
        if c.type != 'MESH' or c.name.startswith(('SCOPE_FROST', 'LENS_')):
            continue
        M = Ri @ world(c)
        for v in c.data.vertices:
            p = M @ v.co
            if p.z > 0.050 and abs(p.x) < 0.045 and -1.15 < p.y < -0.6:
                tube.append(p)
    if len(tube) < 50:
        print('b16', rn, 'no tube found', len(tube))
        continue
    y0 = min(p.y for p in tube)
    y1 = max(p.y for p in tube)
    end0 = [p for p in tube if p.y < y0 + 0.012]
    end1 = [p for p in tube if p.y > y1 - 0.012]
    zc0 = (min(p.z for p in end0) + max(p.z for p in end0)) / 2
    zc1 = (min(p.z for p in end1) + max(p.z for p in end1)) / 2
    xc0 = (min(p.x for p in end0) + max(p.x for p in end0)) / 2
    xc1 = (min(p.x for p in end1) + max(p.x for p in end1)) / 2
    ep = Vector((xc0, y0 - 0.002, zc0))
    lp = Vector((xc1, y1 + 0.002, zc1))
    set_local(O[rn + '_SCOPE_EYEPIECE'], rs, ep)
    set_local(O[rn + '_SCOPE_LENS'], rs, lp)
    print('b16', rn, 'eyepiece', tuple(round(v, 4) for v in ep), 'lens', tuple(round(v, 4) for v in lp),
          'r', round((max(p.z for p in end1) - min(p.z for p in end1)) / 2, 4))
print('b16 ok')
