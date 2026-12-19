import bpy
from mathutils import Vector
O=bpy.data.objects
def world(o):
    if o.parent is None: return o.matrix_basis.copy()
    return world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis
for o in O:
    if o.name.startswith('lib_rus') and o.type=='MESH':
        M=world(o); vs=[M@v.co for v in o.data.vertices]
        lo=Vector((min(v.x for v in vs),min(v.y for v in vs),min(v.z for v in vs))); hi=Vector((max(v.x for v in vs),max(v.y for v in vs),max(v.z for v in vs)))
        print('P',o.name[:40],'lo',tuple(round(x,2) for x in lo),'hi',tuple(round(x,2) for x in hi), [ (s.material.name, [n.type for n in s.material.node_tree.nodes if n.type=='TEX_IMAGE'] ) for s in o.material_slots if s.material])
