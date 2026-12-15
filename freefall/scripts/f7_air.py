# clouds (cards of real VDB clouds + their ground shadows), air-flow streaks + pressure bow, compositor
import bpy, bmesh, math, random, os, glob
from mathutils import Vector, Matrix
D=bpy.data; sc=bpy.context.scene; FX=D.collections['06_FX']; T=D.collections['01_Terrain']; W=D.objects['W_ROOT']
for o in [o for o in D.objects if o.name.startswith(('CLOUD_','AIR_'))]: D.objects.remove(o)
for m in [m for m in D.materials if m.name.startswith(('M_Cloud','M_Air'))]: D.materials.remove(m)
random.seed(12); CP=sorted(glob.glob(r"D:\3d shorts\freefall\assets\clouds\cloud*.png")); mats=[]
for p in CP:
    i=D.images.load(p,check_existing=True); i.alpha_mode='STRAIGHT'; pair=[]
    for sh in(0,1):
        m=D.materials.new('M_Cloud'+('Sh' if sh else '')+os.path.basename(p)[5]); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tx=N('ShaderNodeTexImage'); tx.image=i; tx.extension='CLIP'; o=N('ShaderNodeOutputMaterial'); tr=N('ShaderNodeBsdfTransparent'); e=N('ShaderNodeEmission'); mx=N('ShaderNodeMixShader')
        a=N('ShaderNodeMapRange'); a.inputs[1].default_value=.10; a.inputs[2].default_value=1.0; a.interpolation_type='SMOOTHSTEP'; L(tx.outputs['Alpha'],a.inputs[0]); af=a.outputs[0]
        # fade when the camera comes close, so falling through a cloud is a soft white-out, not a card
        cd=N('ShaderNodeCameraData'); fd=N('ShaderNodeMapRange'); fd.inputs[1].default_value=15; fd.inputs[2].default_value=400; L(cd.outputs['View Distance'],fd.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(af,mu.inputs[0]); L(fd.outputs[0],mu.inputs[1]); af=mu.outputs[0]
        if sh: e.inputs[0].default_value=(.03,.06,.11,1); m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=.42; L(af,m2.inputs[0]); af=m2.outputs[0]
        else:
            gm=N('ShaderNodeMix'); gm.data_type='RGBA'; gm.inputs[0].default_value=.45; c=[i for i in gm.inputs if i.type=='RGBA']; L(tx.outputs[0],c[0]); c[1].default_value=(.50,.55,.62,1); L(next(q for q in gm.outputs if q.type=='RGBA'),e.inputs[0]); e.inputs[1].default_value=2.0
        L(af,mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; pair.append(m)
    mats.append(pair)
def card(x,y,z,s,k,rot):
    for sh in(0,1):
        n=f'CLOUD_{"sh" if sh else ""}{len(D.objects)}'; me=D.meshes.new(n); h=s/2; me.from_pydata([(-h,-h,0),(h,-h,0),(h,h,0),(-h,h,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(mats[k%len(mats)][sh]); o=D.objects.new(n,me); T.objects.link(o); o.parent=W; o.visible_shadow=False; o.visible_diffuse=False
        # shadow falls along the sun direction
        o.location=(x,y,z) if not sh else (x+z*1.11*.766,y-z*1.11*.643,14+random.random()); o.rotation_euler[2]=rot
placed=[]
for k in range(64):
    for _ in range(80):
        x,y=random.uniform(-15000,15000),random.uniform(-15000,15000); s=random.uniform(1300,4200); 
        if math.hypot(x,y)>2300+s*.45 and all(math.hypot(x-a,y-b)>(s+c)*.42 for a,b,c in placed): break
    placed.append((x,y,s)); card(x,y,random.uniform(1500,2100),s,k,random.choice((0,.4,-.5,.25,-.2)))    # small turns only: the baked sun side must stay right
# ---- air flow: streaks that come up from below and split around the body (AIR_ROOT sits at the hips, wind along +Z)
ar=D.objects.new('AIR_ROOT',None); FX.objects.link(ar)
m=D.materials.new('M_AirFlow'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.62,.86,1,1); e.inputs[1].default_value=2.2; t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader')
at=N('ShaderNodeAttribute'); at.attribute_name='al'; ph=N('ShaderNodeAttribute'); ph.attribute_name='ph'; tm=N('ShaderNodeValue'); tm.name='TIME'; tm.outputs[0].default_value=.3
s=N('ShaderNodeMath'); s.operation='SUBTRACT'; L(ph.outputs['Fac'],s.inputs[0]); L(tm.outputs[0],s.inputs[1]); fr=N('ShaderNodeMath'); fr.operation='FRACT'; L(s.outputs[0],fr.inputs[0]); pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.2; L(fr.outputs[0],pw.inputs[0]); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(pw.outputs[0],mu.inputs[0]); L(at.outputs['Fac'],mu.inputs[1]); st=N('ShaderNodeMath'); st.operation='MULTIPLY'; st.name='STRENGTH'; st.inputs[1].default_value=.75; cd=N('ShaderNodeCameraData'); cf=N('ShaderNodeMapRange'); cf.inputs[1].default_value=.7; cf.inputs[2].default_value=2.0; L(cd.outputs['View Distance'],cf.inputs[0]); m3=N('ShaderNodeMath'); m3.operation='MULTIPLY'; L(mu.outputs[0],m3.inputs[0]); L(cf.outputs[0],m3.inputs[1]); L(m3.outputs[0],st.inputs[0])
L(st.outputs[0],mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'
bm=bmesh.new(); al=bm.verts.layers.float.new('al'); phl=bm.verts.layers.float.new('ph')
for k in range(84):
    a=k*2.39996; r0=.95*math.sqrt((k+.5)/84)*1.35; off=random.random(); w=random.uniform(.0016,.0034); pts=[]
    for j in range(65):
        z=-2.4+j*.075; g=1/(1+math.exp(-(z+.40)/.24)); R=math.sqrt(r0*r0+g*.95**2*math.exp(-max(0,z)*.35)); ex=1+.35*abs(math.cos(a)); pts.append(Vector((math.cos(a)*R*ex,math.sin(a)*R,z)))
    ring=[]
    for j,p in enumerate(pts):
        d=(pts[min(j+1,64)]-pts[max(j-1,0)]).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); fade=min(1,j/14)*min(1,(64-j)/18); rr=[]
        for q in range(4): x=bm.verts.new(p+(u*math.cos(q*1.5708)+v*math.sin(q*1.5708))*w); x[al]=fade; x[phl]=j/64*1.6+off; rr.append(x)
        ring.append(rr)
    for j in range(64):
        for q in range(4): bm.faces.new((ring[j][q],ring[j][(q+1)%4],ring[j+1][(q+1)%4],ring[j+1][q]))
me=D.meshes.new('AIR_Flow'); bm.to_mesh(me); bm.free(); me.materials.append(m); af=D.objects.new('AIR_Flow',me); FX.objects.link(af); af.parent=ar; af.visible_shadow=False
# pressure bow: a shallow glowing cushion under the chest
m=D.materials.new('M_AirBow'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.28; e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.45,.78,1,1); e.inputs[1].default_value=1.8; t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); at=N('ShaderNodeAttribute'); at.attribute_name='al'; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(lw.outputs['Facing'],mu.inputs[0]); L(at.outputs['Fac'],mu.inputs[1]); st=N('ShaderNodeMath'); st.name='STRENGTH'; st.operation='MULTIPLY'; st.inputs[1].default_value=.55; L(mu.outputs[0],st.inputs[0]); L(st.outputs[0],mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'
bm=bmesh.new(); al=bm.verts.layers.float.new('al'); G=[]
for i in range(20):
    rr=i/19*.95; row=[]
    for q in range(64): a=q/64*6.2832; ex=1+.25*abs(math.cos(a)); x=bm.verts.new((math.cos(a)*rr*ex,math.sin(a)*rr,-.50+.42*(rr/.95)**2.2)); x[al]=max(0,1-(rr/.95)**2)**1.6; row.append(x)
    G.append(row)
for i in range(19):
    for q in range(64): bm.faces.new((G[i][q],G[i][(q+1)%64],G[i+1][(q+1)%64],G[i+1][q]))
me=D.meshes.new('AIR_Bow'); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(p,'use_smooth',True) for p in me.polygons]; ab=D.objects.new('AIR_Bow',me); FX.objects.link(ab); ab.parent=ar; ab.visible_shadow=False
# ---- the glass roof's glint: a star card above the station, keyed by sc['glint']
for o in [o for o in D.objects if o.name=='W_Glint']: D.objects.remove(o)
sc['glint']=1.0; m=D.materials.get('M_Glint') or D.materials.new('M_Glint'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
def mt(op,a,b=0.):
    n=N('ShaderNodeMath'); n.operation=op
    for i,x in enumerate((a,b)):
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: L(x,n.inputs[i])
    return n.outputs[0]
tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp.inputs[0]); ax,ay=mt('ABSOLUTE',sp.outputs[0]),mt('ABSOLUTE',sp.outputs[1]); r2=mt('ADD',mt('MULTIPLY',ax,ax),mt('MULTIPLY',ay,ay)); core=mt('DIVIDE',.0012,mt('ADD',r2,.0012)); ray=mt('DIVIDE',.00035,mt('ADD',mt('MULTIPLY',ax,ay),.00035)); fall=mt('MAXIMUM',mt('SUBTRACT',1.,mt('SQRT',r2)),0.); v=mt('MULTIPLY',mt('ADD',core,mt('MULTIPLY',ray,.8)),mt('POWER',fall,3.)); at=N('ShaderNodeAttribute'); at.attribute_type='VIEW_LAYER'; at.attribute_name='glint'
e=N('ShaderNodeEmission'); e.inputs[0].default_value=(1,.95,.82,1); L(mt('MULTIPLY',mt('MULTIPLY',v,at.outputs['Fac']),14.),e.inputs[1]); t=N('ShaderNodeBsdfTransparent'); ad=N('ShaderNodeAddShader'); L(t.outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); o=N('ShaderNodeOutputMaterial'); L(ad.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'
me=D.meshes.new('W_Glint'); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); me.materials.append(m); gl=D.objects.new('W_Glint',me); T.objects.link(gl); gl.parent=W; gl.location=(0,0,40); gl.scale=(420,420,1); gl.visible_shadow=False; gl.visible_diffuse=False
for n in D.materials['M_Glove'].node_tree.nodes:
    if n.type=='VALTORGB': n.color_ramp.elements[0].color=(.010,.0065,.005,1); n.color_ramp.elements[1].color=(.040,.022,.014,1)
# ---- comp
ng=D.node_groups.get('COMP_FF'); 
if ng: D.node_groups.remove(ng)
src=open(r"D:\3d shorts\meteor\scripts\m6_comp.py").read().replace('COMP_Meteor','COMP_FF').replace("= 1.6\n","= 1.8\n"); exec(src)
# glassier shards
nt=D.materials['M_ShardGlass'].node_tree
for n in nt.nodes:
    if n.type=='FRESNEL': n.inputs[0].default_value=1.5
    if n.type=='BSDF_GLOSSY': n.inputs[0].default_value=(.62,.70,.72,1)
print('clouds',len(placed),'cards',len(CP))
