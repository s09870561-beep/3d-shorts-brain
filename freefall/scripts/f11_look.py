"""Light split, black point, soft layered clouds, air wisps, particle column, smash dust. Rerunnable."""
import bpy, bmesh, math, random, numpy as np
from mathutils import Vector, Matrix
D=bpy.data; sc=bpy.context.scene; FX=D.collections['06_FX']; TC=D.collections['01_Terrain']; LC=D.collections['07_Lights_Cam']; W=D.objects['W_ROOT']; R=math.radians
src=open(r"D:\3d shorts\freefall\scripts\f10_airman.py").read(); exec(src[src.index('def mixc'):src.index('def boxtex')]); exec('class GN:'+src.split('class GN:')[1].split("\ng=GN('GN_WIND'")[0])
def newmat(n,blend=True):
    m=D.materials.get(n) or D.materials.new(n); m.use_nodes=True; m.node_tree.nodes.clear(); 
    if blend: m.surface_render_method='BLENDED'
    return m,m.node_tree,m.node_tree.nodes.new,m.node_tree.links.new
def mr(nt,v,a,b,c=0.,d=1.,ss=True):
    n=nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP' if ss else 'LINEAR'
    for k,x in zip((1,2,3,4),(a,b,c,d)):
        if isinstance(x,(int,float)): n.inputs[k].default_value=x
        else: nt.links.new(x,n.inputs[k])
    nt.links.new(v,n.inputs[0]); return n.outputs[0]
def emis(nt,col,st,alpha):
    N=nt.nodes.new; L=nt.links.new; e=N('ShaderNodeEmission'); t=N('ShaderNodeBsdfTransparent'); m=N('ShaderNodeMixShader'); o=N('ShaderNodeOutputMaterial')
    if isinstance(col,tuple): e.inputs[0].default_value=col
    else: L(col,e.inputs[0])
    if isinstance(st,(int,float)): e.inputs[1].default_value=st
    else: L(st,e.inputs[1])
    L(alpha,m.inputs[0]); L(t.outputs[0],m.inputs[1]); L(e.outputs[0],m.inputs[2]); L(m.outputs[0],o.inputs[0])
