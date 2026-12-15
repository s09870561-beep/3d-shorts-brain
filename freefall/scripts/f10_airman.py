"""Airman upgrade: quads+subsurf, finger bones, leather gloves and boots, linen weave, metal buckles, WIND modifier, scarf/strap tails/hose ribbons. Safe to rerun."""
import bpy, bmesh, math, random, numpy as np
from mathutils import Vector, Matrix
D=bpy.data; sc=bpy.context.scene; a=D.objects['AIRMAN']; r=D.objects['AIRMAN_rig']; me=a.data; CH=D.collections['03_Characters']; FX=D.collections['06_FX']
mi={m.name:i for i,m in enumerate(me.materials)}
first='rest' not in me.attributes
if first:
    keep={p.index for p in me.polygons}
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.join_triangles(bm,faces=bm.faces,cmp_seam=False,cmp_sharp=False,cmp_uvs=True,cmp_materials=True,angle_face_threshold=math.radians(35),angle_shape_threshold=math.radians(50)); bm.to_mesh(me); bm.free(); print('faces',len(me.polygons))
    # fingers bone
    vl=bpy.context.view_layer; win=bpy.context.window_manager.windows[0]; area=next(x for x in win.screen.areas if x.type=='VIEW_3D'); reg=next(x for x in area.regions if x.type=='WINDOW'); hv=r.hide_viewport; r.hide_viewport=False; r.hide_set(False)
    for o in list(vl.objects.selected): o.select_set(False)
    vl.objects.active=r; r.select_set(True)
    with bpy.context.temp_override(window=win,area=area,region=reg,active_object=r,object=r,selected_objects=[r]):
        bpy.ops.object.mode_set(mode='EDIT'); eb=r.data.edit_bones
        for sd,x in(('L',1),('R',-1)): b=eb.new('Fingers.'+sd); b.head=(.637*x,.115,.975); b.tail=(.72*x,.105,.90); b.parent=eb['Hand.'+sd]; b.align_roll(Vector((0,-1,0)))
        bpy.ops.object.mode_set(mode='OBJECT')
    for sd,x in(('L',1),('R',-1)):
        g=a.vertex_groups.new(name='Fingers.'+sd); hg=a.vertex_groups['Hand.'+sd]
        for v in me.vertices:
            X=v.co.x*x
            if X<.60: continue
            w=min(1,max(0,(X-.618)/.035)); w=w*w*(3-2*w)
            if v.co.y<.078: w*=.35
            cur=next((q.weight for q in v.groups if q.group==hg.index),0); g.add([v.index],cur*w,'REPLACE'); hg.add([v.index],cur*(1-w),'REPLACE')
    # gauntlet cuff
    for v in me.vertices:
        X=abs(v.co.x)
        if X>.53 and any(1 for q in v.groups if a.vertex_groups[q.group].name.startswith(('Hand','ForeArm'))): v.co+=v.normal*.015*max(0,1-(X-.535)/.05) if X>.537 else Vector((0,0,0))
    V=np.array([v.co[:] for v in me.vertices]); at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',V.ravel())
V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)
# masks
vm=np.zeros((len(V),3))                                  # cloth, harness, glove
for p in me.polygons:
    n=me.materials[p.material_index].name; k=0 if n=='Material.002' else 1 if n=='Material.003' else 2
    for v in p.vertices: vm[v,k]=1
hi=np.nonzero(vm[:,1])[0]
from mathutils.kdtree import KDTree
kd=KDTree(len(hi)); [kd.insert(V[i],int(i)) for i in hi]; kd.balance(); d=np.array([kd.find(q)[2] for q in V]); z=V[:,2]; x=abs(V[:,0]); ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
cloth=ss(.004,.07,d)*(vm[:,0]>0)*ss(.44,.56,z)*(1-ss(.50,.55,x)*(z<1.15)); boot=(vm[:,0]>0)*(z<.46)*(x<.45)
for n,val in(('cloth',cloth),('boot',boot.astype(float))):
    at=me.attributes.get(n) or me.attributes.new(n,'FLOAT','POINT'); at.data.foreach_set('value',val)
