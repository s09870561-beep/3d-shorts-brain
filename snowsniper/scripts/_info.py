import bpy
from mathutils import Vector
O=bpy.data.objects
print('NAMES', sorted(n for n in O.keys() if not n.startswith(('fir','FIR','TREE_','Tree','tree'))))
arm=O['SIMO_RIG']
for b in ('eye_l_011','eye_r_013','head_07','jaw_09'):
    pb=arm.pose.bones.get(b)
    if pb:
        print('BONE',b,'head',tuple(round(x,3) for x in arm.matrix_world@pb.head),'tail',tuple(round(x,3) for x in arm.matrix_world@pb.tail))
print('VG', [g.name for g in O['SIMO_BODY'].vertex_groups if 'eye' in g.name.lower() or 'lid' in g.name.lower()][:20])
print('SK', [k.name for k in (O['SIMO_BODY'].data.shape_keys.key_blocks if O['SIMO_BODY'].data.shape_keys else [])])
for n in ('RIFLE_E','RIFLE_E_SCOPE_LENS','RIFLE_E_SCOPE_EYEPIECE','RIFLE_E_EYE','LENS_E','ENEMY_RIG','ENEMY_ROOT','ENEMY_HAT','RIFLE_SCOPE','GLINT_E','GLINT_S'):
    o=O.get(n)
    if o: print('OBJ',n,o.type,tuple(round(x,3) for x in o.matrix_world.translation),'par',o.parent.name if o.parent else None, 'dims', tuple(round(x,3) for x in o.dimensions))
cols={c.name:len(c.objects) for c in bpy.data.collections}
print('COLS',cols)
for c in bpy.data.collections:
    if 'back' in c.name.lower() or 'wide' in c.name.lower() or 'forest' in c.name.lower():
        print('COL',c.name,[o.name for o in c.objects][:30])
