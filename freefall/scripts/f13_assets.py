"""Goggle reflections, ghost look, water slab, smoke/dust puffs, outline, snow, sprigs, sun disc, light shaft, wisps off iron. Rerunnable; run after f10/f11."""
import bpy, bmesh, math, random, numpy as np
from mathutils import Vector, Matrix
src=open(r"D:\3d shorts\freefall\scripts\f11_look.py").read(); exec(src[:src.index('# ---- world')])
r=D.objects['AIRMAN_rig']; MP=r"D:\3d shorts\freefall\assets\maps"+"\\"
def kill(*n):
    for o in [o for o in D.objects if o.name.startswith(n)]: D.objects.remove(o)
def val(nt,n,v=0.): x=nt.nodes.get(n) or nt.nodes.new('ShaderNodeValue'); x.name=n; x.outputs[0].default_value=v; return x.outputs[0]
# ---- goggles
h=D.objects['HELMET']; me=h.data; V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); L_=np.zeros(len(V))
for cx,cz in((-.040,1.664),(.047,1.667)): q=((V[:,0]-cx)/.0345)**4+((V[:,2]-cz)/.0235)**4; L_=np.maximum(L_,np.clip((1.15-q)/.3,0,1)*(V[:,1]<-.035))
for n,v in(('lens',L_),):
    at=me.attributes.get(n) or me.attributes.new(n,'FLOAT','POINT'); at.data.foreach_set('value',v)
g=GN('GN_LENS',[]); nb=g.n('GeometryNodeBlurAttribute',{'Iterations':60,'Weight':1.},data_type='FLOAT_VECTOR'); g.L.new(g.n('GeometryNodeInputNormal').outputs[0],next(i for i in nb.inputs if i.type=='VECTOR')); sa=g.n('GeometryNodeStoreNamedAttribute',{'Geometry':g.i.outputs['Geometry'],'Name':'ln'},data_type='FLOAT_VECTOR',domain='POINT'); at_=g.n('GeometryNodeAttributeStatistic',{'Geometry':g.i.outputs['Geometry']},data_type='FLOAT_VECTOR'); g.L.new(g.m('GREATER_THAN',g.at('lens'),.5),at_.inputs['Selection']); g.L.new(g.n('GeometryNodeInputNormal').outputs[0],next(i for i in at_.inputs if i.type=='VECTOR')); mn_=next(o for o in at_.outputs if o.type=='VECTOR' and o.name=='Mean'); nv_=next(o for o in nb.outputs if o.type=='VECTOR'); g.L.new(g.v('NORMALIZE',g.v('ADD',g.v('SCALE',g.v('NORMALIZE',mn_),S=.95),g.v('SCALE',nv_,S=.05))),sa.inputs['Value']); g.L.new(sa.outputs[0],g.o.inputs[0])
if h.modifiers.get('LN'): h.modifiers.remove(h.modifiers['LN'])
h.modifiers.new('LN','NODES').node_group=g.g
m=h.data.materials[0]; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; keep=('BSDF_PRINCIPLED','OUTPUT_MATERIAL','TEX_IMAGE','NORMAL_MAP')
for x in list(nt.nodes):
    if x.type not in keep or x.name.startswith('LX') : nt.nodes.remove(x)
