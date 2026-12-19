import bpy
O=bpy.data.objects
for o in O:
    if o.name.startswith('lib_rus') or o.name in ('SRC_RUSSOLDIER','soldier.fbx'):
        mats=[s.material.name for s in o.material_slots if s.material] if o.type=='MESH' else []
        print('RUS',o.name,o.type,'dims',tuple(round(x,3) for x in o.dimensions),'loc',tuple(round(x,2) for x in o.matrix_world.translation),'nverts',len(o.data.vertices) if o.type=='MESH' else '', mats, 'par', o.parent.name if o.parent else None)
for m in ('MAT_SNOWSUIT','MAT_WETICE','MAT_H_SNOWOUT','MAT_H_CEIL'):
    mm=bpy.data.materials.get(m)
    if mm: print('MAT',m,[ (n.name,n.type) for n in mm.node_tree.nodes])
for n in ('RIFLE_S_BODY','RIFLE_S_PARTS','RIFLE_S'):
    o=O[n]
    for c in [o]+list(o.children_recursive):
        if c.type=='MESH': print('RS',c.name,[s.material.name for s in c.material_slots if s.material])
for n in ('H_LIGHT_WIN','H_LIGHT_LAMP','H_LAMP_SHADE','H_LAMP_BULB','H_CAL_BOARD','H_CEIL','H_SNOWOUT'):
    o=O[n]; print('H',n,o.type,tuple(round(x,3) for x in o.matrix_world.translation), getattr(o.data,'energy',''), getattr(o.data,'type',''), [s.material.name for s in o.material_slots if s.material] if o.type=='MESH' else '')
print('CLIP', O['CAM'].data.clip_start, O['CAM'].data.sensor_fit, O['CAM'].data.sensor_width, tuple(O['CAM'].matrix_basis.translation))
print('STRAP', [m.type for m in O['SIMO_STRAP'].modifiers], [m.type for m in O['SIMO_SUIT'].modifiers])
