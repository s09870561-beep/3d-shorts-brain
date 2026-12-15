# gloves, neck filler, root control, pose helpers
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler
D=bpy.data; sc=bpy.context.scene; CH=D.collections['03_Characters']; a=D.objects['AIRMAN']; r=D.objects['AIRMAN_rig']; hl=D.objects['HELMET']
if 'M_Glove' not in D.materials:
    m=D.materials.new('M_Glove'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=26; ns.inputs['Detail'].default_value=6; L(tc.outputs['Generated'],ns.inputs['Vector']); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.68; cr.color_ramp.elements[0].color=(.045,.026,.016,1); cr.color_ramp.elements[1].color=(.15,.085,.048,1); L(ns.outputs[0],cr.inputs[0]); L(cr.outputs[0],b.inputs['Base Color'])
    mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=.5; mr.inputs[4].default_value=.8; L(ns.outputs[0],mr.inputs[0]); L(mr.outputs[0],b.inputs['Roughness']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.002; L(ns.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    a.data.materials.append(m); k=len(a.data.materials)-1; me=a.data; hv=set()
    for p in me.polygons:
        if me.materials[p.material_index].name=='Material.007' and abs(p.center.x)>.5: p.material_index=k; hv.update(p.vertices)
    for i in hv: me.vertices[i].co+=me.vertices[i].normal*.0055
    me=D.meshes.new('NECK'); bm=bmesh.new(); segs=28; rings=[(1.44,.085,.068,.085),(1.50,.078,.064,.075),(1.56,.072,.062,.06),(1.62,.070,.062,.04),(1.68,.070,.062,.03)]; vs=[[bm.verts.new((math.cos(t*2*math.pi/segs)*rx*(1+.035*math.sin(t*5+z*90)),cy+math.sin(t*2*math.pi/segs)*ry*(1+.035*math.sin(t*5+z*90)),z)) for t in range(segs)] for z,rx,ry,cy in rings]
    for i in range(len(rings)-1):
        for t in range(segs): bm.faces.new((vs[i][t],vs[i][(t+1)%segs],vs[i+1][(t+1)%segs],vs[i+1][t]))
    bm.to_mesh(me); bm.free(); nk=D.objects.new('NECK',me); CH.objects.link(nk); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    nk.parent=r; g1=nk.vertex_groups.new(name='Neck'); g2=nk.vertex_groups.new(name='Spine2'); g3=nk.vertex_groups.new(name='Head')
    for v in me.vertices: z=v.co.z; (g2 if z<1.47 else g1 if z<1.6 else g3).add([v.index],1,'REPLACE')
    md=nk.modifiers.new('arm','ARMATURE'); md.object=r
root=D.objects.get('AIRMAN_ROOT')
if not root:
    root=D.objects.new('AIRMAN_ROOT',None); CH.objects.link(root); root.empty_display_size=.4; r.parent=root; r.location=(0,-.06,-1.0)