# ---- world: full sky for the camera, dimmer bluer sky for lighting, so the sun shapes the body
nt=sc.world.node_tree; bg=nt.nodes['SKY_BG']
if 'SKY_AMB' not in nt.nodes:
    N=nt.nodes.new; L=nt.links.new; b2=N('ShaderNodeBackground'); b2.name='SKY_AMB'; L(bg.inputs[0].links[0].from_socket,b2.inputs[0]); lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); o=next(n for n in nt.nodes if n.type=='OUTPUT_WORLD'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(b2.outputs[0],mx.inputs[1]); L(bg.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
nt.nodes['SKY_AMB'].inputs[1].default_value=.42
s=D.objects['L_Sun']; s.data.energy=7.5; s.data.angle=R(.6); s.data.color=(1,.93,.82); s.rotation_mode='XYZ'
D.objects['L_SkyFill'].data.energy=35
if 'L_Rim' not in D.objects:
    l=D.lights.new('L_Rim','SUN'); l.energy=3.; l.angle=R(3); l.color=(.62,.80,1); l.use_shadow=False; o=D.objects.new('L_Rim',l); LC.objects.link(o)
def graz(nt):
    g=nt.nodes.new('ShaderNodeNewGeometry'); s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Incoming'],s.inputs[0]); return mr(nt,M(nt,'ABSOLUTE',s.outputs[2]),.02,.30,.12,1.)
# ---- clouds: 11 slices through one tileable cloud field -> soft cumulus with real parallax; noise mask breaks the repeat; clear over the town
for o in [o for o in D.objects if o.name.startswith(('CLOUD_','W_Sl','AIR_','WISP','DUST'))]: D.objects.remove(o)
for m in [m for m in D.materials if m.name.startswith(('M_Cloud','M_Air','M_Wisp','M_Dust'))]: D.materials.remove(m)
ci=D.images.load(r"D:\3d shorts\freefall\assets\maps\clouds.png",check_existing=True); ci.use_fake_user=True; ci.colorspace_settings.name='Non-Color'; NS=13; Z0,Z1=1500.,1800.
for k in range(-1,NS):
    sh=k<0; q=max(k,0)/(NS-1); n='W_SlShadow' if sh else f'W_Sl{k:02d}'; me=D.meshes.new(n); e=34000.; me.from_pydata([(-e,-e,0),(e,-e,0),(e,e,0),(-e,e,0)],[],[(0,1,2,3)]); o=D.objects.new(n,me); TC.objects.link(o); o.parent=W; o.visible_shadow=False; o.visible_diffuse=False; o.location.z=22. if sh else Z0+(Z1-Z0)*q
    m,nt,N,L=newmat('M_'+n); me.materials.append(m); tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/9500.,)*3; mp.inputs['Rotation'].default_value=(0,0,.5); off=N('ShaderNodeVectorMath'); L(tc.outputs['Object'],off.inputs[0]); off.inputs[1].default_value=(-1500*.85,1500*.72,0) if sh else (0,0,0); L(off.outputs[0],mp.inputs[0]); t=N('ShaderNodeTexImage'); t.image=ci; L(mp.outputs[0],t.inputs[0]); sc_=N('ShaderNodeSeparateColor'); L(t.outputs[0],sc_.inputs[0])
    big=N('ShaderNodeTexNoise'); big.inputs['Scale'].default_value=1/5200.; big.inputs['Detail'].default_value=2; L(off.outputs[0],big.inputs['Vector']); fin=N('ShaderNodeTexNoise'); fin.inputs['Scale'].default_value=1/230.; fin.inputs['Detail'].default_value=5; fv=N('ShaderNodeVectorMath'); fv.inputs[1].default_value=(0,0,k*95.); L(off.outputs[0],fv.inputs[0]); L(fv.outputs[0],fin.inputs['Vector'])
    ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(off.outputs[0],ln.inputs[0]); hole=mr(nt,ln.outputs['Value'],1900.,4300.)
    d=M(nt,'MULTIPLY',M(nt,'MULTIPLY',sc_.outputs[0],mr(nt,big.outputs[0],.40,.60)),hole); d=M(nt,'ADD',d,M(nt,'MULTIPLY',M(nt,'SUBTRACT',fin.outputs[0],.5),M(nt,'MULTIPLY',mr(nt,d,0.,.25),.42)))
    th=.10+.50*q**2.4; al=mr(nt,d,th,th+.26)
    if sh: emis(nt,(.018,.035,.06,1),1.,M(nt,'MULTIPLY',mr(nt,d,.10,.5),.45)); continue
    cd=N('ShaderNodeCameraData'); near=mr(nt,cd.outputs['View Distance'],20.,900.); lit=M(nt,'ADD',M(nt,'MULTIPLY',sc_.outputs[1],.55),.28+.42*q); col=mixc(nt,M(nt,'MINIMUM',lit,1.),(.36,.45,.58,1),(1.,.965,.91,1)); hz=mr(nt,cd.outputs['View Distance'],6000.,42000.,0.,.85); col=mixc(nt,hz,col,(.40,.56,.78,1)); emis(nt,col,.80+.55*q,M(nt,'MULTIPLY',M(nt,'MULTIPLY',al,near),M(nt,'MULTIPLY',graz(nt),.62)))
# ---- air wisps: wide, very faint smoke threads with soft edges that bend around the body
ar=D.objects.new('AIR_ROOT',None); FX.objects.link(ar); random.seed(3)
m,nt,N,L=newmat('M_AirFlow'); at=lambda n:(lambda x:(setattr(x,'attribute_name',n),x.outputs['Fac'])[1])(N('ShaderNodeAttribute')); tm=N('ShaderNodeValue'); tm.name='TIME'; lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; soft=M(nt,'POWER',M(nt,'SUBTRACT',1.,lw.outputs['Facing']),2.6); ph=M(nt,'FRACT',M(nt,'SUBTRACT',at('ph'),tm.outputs[0])); pulse=M(nt,'MULTIPLY',M(nt,'POWER',ph,1.6),mr(nt,ph,1.,.86)); cd=N('ShaderNodeCameraData'); st=N('ShaderNodeValue'); st.name='STRENGTH'; st.outputs[0].default_value=.22
emis(nt,(.80,.92,1,1),1.5,M(nt,'MULTIPLY',M(nt,'MULTIPLY',M(nt,'MULTIPLY',soft,pulse),M(nt,'MULTIPLY',at('al'),mr(nt,cd.outputs['View Distance'],.8,2.2))),st.outputs[0]))
bm=bmesh.new(); al=bm.verts.layers.float.new('al'); phl=bm.verts.layers.float.new('ph')
for k in range(44):
    a=k*2.39996; r0=1.5*math.sqrt((k+.5)/44); off=random.random(); w=random.uniform(.008,.030); am=random.uniform(.2,.8); pts=[]; wob=random.random()*6
    for j in range(61):
        z=-2.6+j*.09; g=1/(1+math.exp(-(z+.40)/.24)); RR=math.sqrt(r0*r0+g*.95**2*math.exp(-max(0,z)*.35)); ex=1+.35*abs(math.cos(a)); t=max(0,z+.2); pts.append(Vector((math.cos(a)*RR*ex+.05*t*math.sin(z*2.1+wob),math.sin(a)*RR+.05*t*math.cos(z*2.7+wob),z)))
    ring=[]
    for j,p in enumerate(pts):
        d=(pts[min(j+1,60)]-pts[max(j-1,0)]).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); fade=min(1,j/16)*min(1,(60-j)/24)*am; rr=[]; wz=w*(.7+.9*j/60)
        for q in range(8): x=bm.verts.new(p+(u*math.cos(q*.7854)+v*math.sin(q*.7854))*wz); x[al]=fade; x[phl]=j/60*1.4+off; rr.append(x)
        ring.append(rr)
    for j in range(60):
        for q in range(8): bm.faces.new((ring[j][q],ring[j][(q+1)%8],ring[j+1][(q+1)%8],ring[j+1][q]))