uv=me.uv_layers.get('BOX') or me.uv_layers.new(name='BOX'); me.uv_layers['UVMap'].active_render=True; me.uv_layers.active=me.uv_layers['UVMap']
for p in me.polygons:
    n=p.normal; k=max(range(3),key=lambda i:abs(n[i])); ij=((1,2),(0,2),(0,1))[k]
    for l in p.loop_indices: c=me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv=(c[ij[0]],c[ij[1]])
for p in me.polygons: p.use_smooth=True
# ------------------------------------------------ materials
def imgs(m): return {('d' if 'diff' in n.image.name.lower() or 'col' in n.image.name.lower() else 'n' if 'nor' in n.image.name.lower() else 'r' if 'rough' in n.image.name.lower() else n.image.name):n.image for n in D.materials[m].node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
LE,LI=imgs('brown_leather'),imgs('rough_linen'); print(LE.keys(),LI.keys())
def mixc(nt,f,A,B,bt='MIX'):
    n=nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=bt; I=[i for i in n.inputs if i.type=='RGBA']
    for s,v in((n.inputs[0],f),(I[0],A),(I[1],B)):
        if isinstance(v,(int,float,tuple)): s.default_value=v
        else: nt.links.new(v,s)
    return next(o for o in n.outputs if o.type=='RGBA')
def M(nt,op,A,B=0.,C=None,cl=False):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=cl
    for i,v in enumerate((A,B,C)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: nt.links.new(v,n.inputs[i])
    return n.outputs[0]
def boxtex(nt,im,scale,cs):
    u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='BOX'; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; nt.links.new(u.outputs[0],mp.inputs[0]); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; im.colorspace_settings.name=cs; nt.links.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
def attr(nt,n): x=nt.nodes.new('ShaderNodeAttribute'); x.attribute_name=n; return x
def leather(name,tint,sc_=5.,rough=(.38,.72)):
    m=D.materials.get(name) or D.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); L(b.outputs[0],o.inputs[0])
    h_=N('ShaderNodeHueSaturation'); h_.inputs['Saturation'].default_value=.55; L(boxtex(nt,LE['d'],sc_,'sRGB'),h_.inputs['Color']); c=mixc(nt,1.,h_.outputs[0],tint,'MULTIPLY'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=19; ns.inputs['Detail'].default_value=5; L(attr(nt,'rest').outputs['Vector'],ns.inputs['Vector']); w=M(nt,'MULTIPLY',M(nt,'SUBTRACT',ns.outputs[0],.52,cl=True),3.2,cl=True)
    L(mixc(nt,w,c,mixc(nt,1.,c,(2.2,1.9,1.6,1),'MULTIPLY')),b.inputs['Base Color'])      # worn, paler patches
    mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value,mr.inputs[4].default_value=rough; L(boxtex(nt,LE['r'],sc_,'Non-Color'),mr.inputs[0]); L(mr.outputs[0],b.inputs['Roughness'])
    nm=N('ShaderNodeNormalMap'); nm.uv_map='BOX'; nm.inputs[0].default_value=1.; L(boxtex(nt,LE['n'],sc_,'Non-Color'),nm.inputs['Color']); wr=N('ShaderNodeTexNoise'); wr.inputs['Scale'].default_value=38; wr.inputs['Detail'].default_value=3; wr.inputs['Distortion'].default_value=1.2; L(attr(nt,'rest').outputs['Vector'],wr.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.004; L(wr.outputs[0],bp.inputs['Height']); L(nm.outputs[0],bp.inputs['Normal']); L(bp.outputs[0],b.inputs['Normal']); return m
leather('M_Glove',(.46,.44,.40,1))
for n in('Material.002','Material.003'):
    nt=D.materials[n].node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); tx=next(x for x in nt.nodes if x.type=='TEX_IMAGE' and 'baseColor' in x.image.name)
    for x in list(nt.nodes):
        if x not in(b,tx) and x.type!='OUTPUT_MATERIAL': nt.nodes.remove(x)
    N=nt.nodes.new; L=nt.links.new; hs=N('ShaderNodeSeparateColor'); hs.mode='HSV'; L(tx.outputs[0],hs.inputs[0]); bt=attr(nt,'boot').outputs['Fac']; notb=M(nt,'SUBTRACT',1.,bt)
    metal=M(nt,'MULTIPLY',M(nt,'MULTIPLY',M(nt,'SUBTRACT',hs.outputs[2],.50),9.,cl=True),M(nt,'MULTIPLY',M(nt,'SUBTRACT',.20,hs.outputs[1]),14.,cl=True),cl=True); metal=M(nt,'MULTIPLY',metal,notb)
    col=mixc(nt,1.,tx.outputs[0],(1.12,1.02,.86,1),'MULTIPLY'); lin=M(nt,'ADD',M(nt,'MULTIPLY',boxtex(nt,LI['r'],7.,'Non-Color'),.35),.80); g=N('ShaderNodeCombineColor'); [L(lin,g.inputs[i]) for i in range(3)]; col=mixc(nt,1.,col,g.outputs[0],'MULTIPLY')
    h_=N('ShaderNodeHueSaturation'); h_.inputs['Saturation'].default_value=.5; L(boxtex(nt,LE['d'],4.,'sRGB'),h_.inputs['Color']); le=mixc(nt,1.,h_.outputs[0],(.22,.205,.185,1),'MULTIPLY'); col=mixc(nt,M(nt,'MULTIPLY',bt,.92),col,le); col=mixc(nt,metal,col,(.42,.41,.38,1)); ao=N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.12; ao.samples=6; L(mixc(nt,.45,col,mixc(nt,1.,col,ao.outputs[0],'MULTIPLY')),b.inputs['Base Color'])
    L(metal,b.inputs['Metallic']); ro=M(nt,'ADD',M(nt,'MULTIPLY',metal,-.50),M(nt,'ADD',M(nt,'MULTIPLY',bt,-.22),.86)); L(ro,b.inputs['Roughness']); b.inputs['Sheen Weight'].default_value=.12 if 'Sheen Weight' in b.inputs else 0
    nm=N('ShaderNodeNormalMap'); nm.uv_map='BOX'; nm.inputs[0].default_value=.8; L(mixc(nt,bt,boxtex(nt,LI['n'],7.,'Non-Color'),boxtex(nt,LE['n'],4.,'Non-Color')),nm.inputs['Color'])
    wr=N('ShaderNodeTexNoise'); wr.inputs['Scale'].default_value=15; wr.inputs['Detail'].default_value=4; wr.inputs['Distortion'].default_value=1.6; L(attr(nt,'rest').outputs['Vector'],wr.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.012; L(wr.outputs[0],bp.inputs['Height']); L(nm.outputs[0],bp.inputs['Normal'])
    b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.35; b2.inputs['Distance'].default_value=.003; L(tx.outputs[0],b2.inputs['Height']); L(bp.outputs[0],b2.inputs['Normal']); L(b2.outputs[0],b.inputs['Normal'])
# ------------------------------------------------ WIND (geometry nodes)
class GN:
    def __init__(s,name,ins):
        g=D.node_groups.get(name); 
        if g: D.node_groups.remove(g)
        s.g=g=D.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        for n,t,v in ins:
            k=g.interface.new_socket(name=n,in_out='INPUT',socket_type=t)
            if v is not None: k.default_value=v
        g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); s.N,s.L=g.nodes,g.links; s.i=s.N.new('NodeGroupInput'); s.o=s.N.new('NodeGroupOutput')
    def n(s,t,inp={},**kw):
        x=s.N.new(t)
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in inp.items(): s.set(x.inputs[k],v)
        return x
    def set(s,k,v):
        if hasattr(v,'is_output'): s.L.new(v,k)
        else: k.default_value=v
    def m(s,op,A,B=0.,C=None):
        x=s.N.new('ShaderNodeMath'); x.operation=op
        for i,v in enumerate((A,B,C)):
            if v is not None: s.set(x.inputs[i],v)
        return x.outputs[0]
    def v(s,op,A,B=None,S=None):
        x=s.N.new('ShaderNodeVectorMath'); x.operation=op; s.set(x.inputs[0],A)
        if B is not None: s.set(x.inputs[1],B)
        if S is not None: s.set(x.inputs['Scale'],S)
        return x.outputs['Value'] if op in('DOT_PRODUCT','LENGTH') else x.outputs[0]
    def at(s,n,t='FLOAT'): return s.n('GeometryNodeInputNamedAttribute',{'Name':n},data_type=t).outputs['Attribute']
    def ss(s,x,a0,b0,c=0.,d=1.): return s.n('ShaderNodeMapRange',{'Value':x,1:a0,2:b0,3:c,4:d},interpolation_type='SMOOTHSTEP').outputs[0]
    def noise(s,v,sc_,det=1.): 
        x=s.n('ShaderNodeTexNoise',{'Vector':v,'Scale':sc_,'Detail':det}); return x.outputs['Color'] if False else x
g=GN('GN_WIND',[('Amount','NodeSocketFloat',1.),('Time','NodeSocketFloat',0.)]); so=g.n('GeometryNodeSelfObject'); oi=g.n('GeometryNodeObjectInfo',{'Object':so.outputs[0]}); inv=g.n('FunctionNodeInvertMatrix',{0:oi.outputs['Transform']}); wd=g.v('NORMALIZE',g.n('FunctionNodeTransformDirection',{0:(0,0,1),1:inv.outputs[0]}).outputs[0])
nr=g.n('GeometryNodeInputNormal').outputs[0]; fc=g.v('DOT_PRODUCT',nr,wd); P=g.n('GeometryNodeInputPosition').outputs[0]; T=g.i.outputs['Time']
tr=lambda sp:g.v('SUBTRACT',P,g.v('SCALE',wd,S=g.m('MULTIPLY',T,sp)))
n1=g.m('SUBTRACT',g.noise(tr(1.6),7.5).outputs[0],.5); n2=g.m('SUBTRACT',g.noise(tr(3.2),19.,0.).outputs[0],.5)
lee=g.ss(fc,-.75,.55); h=g.m('ADD',g.m('MULTIPLY',n1,g.m('ADD',g.m('MULTIPLY',lee,.085),.012)),g.m('MULTIPLY',n2,g.m('ADD',g.m('MULTIPLY',lee,.026),.010))); h=g.m('ADD',h,g.m('SUBTRACT',g.m('MULTIPLY',lee,.017),.005))
amt=g.m('MULTIPLY',g.at('cloth'),g.i.outputs['Amount']); off=g.v('ADD',g.v('SCALE',nr,S=g.m('MULTIPLY',h,amt)),g.v('SCALE',wd,S=g.m('MULTIPLY',g.m('MULTIPLY',lee,amt),g.m('MULTIPLY',g.m('ADD',n1,.25),.03))))
sp=g.n('GeometryNodeSetPosition',{'Geometry':g.i.outputs['Geometry'],'Offset':off}); g.L.new(sp.outputs[0],g.o.inputs[0])
for n in('Sub','WIND'):
    if a.modifiers.get(n): a.modifiers.remove(a.modifiers[n])
s=a.modifiers.new('Sub','SUBSURF'); s.levels=1; s.render_levels=1; s.boundary_smooth='PRESERVE_CORNERS'; w=a.modifiers.new('WIND','NODES'); w.node_group=g.g
# ------------------------------------------------ ribbons: strap tails, scarf, oxygen hose
for o in [o for o in D.objects if o.name.startswith(('RB_','RA_'))]: D.objects.remove(o)
g=GN('GN_RIBBON',[('Anchor','NodeSocketObject',None),('Time','NodeSocketFloat',0.),('Length','NodeSocketFloat',.6),('Width','NodeSocketFloat',.1),('Sway','NodeSocketFloat',.16),('Out','NodeSocketFloat',.12),('Seed','NodeSocketFloat',0.),('Round','NodeSocketFloat',0.)]); I=g.i.outputs
oi=g.n('GeometryNodeObjectInfo',{'Object':I['Anchor']},transform_space='ORIGINAL'); mx=oi.outputs['Transform']; dirn=lambda v:g.v('NORMALIZE',g.n('FunctionNodeTransformDirection',{0:v,1:mx}).outputs[0])
outd,side=dirn((0,-1,0)),dirn((1,0,0)); u,v=g.at('u'),g.at('v'); wz=(0.,0.,1.); b1=g.v('NORMALIZE',g.v('ADD',g.v('CROSS_PRODUCT',wz,outd),(1e-3,2e-3,0))); b2=g.v('NORMALIZE',g.v('ADD',outd,(1e-3,0,0)))
ph=g.m('ADD',g.m('SUBTRACT',g.m('MULTIPLY',u,6.5),g.m('MULTIPLY',I['Time'],17.)),I['Seed']); sv=g.n('ShaderNodeCombineXYZ',{0:g.m('SUBTRACT',g.m('MULTIPLY',u,1.1),g.m('MULTIPLY',I['Time'],3.1)),1:I['Seed'],2:g.m('MULTIPLY',I['Time'],1.3)}).outputs[0]
ncol=g.n('ShaderNodeSeparateXYZ',{0:g.v('SUBTRACT',g.noise(sv,2.2,2.).outputs['Color'],(.5,.5,.5))}); grow=g.m('POWER',u,1.15); A=g.m('MULTIPLY',g.m('MULTIPLY',grow,I['Sway']),I['Length'])
s1=g.m('MULTIPLY',A,g.m('ADD',g.m('MULTIPLY',g.m('SINE',ph),.55),g.m('MULTIPLY',ncol.outputs[0],3.))); s2=g.m('MULTIPLY',A,g.m('ADD',g.m('MULTIPLY',g.m('SINE',g.m('ADD',g.m('MULTIPLY',ph,1.37),1.7)),.45),g.m('MULTIPLY',ncol.outputs[1],3.)))
up=g.m('MULTIPLY',I['Length'],g.m('SUBTRACT',u,g.m('MULTIPLY',g.m('SUBTRACT',1.,g.ss(u,0.,.3)),g.m('MULTIPLY',u,.4)))); ot=g.m('MULTIPLY',I['Out'],g.ss(u,0.,.35)); c=g.v('ADD',oi.outputs['Location'],g.v('SCALE',wz,S=up)); c=g.v('ADD',c,g.v('SCALE',b1,S=s1)); c=g.v('ADD',c,g.v('SCALE',b2,S=g.m('ADD',s2,ot)))
tw=g.m('ADD',g.m('MULTIPLY',ncol.outputs[2],g.m('MULTIPLY',u,9.)),g.m('MULTIPLY',g.m('SINE',g.m('MULTIPLY',ph,.7)),g.m('MULTIPLY',u,.9))); wdv=g.v('ADD',g.v('SCALE',b1,S=g.m('COSINE',tw)),g.v('SCALE',b2,S=g.m('SINE',tw))); wdv=g.v('NORMALIZE',g.v('ADD',g.v('SCALE',wdv,S=g.ss(u,0.,.25)),g.v('SCALE',side,S=g.ss(u,0.,.25,1.,0.))))
hw=g.m('MULTIPLY',I['Width'],.5); fl=g.v('SCALE',wdv,S=g.m('MULTIPLY',v,hw)); rip=g.v('SCALE',g.v('NORMALIZE',g.v('CROSS_PRODUCT',wdv,wz)),S=g.m('MULTIPLY',g.m('MULTIPLY',g.m('SINE',g.m('ADD',ph,g.m('MULTIPLY',v,2.2))),g.m('MULTIPLY',grow,hw)),.5)); flat=g.v('ADD',fl,rip)
an=g.m('MULTIPLY',v,math.pi); rnd=g.v('ADD',g.v('SCALE',b1,S=g.m('MULTIPLY',g.m('COSINE',an),hw)),g.v('SCALE',b2,S=g.m('MULTIPLY',g.m('SINE',an),hw))); mixv=g.n('ShaderNodeMix',data_type='VECTOR'); vi=[k for k in mixv.inputs if k.type=='VECTOR' and k.name in('A','B')]; g.set(mixv.inputs[0],I['Round']); g.set(vi[0],flat); g.set(vi[1],rnd); ofs=next(k for k in mixv.outputs if k.type=='VECTOR')
sp=g.n('GeometryNodeSetPosition',{'Geometry':I['Geometry'],'Position':g.v('ADD',c,ofs)}); g.L.new(sp.outputs[0],g.o.inputs[0])
def cloth(name,col,im,s_,ro,trans=0):
    m=D.materials.get(name) or D.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; b=N('ShaderNodeBsdfPrincipled'); o=N('ShaderNodeOutputMaterial'); u=N('ShaderNodeUVMap'); u.uv_map='BOX'; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(s_,)*3; L(u.outputs[0],mp.inputs[0]); t=N('ShaderNodeTexImage'); t.image=im['r']; L(mp.outputs[0],t.inputs[0]); q=N('ShaderNodeTexImage'); q.image=im['n']; L(mp.outputs[0],q.inputs[0]); nm=N('ShaderNodeNormalMap'); nm.uv_map='BOX'; L(q.outputs[0],nm.inputs['Color']); wv=N('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value=9; wv.inputs['Detail'].default_value=3; wv.inputs['Distortion'].default_value=.8; ms=N('ShaderNodeMapping'); ms.inputs['Scale'].default_value=(3.2,.55,1); L(u.outputs[0],ms.inputs[0]); L(ms.outputs[0],wv.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Distance'].default_value=.02; bp.inputs['Strength'].default_value=.8 if trans else .15; L(wv.outputs[0],bp.inputs['Height']); L(nm.outputs[0],bp.inputs['Normal']); L(bp.outputs[0],b.inputs['Normal']); L(mixc(nt,.5,col,mixc(nt,1.,col,t.outputs[0],'MULTIPLY')),b.inputs['Base Color']); b.inputs['Roughness'].default_value=ro
    if trans: tr=N('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=col; mx=N('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; L(b.outputs[0],mx.inputs[1]); L(tr.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    else: L(b.outputs[0],o.inputs[0])
    return m
MW=cloth('M_Web',(.17,.145,.095,1),LI,14.,.8); MS=cloth('M_Scarf',(.60,.53,.42,1),LI,5.,.75,.18); MH=cloth('M_Hose',(.035,.036,.038,1),LE,9.,.55)
def anchor(n,bone,p,out):
    e=D.objects.new('RA_'+n,None); CH.objects.link(e); e.empty_display_size=.03; y=-Vector(out).normalized(); z=Vector((0,0,1)) if abs(y.z)<.9 else Vector((0,1,0)); x=y.cross(z).normalized(); z=x.cross(y); R=Matrix((x,y,z)).transposed().to_4x4(); W=Matrix.Translation(p)@R
    e.parent=r; e.parent_type='BONE'; e.parent_bone=bone; b=r.data.bones[bone]; e.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted(); e.matrix_basis=W; return e
def ribbon(n,bone,p,out,L_,W_,mat,sway=.16,outw=.10,rnd=0,nu=40):
    e=anchor(n,bone,p,out); nv=9 if rnd else 7; m=D.meshes.new('RB_'+n); vs=[(i/nu,j/(nv-1)*2-1) for i in range(nu+1) for j in range(nv)]; m.from_pydata([(v*W_,u*L_,0) for u,v in vs],[],[(i*nv+j,i*nv+j+1,(i+1)*nv+j+1,(i+1)*nv+j) for i in range(nu) for j in range(nv-1)])
    for k,nm in enumerate('uv'): at=m.attributes.new(nm,'FLOAT','POINT'); at.data.foreach_set('value',[q[k] for q in vs])
    uv=m.uv_layers.new(name='BOX'); [setattr(uv.data[l.index],'uv',(m.vertices[l.vertex_index].co.x,m.vertices[l.vertex_index].co.y)) for l in m.loops]; m.materials.append(mat); [setattr(q,'use_smooth',True) for q in m.polygons]
    o=D.objects.new('RB_'+n,m); CH.objects.link(o); md=o.modifiers.new('RB','NODES'); md.node_group=g.g; sk={k.name:k.identifier for k in g.g.interface.items_tree if k.in_out=='INPUT'}
    for k,v in(('Anchor',e),('Length',L_),('Width',W_),('Sway',sway),('Out',outw),('Seed',random.uniform(0,40)),('Round',float(rnd))): getattr(md.properties.inputs,sk[k]).value=v
    if not rnd: t=o.modifiers.new('th','SOLIDIFY'); t.thickness=.0025 if 'Scarf' not in n else .0015
    return o
random.seed(5)
ribbon('StrapL','Hips',(.17,-.02,.98),(1,-.4,0),.46,.032,MW,.20,.16); ribbon('StrapR','Hips',(-.17,.02,.96),(-1,.3,0),.38,.032,MW,.22,.16); ribbon('StrapC','Spine2',(-.10,.20,1.36),(-.3,1,0),.42,.030,MW,.22,.12)
ribbon('Scarf1','Spine2',(.045,.145,1.50),(.35,1,0),.74,.15,MS,.17,.13); ribbon('Scarf2','Spine2',(-.035,.150,1.49),(-.3,1,0),.58,.13,MS,.20,.16)
ribbon('Hose','Head',(.02,-.135,1.585),(.5,-1,0),.50,.030,MH,.20,.16,1)
print('ok',len(me.polygons),[o.name for o in D.objects if o.name.startswith('RB_')])