b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); o=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); tx=next(x for x in nt.nodes if x.type=='TEX_IMAGE' and 'baseColor' in x.image.name)
hs=N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.80; hs.inputs['Value'].default_value=.78; L(tx.outputs[0],hs.inputs['Color']); L(mixc(nt,1.,hs.outputs[0],(.95,1.,.92,1),'MULTIPLY'),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62
sp=N('ShaderNodeSeparateColor'); L(tx.outputs[0],sp.inputs[0]); tan=M(nt,'MULTIPLY',mr(nt,M(nt,'SUBTRACT',sp.outputs[0],sp.outputs[2]),.0,.03),mr(nt,sp.outputs[0],.07,.12)); at=N('ShaderNodeAttribute'); at.attribute_name='lens'; mask=M(nt,'MULTIPLY',at.outputs['Fac'],tan)
ln=N('ShaderNodeAttribute'); ln.attribute_name='ln'; vt=N('ShaderNodeVectorTransform'); vt.vector_type='NORMAL'; vt.convert_from='OBJECT'; vt.convert_to='WORLD'; L(ln.outputs['Vector'],vt.inputs[0]); geo=N('ShaderNodeNewGeometry')
def vm(op,a,b_=None,s=None):
    n=N('ShaderNodeVectorMath'); n.operation=op; L(a,n.inputs[0])
    if b_ is not None:
        if isinstance(b_,tuple): n.inputs[1].default_value=b_
        else: L(b_,n.inputs[1])
    if s is not None: L(s,n.inputs['Scale'])
    return n.outputs['Value'] if op=='DOT_PRODUCT' else n.outputs[0]
nn=vm('NORMALIZE',vt.outputs[0]); inc=N('ShaderNodeVectorMath'); inc.operation='SCALE'; inc.inputs['Scale'].default_value=-1; L(geo.outputs['Incoming'],inc.inputs[0]); RV=vm('REFLECT',inc.outputs[0],nn); sx=N('ShaderNodeSeparateXYZ'); L(RV,sx.inputs[0]); rx,ry,rz=sx.outputs
down=M(nt,'MAXIMUM',M(nt,'MULTIPLY',rz,-1.),.02); t=M(nt,'DIVIDE',val(nt,'WALT',4000.),down); X=M(nt,'SUBTRACT',M(nt,'MULTIPLY',rx,t),val(nt,'WX')); Y=M(nt,'SUBTRACT',M(nt,'MULTIPLY',ry,t),val(nt,'WY')); ro=val(nt,'WROT'); c_,s_=M(nt,'COSINE',ro),M(nt,'SINE',ro); U=M(nt,'ADD',M(nt,'MULTIPLY',X,c_),M(nt,'MULTIPLY',Y,s_)); Vv=M(nt,'SUBTRACT',M(nt,'MULTIPLY',Y,c_),M(nt,'MULTIPLY',X,s_))
def gmap(n,ext): cb=N('ShaderNodeCombineXYZ'); L(M(nt,'ADD',M(nt,'DIVIDE',U,ext),.5),cb.inputs[0]); L(M(nt,'ADD',M(nt,'DIVIDE',Vv,ext),.5),cb.inputs[1]); q=N('ShaderNodeTexImage'); q.name='LX'+n; q.image=D.images.load(MP+n,check_existing=True); L(cb.outputs[0],q.inputs[0]); q.extension='EXTEND'; return q.outputs[0]
far=gmap('g_far.jpg',90000.); ne=gmap('g_near.jpg',12000.); tw=gmap('g_town.jpg',2000.); md=M(nt,'MAXIMUM',M(nt,'ABSOLUTE',U),M(nt,'ABSOLUTE',Vv)); gr=mixc(nt,mr(nt,md,5200.,5900.,1.,0.),far,ne); gr=mixc(nt,mr(nt,md,850.,980.,1.,0.),gr,tw); gr=mixc(nt,mr(nt,t,9000.,60000.,0.,.9),gr,(.40,.56,.78,1)); sky=mixc(nt,mr(nt,rz,0.,.55),(.55,.70,.88,1),(.07,.20,.45,1)); ref=mixc(nt,mr(nt,rz,-.03,.03),gr,sky)
# the sun itself, a small hard star in the glass
sd=N('ShaderNodeCombineXYZ'); [L(val(nt,k,v),sd.inputs[i]) for i,(k,v) in enumerate((('SX',-.57),('SY',.48),('SZ',.67)))]; spec=M(nt,'POWER',M(nt,'MAXIMUM',vm('DOT_PRODUCT',RV,sd.outputs[0]),0.),900.); fr=M(nt,'ADD',.62,M(nt,'MULTIPLY',M(nt,'POWER',M(nt,'SUBTRACT',1.,M(nt,'ABSOLUTE',vm('DOT_PRODUCT',nn,geo.outputs['Incoming']))),3.),.6))
em=N('ShaderNodeEmission'); L(ref,em.inputs[0]); L(M(nt,'ADD',M(nt,'MULTIPLY',fr,val(nt,'LENSGAIN',2.1)),M(nt,'MULTIPLY',spec,14.)),em.inputs[1]); mx=N('ShaderNodeMixShader'); L(M(nt,'MULTIPLY',mask,.94),mx.inputs[0]); L(b.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
# ---- ghost look: any airman material -> blue x-ray figure when sc['ghost']=1
sc['ghost']=0.0
for n in('Material.002','Material.003','M_Glove',m.name,'M_Web','M_Scarf','M_Hose','Material.001'):
    nt=D.materials[n].node_tree; o=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'); 
    if 'GHOST' in nt.nodes: continue
    s0=o.inputs[0].links[0].from_socket; N=nt.nodes.new; L=nt.links.new; a=N('ShaderNodeAttribute'); a.attribute_type='VIEW_LAYER'; a.attribute_name='ghost'; lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42; e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.16,.55,1,1); L(M(nt,'ADD',M(nt,'MULTIPLY',M(nt,'POWER',lw.outputs['Facing'],1.5),3.4),.30),e.inputs[1]); t=N('ShaderNodeBsdfTransparent'); g1=N('ShaderNodeMixShader'); L(M(nt,'ADD',M(nt,'MULTIPLY',lw.outputs['Facing'],.8),.28,cl=True),g1.inputs[0]); L(t.outputs[0],g1.inputs[1]); L(e.outputs[0],g1.inputs[2]); g2=N('ShaderNodeMixShader'); g2.name='GHOST'; L(a.outputs['Fac'],g2.inputs[0]); L(s0,g2.inputs[1]); L(g1.outputs[0],g2.inputs[2]); L(g2.outputs[0],o.inputs[0])
# ---- B-17: lift the paint to olive drab, gear up
bb=D.objects['B17_Body']; bm=bmesh.new(); bm.from_mesh(bb.data); ns=[x.name for x in bb.data.materials]; bad=[f for f in bm.faces if ns[f.material_index].startswith(('rueda01','ruedaatras'))]; print('wheels',len(bad)); bmesh.ops.delete(bm,geom=bad,context='FACES'); bm.to_mesh(bb.data); bm.free()
for m in bb.data.materials:
    nt=m.node_tree; b=next((x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if not b or 'LIFT' in nt.nodes: continue
    ic=b.inputs['Base Color']; s0=ic.links[0].from_socket if ic.links else tuple(ic.default_value); c=mixc(nt,.65,s0,(.16,.165,.095,1)); nt.links.new(c,ic); x=nt.nodes.new('ShaderNodeValue'); x.name='LIFT'; b.inputs['Roughness'].default_value=.55; [nt.links.remove(l) for l in list(b.inputs['Metallic'].links)]; b.inputs['Metallic'].default_value=0
    e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(c,e.inputs[0]); e.inputs[1].default_value=.22; ad=nt.nodes.new('ShaderNodeAddShader'); o=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'); nt.links.new(o.inputs[0].links[0].from_socket,ad.inputs[0]); nt.links.new(e.outputs[0],ad.inputs[1]); nt.links.new(ad.outputs[0],o.inputs[0])
# ---- puffs: cards cut from the rendered VDB clouds; object colour = tint, alpha, so one pool is smoke, snow, spray and dust
kill('PUFF_','FIRE_','WATER','W_Outline','SNOW','SPRIG','SUNDISC','SHAFT','FLOORG'); CP=[D.images.load(rf"D:\3d shorts\freefall\assets\clouds\cloud{i}.png",check_existing=True) for i in(0,1)]
for i,im in enumerate(CP):
    m,nt,N,L=newmat(f'M_Puff{i}'); tc=N('ShaderNodeTexCoord'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.2; ns.inputs['Detail'].default_value=4; oi=N('ShaderNodeObjectInfo'); ns.noise_dimensions='4D'; L(tc.outputs['UV'],ns.inputs['Vector']); L(M(nt,'MULTIPLY',oi.outputs['Random'],40.),ns.inputs['W']); wv=vm=N('ShaderNodeVectorMath'); wv.operation='MULTIPLY_ADD'; L(ns.outputs['Color'],wv.inputs[0]); wv.inputs[1].default_value=(.22,.22,0); wv.inputs[2].default_value=(-.11,-.11,0); ad=N('ShaderNodeVectorMath'); L(tc.outputs['UV'],ad.inputs[0]); L(wv.outputs[0],ad.inputs[1]); t=N('ShaderNodeTexImage'); t.image=im; t.extension='CLIP'; L(ad.outputs[0],t.inputs[0])
    cs=N('ShaderNodeVectorMath'); cs.operation='DISTANCE'; L(tc.outputs['UV'],cs.inputs[0]); cs.inputs[1].default_value=(.5,.5,0); rnd=mr(nt,cs.outputs['Value'],.18,.49,1.,0.); bd=M(nt,'ADD',M(nt,'MULTIPLY',mr(nt,t.outputs['Alpha'],.05,1.),.45),M(nt,'MULTIPLY',mr(nt,ns.outputs[0],.32,.72),.55)); lum_=N('ShaderNodeSeparateColor'); L(t.outputs[0],lum_.inputs[0]); col=mixc(nt,1.,oi.outputs['Color'],mixc(nt,mr(nt,M(nt,'MULTIPLY',ns.outputs[0],1.),.3,.7),(.55,.58,.64,1),(1.15,1.12,1.06,1)),'MULTIPLY'); cd=N('ShaderNodeCameraData'); emis(nt,col,1.,M(nt,'MULTIPLY',M(nt,'MULTIPLY',rnd,bd),M(nt,'MULTIPLY',oi.outputs['Alpha'],mr(nt,cd.outputs['View Distance'],.15,.9))))
def quadmesh(n): me=D.meshes.new(n); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; return me
pm=[]
for i in(0,1): me=quadmesh(f'puff{i}'); me.materials.append(D.materials[f'M_Puff{i}']); pm.append(me)
for i in range(44): o=D.objects.new(f'PUFF_{i:02d}',pm[i%2]); FX.objects.link(o); o.visible_shadow=False; o.visible_diffuse=False; o.hide_render=o.hide_viewport=True; o.rotation_mode='QUATERNION'
# ---- water that behaves like concrete: ring + crack lines run out from the contact point
m,nt,N,L=newmat('M_Water',False); tc=N('ShaderNodeTexCoord'); b=N('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.012,.085,.115,1); b.inputs['Roughness'].default_value=.12; pos=tc.outputs['Object']; n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=.55; n1.inputs['Detail'].default_value=6; L(pos,n1.inputs['Vector']); n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.05; L(pos,n2.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Distance'].default_value=.35; bp.inputs['Strength'].default_value=.6; L(M(nt,'ADD',n1.outputs[0],M(nt,'MULTIPLY',n2.outputs[0],2.)),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
ln_=N('ShaderNodeVectorMath'); ln_.operation='LENGTH'; L(pos,ln_.inputs[0]); rr=ln_.outputs['Value']; CR=val(nt,'RAD',0.); GL=val(nt,'GLOW',0.); dis=N('ShaderNodeTexNoise'); dis.inputs['Scale'].default_value=.9; L(pos,dis.inputs['Vector']); wv=N('ShaderNodeVectorMath'); wv.operation='MULTIPLY_ADD'; L(dis.outputs['Color'],wv.inputs[0]); wv.inputs[1].default_value=(1.1,1.1,0); L(pos,wv.inputs[2]); vo=N('ShaderNodeTexVoronoi'); vo.feature='DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value=.62; L(wv.outputs[0],vo.inputs['Vector']); cr=mr(nt,vo.outputs['Distance'],.0,.022,1.,0.); ins=mr(nt,M(nt,'SUBTRACT',rr,CR),-1.2,0.,1.,0.); ring=mr(nt,M(nt,'ABSOLUTE',M(nt,'SUBTRACT',rr,CR)),0.,.45,1.,0.); k=M(nt,'MULTIPLY',M(nt,'ADD',M(nt,'MULTIPLY',cr,ins),M(nt,'MULTIPLY',ring,.5)),GL); foam=M(nt,'MULTIPLY',mr(nt,M(nt,'ADD',n1.outputs[0],M(nt,'MULTIPLY',n2.outputs[0],.4)),.86,.98),.35); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.75,.93,1,1); L(M(nt,'ADD',M(nt,'MULTIPLY',k,5.),foam),e.inputs[1]); a=N('ShaderNodeAddShader'); L(b.outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1])
cd=N('ShaderNodeCameraData'); hz=N('ShaderNodeEmission'); hz.inputs[0].default_value=(.46,.62,.80,1); hz.inputs[1].default_value=.9; mx=N('ShaderNodeMixShader'); L(mr(nt,cd.outputs['View Distance'],150.,4200.,0.,.97),mx.inputs[0]); L(a.outputs[0],mx.inputs[1]); L(hz.outputs[0],mx.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0])
me=D.meshes.new('WATER'); e=9000.; me.from_pydata([(-e,-e,0),(e,-e,0),(e,e,0),(-e,e,0)],[],[(0,1,2,3)]); me.materials.append(m); o=D.objects.new('WATER',me); FX.objects.link(o)
# ---- harbour outline drawn on the sea basin (station = map origin)
px=[(590,2),(700,2),(690,95),(655,240),(602,236),(592,330),(604,395),(586,480),(566,584),(504,580),(528,470),(540,360),(566,235),(572,120)]; P=[Vector(((x/900-.5)*2000,(.5-y/900)*2000,6)) for x,y in px]; bm=bmesh.new(); dl=bm.verts.layers.float.new('u'); tot=sum((P[(i+1)%len(P)]-P[i]).length for i in range(len(P))); acc=0
for i in range(len(P)):
    a_,b_=P[i],P[(i+1)%len(P)]; d=(b_-a_); l=d.length; d.normalize(); n=Vector((-d.y,d.x,0))*7; st=max(2,int(l/25)); q=[]
    for j in range(st+1): c=a_+d*(l*j/st); v1,v2=bm.verts.new(c+n),bm.verts.new(c-n); v1[dl]=v2[dl]=(acc+l*j/st)/tot; q.append((v1,v2))
    for j in range(st): bm.faces.new((q[j][0],q[j][1],q[j+1][1],q[j+1][0]))
    acc+=l
me=D.meshes.new('W_Outline'); bm.to_mesh(me); bm.free(); m,nt,N,L=newmat('M_Outline'); a=N('ShaderNodeAttribute'); a.attribute_name='u'; emis(nt,(.96,.72,.54,1),2.4,M(nt,'MULTIPLY',mr(nt,M(nt,'SUBTRACT',a.outputs['Fac'],val(nt,'DRAW',1.)),-.01,0.,1.,0.),.95)); me.materials.append(m); o=D.objects.new('W_Outline',me); FX.objects.link(o); o.parent=W
# ---- snow field for the pine shots + broken sprigs (small copies of the same pine)
m,nt,N,L=newmat('M_Snow',False); b=N('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.40,.46,.54,1); b.inputs['Roughness'].default_value=.75; tc=N('ShaderNodeTexCoord'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.4; ns.inputs['Detail'].default_value=8; L(tc.outputs['Object'],ns.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Distance'].default_value=.12; bp.inputs['Strength'].default_value=.7; L(ns.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); cd=N('ShaderNodeCameraData'); hz=N('ShaderNodeEmission'); hz.inputs[0].default_value=(.50,.63,.78,1); mx=N('ShaderNodeMixShader'); L(mr(nt,cd.outputs['View Distance'],40.,260.,0.,.92),mx.inputs[0]); L(b.outputs[0],mx.inputs[1]); L(hz.outputs[0],mx.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0])
from mathutils import noise
n=70; e=140.; me=D.meshes.new('SNOW'); vs=[]
for j in range(n+1):
    for i in range(n+1): q=lambda t:math.copysign(abs(t)**1.8,t)*e; x,y=q(i/n*2-1),q(j/n*2-1); vs.append((x,y,1.1*noise.noise(Vector((x*.09,y*.09,3)))+.35*noise.noise(Vector((x*.4,y*.4,7)))+.0009*(x*x+y*y)))
me.from_pydata(vs,[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(m); o=D.objects.new('SNOW',me); FX.objects.link(o)
pt=D.objects['PINE_TREE']; random.seed(4)
for m in pt.data.materials:
    nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); ic=b.inputs['Base Color']
    if ic.links and 'SNOWY' not in nt.nodes: c0=ic.links[0].from_socket; g_=nt.nodes.new('ShaderNodeNewGeometry'); sz=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g_.outputs['Normal'],sz.inputs[0]); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.7; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); f=M(nt,'MULTIPLY',mr(nt,sz.outputs[2],.25,.75),mr(nt,nz.outputs[0],.42,.60)); c=mixc(nt,f,mixc(nt,1.,c0,(1.9,2.0,1.7,1),'MULTIPLY'),(.78,.82,.86,1)); nt.links.new(c,ic); x=nt.nodes.new('ShaderNodeValue'); x.name='SNOWY'
for i in range(16): o=D.objects.new(f'PINE_B{i}',pt.data); o.name=f'SPRIGT{i}'; FX.objects.link(o); a_=i/16*6.28+.4; R_=random.uniform(12,48); o.location=(math.cos(a_)*R_,math.sin(a_)*R_,-.6); s=random.uniform(.6,1.15); o.scale=(s,s,s*random.uniform(.9,1.2)); o.rotation_euler[2]=random.uniform(0,6)
for i in range(16): o=D.objects.new(f'SPRIG_{i:02d}',pt.data); FX.objects.link(o); o['s']=random.uniform(.018,.045)
# ---- sun disc + light shaft for the roof hole
m,nt,N,L=newmat('M_SunDisc'); tc=N('ShaderNodeTexCoord'); cs=N('ShaderNodeVectorMath'); cs.operation='DISTANCE'; L(tc.outputs['UV'],cs.inputs[0]); cs.inputs[1].default_value=(.5,.5,0); d=cs.outputs['Value']; gl=M(nt,'ADD',M(nt,'MULTIPLY',mr(nt,d,.0,.075,1.,0.),9.),M(nt,'MULTIPLY',M(nt,'POWER',mr(nt,d,.0,.5,1.,0.),3.),1.1)); emis(nt,(1,.90,.72,1),gl,M(nt,'POWER',mr(nt,d,0.,.5,1.,0.),3.2)); me=quadmesh('SUNDISC'); me.materials.append(m); o=D.objects.new('SUNDISC',me); FX.objects.link(o); o.visible_shadow=False; o.visible_diffuse=False; o.rotation_mode='QUATERNION'
m,nt,N,L=newmat('M_Shaft'); a=N('ShaderNodeAttribute'); a.attribute_name='u'; lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; tc=N('ShaderNodeTexCoord'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.9; ns.inputs['Detail'].default_value=4; mp=N('ShaderNodeMapping'); mp.name='DRIFT'; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],ns.inputs['Vector']); cd=N('ShaderNodeCameraData'); emis(nt,(.86,.93,1,1),1.6,M(nt,'MULTIPLY',M(nt,'MULTIPLY',M(nt,'POWER',M(nt,'SUBTRACT',1.,lw.outputs['Facing']),2.),mr(nt,ns.outputs[0],.2,.8,.35,1.)),M(nt,'MULTIPLY',M(nt,'MULTIPLY',a.outputs['Fac'],mr(nt,cd.outputs['View Distance'],.3,2.5)),val(nt,'STRENGTH',.22))))
ix,iy,iz=sc['imp']; bm=bmesh.new(); dl=bm.verts.layers.float.new('u')
for s_,al_ in((1.,1.),(.62,1.),(.3,1.)):
    q=[]
    for j in range(13):
        row=[]
        for i in range(24): t=j/12; an=i/24*6.2832; v=bm.verts.new((math.cos(an)*1.25*s_*(1+.35*t),math.sin(an)*1.25*s_*(1+.35*t),-13*t)); v[dl]=al_*min(1,t*8)*(1-t)**.6; row.append(v)
        q.append(row)
    for j in range(12):
        for i in range(24): bm.faces.new((q[j][i],q[j][(i+1)%24],q[j+1][(i+1)%24],q[j+1][i]))
me=D.meshes.new('SHAFT'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; o=D.objects.new('SHAFT',me); FX.objects.link(o); o.visible_shadow=False; o.visible_diffuse=False; o.rotation_mode='QUATERNION'; o.location=(ix,iy,iz)
# ---- iron less like painted wood, glass without glowing outlines
nt=D.materials['green_metal_rust'].node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); ic=b.inputs['Base Color']
if 'IRON' not in nt.nodes: hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.name='IRON'; hs.inputs['Saturation'].default_value=.35; hs.inputs['Value'].default_value=.62; nt.links.new(ic.links[0].from_socket,hs.inputs['Color']); nt.links.new(hs.outputs[0],ic); b.inputs['Metallic'].default_value=.55; [setattr(x.inputs['Strength'],'default_value',.45) for x in nt.nodes if x.type=='NORMAL_MAP']
for x in D.materials['M_ShardGlass'].node_tree.nodes:
    if x.type=='MATH' and x.operation=='MULTIPLY': x.inputs[1].default_value=.55
eb=next(x for x in D.materials['M_ShardEdge'].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); eb.inputs['Emission Strength'].default_value=.12; eb.inputs['Base Color'].default_value=(.20,.42,.36,1)
# saturation node in the comp for the 1943 grade
ng=D.node_groups['COMP_FF']; 
if 'SAT' not in ng.nodes:
    x=ng.nodes.new('CompositorNodeHueSat'); x.name='SAT'; gi=next(n for n in ng.nodes if n.type=='GROUP_OUTPUT').inputs[0]; ng.links.new(gi.links[0].from_socket,x.inputs['Image']); ng.links.new(x.outputs[0],gi); print([i.name for i in x.inputs])
print('assets ok')