me=D.meshes.new('AIR_Flow'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; af=D.objects.new('AIR_Flow',me); FX.objects.link(af); af.parent=ar; af.visible_shadow=False
# pressure cushion: no hard bowl, just a soft glow that breathes under the chest
m,nt,N,L=newmat('M_AirBow'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; tc=N('ShaderNodeTexCoord'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.6; ns.inputs['Detail'].default_value=4; ns.noise_dimensions='4D'; L(tc.outputs['Object'],ns.inputs['Vector']); tm=N('ShaderNodeValue'); tm.name='TIME'; L(tm.outputs[0],ns.inputs['W']); st=N('ShaderNodeValue'); st.name='STRENGTH'; st.outputs[0].default_value=.5; atr=N('ShaderNodeAttribute'); atr.attribute_name='al'
emis(nt,(.62,.86,1,1),1.5,M(nt,'MULTIPLY',M(nt,'MULTIPLY',atr.outputs['Fac'],mr(nt,ns.outputs[0],.36,.72)),M(nt,'MULTIPLY',st.outputs[0],M(nt,'POWER',M(nt,'SUBTRACT',1.,lw.outputs['Facing']),.5))))
bm=bmesh.new(); al=bm.verts.layers.float.new('al')
for lay in range(4):
    G=[]
    for i in range(16):
        rr=i/15*(.95-.1*lay); row=[]
        for q in range(48): a=q/48*6.2832; ex=1+.3*abs(math.cos(a)); x=bm.verts.new((math.cos(a)*rr*ex,math.sin(a)*rr,-.32-.085*lay+.40*(rr/.95)**2.2)); x[al]=max(0,1-(i/15)**2)**2*(.5-.09*lay); row.append(x)
        G.append(row)
    for i in range(15):
        for q in range(48): bm.faces.new((G[i][q],G[i][(q+1)%48],G[i+1][(q+1)%48],G[i+1][q]))
me=D.meshes.new('AIR_Bow'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; ab=D.objects.new('AIR_Bow',me); FX.objects.link(ab); ab.parent=ar; ab.visible_shadow=False
# particles: the air itself. Column of motes, density climbs with depth; GN bends them around the body, input Z scrolls the column
random.seed(9); pts=[]
def dens(z): return 7+125/(1+math.exp((z+24)/1.6))          # motes per metre of column; the jump is 24 m down
z=10.
while z>-58: z-=1/dens(z)/1.7; a=random.uniform(0,6.283); rr=3.6*math.sqrt(random.random()); pts.append((math.cos(a)*rr,math.sin(a)*rr,z))
T4=[(1,1,1),(-1,-1,1),(-1,1,-1),(1,-1,-1)]; bm=bmesh.new(); ce=bm.verts.layers.float_vector.new('ce')
for p in pts:
    tmp=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=random.uniform(.007,.015),matrix=Matrix.Translation(p)); [v.__setitem__(ce,Vector(p)) for v in tmp['verts']]
me=D.meshes.new('AIR_Motes'); bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; m,nt,N,L=newmat('M_AirMote'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; geo=N('ShaderNodeNewGeometry'); cd=N('ShaderNodeCameraData'); emis(nt,(.66,.88,1,1),2.2,M(nt,'MULTIPLY',M(nt,'POWER',M(nt,'SUBTRACT',1.,lw.outputs['Facing']),1.4),M(nt,'MULTIPLY',mr(nt,cd.outputs['View Distance'],.5,1.6),.85))); me.materials.append(m)
mo=D.objects.new('AIR_Motes',me); FX.objects.link(mo); mo.visible_shadow=False; g=GN('GN_MOTES',[('Z','NodeSocketFloat',0.),('R','NodeSocketFloat',.55)]); c=g.v('ADD',g.at('ce','FLOAT_VECTOR'),g.n('ShaderNodeCombineXYZ',{2:g.i.outputs['Z']}).outputs[0]); sp=g.n('ShaderNodeSeparateXYZ',{0:c}).outputs; rad=g.m('SQRT',g.m('ADD',g.m('MULTIPLY',sp[0],sp[0]),g.m('MULTIPLY',sp[1],sp[1]))); push=g.m('MULTIPLY',g.m('MULTIPLY',g.ss(sp[2],-1.1,-.35),g.ss(sp[2],3.2,.6)),g.i.outputs['R']); r2=g.m('SQRT',g.m('ADD',g.m('MULTIPLY',rad,rad),g.m('MULTIPLY',push,push))); k=g.m('SUBTRACT',g.m('DIVIDE',r2,g.m('MAXIMUM',rad,.02)),1.); off=g.n('ShaderNodeCombineXYZ',{0:g.m('MULTIPLY',sp[0],k),1:g.m('MULTIPLY',sp[1],k),2:g.i.outputs['Z']}).outputs[0]; s=g.n('GeometryNodeSetPosition',{'Geometry':g.i.outputs['Geometry'],'Offset':off}); g.L.new(s.outputs[0],g.o.inputs[0]); md=mo.modifiers.new('M','NODES'); md.node_group=g.g
# ---- comp: black point + gentle contrast in scene-linear, then the old chain
ng=D.node_groups['COMP_FF']; N,L=ng.nodes,ng.links; gl=N['GLARE']; gl.inputs['Threshold'].default_value=2.2
if 'BLACKPT' not in N:
    ex=N.new('CompositorNodeColorBalance'); ex.name='BLACKPT'; ex.inputs['Type'].default_value=[i.identifier for i in ex.inputs['Type'].bl_rna.properties['default_value'].enum_items][1] if False else 'Offset/Power/Slope (ASC-CDL)'
    src_=gl.inputs['Image'].links[0].from_socket; L.new(src_,ex.inputs['Image']); L.new(ex.outputs['Image'],gl.inputs['Image'])
ex=N['BLACKPT']; print([(i.name,i.type,i.identifier) for i in ex.inputs])
for i in ex.inputs:
    if i.type=='RGBA' and i.name=='Offset': i.default_value=(-.010,-.010,-.0085,1)
    if i.type=='RGBA' and i.name=='Power': i.default_value=(1.14,1.14,1.12,1)
    if i.type=='RGBA' and i.name=='Slope': i.default_value=(1.10,1.10,1.10,1)
print('look ok',len(pts))
