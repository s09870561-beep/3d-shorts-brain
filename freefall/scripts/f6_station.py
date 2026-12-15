# Station train shed: iron trusses, glazing bars, 1150 separate panes, brick side walls, platform + track. Impact zone = Voronoi shards (GN, driven by time T).
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
D=bpy.data; sc=bpy.context.scene; ST=D.collections['05_Station']; FX=D.collections['06_FX']; random.seed(917)
for o in [o for o in D.objects if o.name.startswith('ST_')]: D.objects.remove(o)
for m in [m for m in D.meshes if m.name.startswith('ST_') and not m.users]: D.meshes.remove(m)
W=D.objects['W_ROOT']
HW,EZ,RZ,HL=11.0,7.5,13.0,30.0; SL=math.hypot(HW,RZ-EZ); ca,sa=HW/SL,(RZ-EZ)/SL      # half width, eave, ridge, half length
IMP=Vector((2.9,2.0))                                                                    # impact (x,y) on the +x slope
def slope(s,u,y,off=0): return Vector((s*(HW-u*ca)+s*sa*off,y,EZ+u*sa+ca*off))            # u from eave to ridge, off = outwards
def mat(n): return D.materials[n]
for n in('factory_brick','green_metal_rust'):
    nt=mat(n).node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); ro=b.inputs['Roughness']
    if ro.links and ro.links[0].from_node.type!='MAP_RANGE':
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.5; mr.inputs[4].default_value=.92; s0=ro.links[0].from_socket; nt.links.new(s0,mr.inputs[0]); nt.links.new(mr.outputs[0],ro)
    b.inputs['Metallic'].default_value=0
    mp=next(x for x in nt.nodes if x.type=='MAPPING'); k=1/1.5 if 'brick' in n else 1.0; mp.inputs['Scale'].default_value=(k,k,k)
def glassmat(name,tint,edge,fr=1.45):
    m=D.materials.get(name) or D.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    o=N('ShaderNodeOutputMaterial'); f=N('ShaderNodeFresnel'); f.inputs[0].default_value=fr; g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.05; g.inputs[0].default_value=(.8,.8,.8,1); t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=tint; mx=N('ShaderNodeMixShader'); L(f.outputs[0],mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(g.outputs[0],mx.inputs[2])
    out=mx.outputs[0]
    if edge:
        lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.2; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=edge; L(lw.outputs['Fresnel'],mu.inputs[0]); e=N('ShaderNodeEmission'); e.inputs[0].default_value=(.70,.86,1,1); L(mu.outputs[0],e.inputs[1]); ad=N('ShaderNodeAddShader'); L(out,ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); out=ad.outputs[0]
    else:       # soot and dust on old roof glass
        tc=N('ShaderNodeTexCoord'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.9; ns.inputs['Detail'].default_value=6; L(tc.outputs['Object'],ns.inputs['Vector']); cr=N('ShaderNodeMapRange'); cr.inputs[1].default_value=.45; cr.inputs[2].default_value=.75; cr.inputs[3].default_value=.05; cr.inputs[4].default_value=.38; L(ns.outputs[0],cr.inputs[0]); d=N('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value=(.55,.56,.52,1); m2=N('ShaderNodeMixShader'); L(cr.outputs[0],m2.inputs[0]); L(out,m2.inputs[1]); L(d.outputs[0],m2.inputs[2]); out=m2.outputs[0]
    L(out,o.inputs[0]); m.surface_render_method='BLENDED'; return m
MG=glassmat('M_RoofGlass',(.86,.92,.90,1),0); MS=glassmat('M_ShardGlass',(.80,.86,.84,1),.9,1.8)
def plain(n,c,r,e=0):
    m=D.materials.get(n) or D.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=r; b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=e; return m
ME=plain('M_ShardEdge',(.45,.75,.65,1),.2,.9)
class B:                                       # box builder with UVs in metres
    def __init__(s): s.bm=bmesh.new(); s.uv=s.bm.loops.layers.uv.new('UV')
    def beam(s,a,b,w,h,up=Vector((0,0,1))):
        a,b=Vector(a),Vector(b); y=(b-a); L=y.length; y.normalize(); x=y.cross(up); x=x.normalized() if x.length>1e-4 else Vector((1,0,0)); z=x.cross(y); r=random.random()*7
        P=[[a+x*i*w/2+z*j*h/2+y*k*L for k in (0,1)] for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; V=[[s.bm.verts.new(p) for p in q] for q in P]
        for i in range(4):
            j=(i+1)%4; f=s.bm.faces.new((V[i][0],V[j][0],V[j][1],V[i][1])); d=w if i%2==0 else h
            for l,(u,v) in zip(f.loops,((0,0),(d,0),(d,L),(0,L))): l[s.uv].uv=(u+r+i*.3,v+r)
        for k in(0,1):
            f=s.bm.faces.new([V[i][k] for i in (range(4) if k else (3,2,1,0))])
            for l,(u,v) in zip(f.loops,((0,0),(w,0),(w,h),(0,h))): l[s.uv].uv=(u,v)
    def quad(s,P,du,dv):
        f=s.bm.faces.new([s.bm.verts.new(p) for p in P]); 
        for l,(u,v) in zip(f.loops,((0,0),(du,0),(du,dv),(0,dv))): l[s.uv].uv=(u,v)
    def done(s,name,m,col=ST):
        me=D.meshes.new(name); bmesh.ops.recalc_face_normals(s.bm,faces=s.bm.faces) if name!='ST_Glass' else None; s.bm.to_mesh(me); s.bm.free(); me.materials.append(m); o=D.objects.new(name,me); col.objects.link(o); o.parent=W; return o
iron=B()
for k in range(13):                            # trusses every 5 m
    y=-HL+5*k
    for s in(1,-1):
        iron.beam(slope(s,0,y,-.18),slope(s,SL,y,-.18),.14,.30); iron.beam((s*HW,y,EZ-.2),(0,y,EZ+1.3),.05,.05)
        for u,x2 in((SL*.25,.72),(SL*.5,.46),(SL*.75,.22)):
            t=slope(s,u,y,-.3); bx=s*HW*x2; bz=EZ-.2+1.5*(1-x2); iron.beam(t,(bx,y,bz),.06,.06); t2=slope(s,u+SL*.2,y,-.3); iron.beam(t2,(bx,y,bz),.035,.035)
        iron.beam((s*(HW-.1),y,0),(s*(HW-.1),y,EZ),.22,.22,Vector((0,1,0))); iron.beam((s*(HW-.1),y,EZ-1.6),slope(s,1.7,y,-.3),.09,.09)
    iron.beam((0,y,EZ+1.3),(0,y,RZ-.2),.06,.06,Vector((0,1,0)))
for s in(1,-1):
    for u in(0.05,SL*.2,SL*.4,SL*.6,SL*.8,SL-.06): iron.beam(slope(s,u,-HL,-.06),slope(s,u,HL,-.06),.09,.14)
iron.beam((0,-HL,RZ+.05),(0,HL,RZ+.05),.35,.18); iron.done('ST_Iron',mat('green_metal_rust'))
NC,NR=80,7; cw=2*HL/NC; rh=SL/NR
iu=(HW-IMP.x)/ca; ci,ri=int((IMP.y+HL)/cw),int(iu/rh); HOLE={(1,c,r) for c in range(ci-2,ci+3) for r in range(ri-1,ri+2)}
bars=B(); glass=B(); panes=[]
for s in(1,-1):
    for c in range(NC+1):
        y=-HL+c*cw
        for r in range(NR):
            broken=s==1 and (s,c,r) in HOLE and (s,c-1,r) in HOLE
            if not broken: bars.beam(slope(s,r*rh,y,.0),slope(s,(r+1)*rh,y,.0),.032,.055)
    for c in range(NC):
        for r in range(NR):
            q=[slope(s,r*rh+.01,-HL+c*cw+.016,.02),slope(s,(r+1)*rh+.02,-HL+c*cw+.016,.02),slope(s,(r+1)*rh+.02,-HL+(c+1)*cw-.016,.02),slope(s,r*rh+.01,-HL+(c+1)*cw-.016,.02)]
            if (s,c,r) in HOLE: panes.append((c,r))
            elif random.random()>.012: glass.quad(q,cw,rh)
bars.done('ST_Bars',mat('green_metal_rust')); g=glass.done('ST_Glass',MG); g.visible_shadow=False
for yy,nm in((-HL,'a'),(HL,'b')):              # glazed gable ends
    gb=B(); gg=B()
    for i in range(23):
        x=-HW+i; zt=EZ+(HW-abs(x))*sa/ca; gb.beam((x,yy,4.6),(x,yy,max(zt,4.7)),.07,.10,Vector((0,1,0)))
    for z in(4.6,6.05,7.5,9.0,10.5,11.9): hw=HW if z<=EZ else (RZ-z)*ca/sa; gb.beam((-hw,yy,z),(hw,yy,z),.07,.10)
    f=gg.bm.faces.new([gg.bm.verts.new(p) for p in((-HW,yy,4.6),(HW,yy,4.6),(HW,yy,EZ),(0,yy,RZ),(-HW,yy,EZ))]); gb.done('ST_Gable_'+nm,mat('green_metal_rust')); o=gg.done('ST_GableGlass_'+nm,MG); o.visible_shadow=False
wall=B()
for s in(1,-1):                                # brick side walls with tall openings between piers
    x=s*(HW+.35)
    for k in range(12):
        y=-HL+5*k; wall.beam((x,y,0),(x,y+1.5,0),.6,.01); 
        for (y0,y1,z0,z1) in((y,y+1.3,0,EZ+.1),(y+1.3,y+5,0,1.6),(y+1.3,y+5,5.6,EZ+.1)): wall.beam((x,y0,(z0+z1)/2),(x,y1,(z0+z1)/2),.6,z1-z0)
wall.done('ST_Brick',mat('factory_brick'))
# floor: platforms either side of one track
import os
def pbr(n,base,scale,tint=None):
    m=D.materials.get(n) or D.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); 
    if any(x.type=='TEX_IMAGE' for x in nt.nodes): return m
    N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; L(tc.outputs['UV'],mp.inputs[0]); P=r"D:\3d shorts\assets\polyhaven"+"\\"
    for suf,sock in(('_Diffuse_','Base Color'),('_Rough_','Roughness'),('_nor_gl_','Normal')):
        f=next((P+x for x in os.listdir(P) if x.startswith(base+suf)),None); t=N('ShaderNodeTexImage'); t.image=D.images.load(f,check_existing=True); L(mp.outputs[0],t.inputs[0]); t.image.colorspace_settings.name='sRGB' if 'Diff' in suf else 'Non-Color'
        if sock=='Normal': nm=N('ShaderNodeNormalMap'); L(t.outputs[0],nm.inputs['Color']); L(nm.outputs[0],b.inputs['Normal'])
        else: L(t.outputs[0],b.inputs[sock])
    return m
fl=B()
for x0,x1 in((-HW,-1.7),(1.7,HW)): fl.beam(((x0+x1)/2,-HL,.45),((x0+x1)/2,HL,.45),x1-x0,1.1)
fl.done('ST_Platform',pbr('M_Platform','concrete_pavement_03',.5)); bed=B(); bed.beam((0,-HL-40,-.06),(0,HL+40,-.06),3.4,.2); bed.done('ST_Bed',pbr('M_Ballast','excavated_soil_wall',.5)); rl=B()
for s in(1,-1): rl.beam((s*.75,-HL-40,.17),(s*.75,HL+40,.17),.07,.15)
rl.done('ST_Rails',mat('green_metal_rust')); sl=B(); [sl.beam((-1.25,-HL+.65*i,.07),(1.25,-HL+.65*i,.07),.25,.12) for i in range(92)]; sl.done('ST_Sleepers',pbr('M_Sleeper','brown_planks_09',1))
# ------------------------------------------------ shards
def clip(poly,a,b):
    n=b-a; mid=(a+b)/2; out=[]
    for i in range(len(poly)):
        p,q=poly[i],poly[(i+1)%len(poly)]; dp,dq=(p-mid).dot(n),(q-mid).dot(n)
        if dp<=0: out.append(p)
        if(dp<=0)!=(dq<=0): out.append(p+(q-p)*(dp/(dp-dq)))
    return out
bm=bmesh.new(); data=[]; nrm=(slope(1,1,0,1)-slope(1,1,0,0)).normalized(); rnd=lambda:Vector([random.gauss(0,1) for _ in range(3)]).normalized()
def solid(P,th,c,v,ax,w,sd,sg,sk,mf,ms):
    a=[bm.verts.new(p+nrm*th/2) for p in P]; b=[bm.verts.new(p-nrm*th/2) for p in P]
    F=[bm.faces.new(a),bm.faces.new(b[::-1])]; [setattr(f,'material_index',mf) for f in F]
    for k in range(len(P)): f=bm.faces.new((a[k],b[k],b[(k+1)%len(P)],a[(k+1)%len(P)])); f.material_index=ms
    data.extend((x,c,v,ax,w,sd,sg,sk) for x in a+b)
I2=Vector((iu,IMP.y))
for (c,r) in panes:
    u0,u1,y0,y1=r*rh+.01,(r+1)*rh+.02,-HL+c*cw+.016,-HL+(c+1)*cw-.016; near=(Vector(((u0+u1)/2,(y0+y1)/2))-I2).length; n=int(34 if near<1.3 else 20)
    S=[Vector((random.uniform(u0,u1),random.uniform(y0,y1))) for _ in range(n)]; rect=[Vector((u0,y0)),Vector((u1,y0)),Vector((u1,y1)),Vector((u0,y1))]
    for i,s_ in enumerate(S):
        poly=rect[:]
        for j,o in enumerate(S):
            if i!=j and len(poly)>2: poly=clip(poly,s_,o)
        if len(poly)<3: continue
        m=sum(poly,Vector((0,0)))/len(poly); ce=slope(1,m.x,m.y,.02); d=m-I2; R=d.length; hit=math.exp(-(R/1.05)**2); rad=(slope(1,m.x,m.y)-slope(1,I2.x,I2.y)); rad=rad.normalized() if rad.length>.01 else rnd()
        v=Vector((0,0,-1))*(4+58*hit*random.uniform(.25,1.05))+rad*(2+9*hit*random.uniform(.2,1.3))+Vector([random.gauss(0,1.1) for _ in range(3)]); sd=max(0,(R-.55)/38)+random.uniform(0,.006)
        edge=min(m.x-u0,u1-m.x,m.y-y0,y1-m.y)
        if hit<.35 and edge<.05 and random.random()<.55: v=Vector((0,0,-.5)); sd=random.uniform(.5,2.5)     # teeth left in the frame
        solid([slope(1,p.x,p.y,.02) for p in poly],.005,ce,v,rnd(),random.uniform(5,30)*(.4+hit),sd,1,.06,0,1)
for _ in range(2600):                        # glass dust and splinters, fastest of all
    R=abs(random.gauss(0,.8)); an=random.uniform(0,6.283); m=I2+Vector((math.cos(an),math.sin(an)))*R; q=.004+.010*random.random(); hit=math.exp(-(R/1.05)**2); ce=slope(1,m.x,m.y,.0); rad=(slope(1,m.x,m.y)-slope(1,I2.x,I2.y)).normalized()
    v=Vector((0,0,-1))*random.uniform(4,75)*(.3+hit)+rad*random.uniform(1,10)+Vector([random.gauss(0,2) for _ in range(3)]); e1,e2=rnd(),rnd()
    solid([ce+e1*q,ce+e2*q,ce-(e1+e2)*q*.6],.002,ce,v,rnd(),random.uniform(20,70),R/45,1,.35,0,1)
for c in range(ci-1,ci+3):                   # snapped glazing bars: three pieces each
    y=-HL+c*cw; u0,u1=(ri-1)*rh,(ri+2)*rh; cuts=[u0]+sorted(random.uniform(u0+.5,u1-.5) for _ in range(3))+[u1]
    for k in range(4):
        a,b=cuts[k],cuts[k+1]; m=(a+b)/2; ce=slope(1,m,y); R=(Vector((m,y))-I2).length; hit=math.exp(-(R/1.2)**2); ends=k in(0,3)
        v=Vector((0,0,-1))*(2+20*hit)+Vector([random.gauss(0,1.2) for _ in range(3)]); P=[slope(1,a,y-.016),slope(1,b,y-.016),slope(1,b,y+.016),slope(1,a,y+.016)]
        solid(P,.05,ce,v if not ends else Vector((0,0,-.6)),rnd(),random.uniform(2,9)*(0.12 if ends else 1),R/40+(1.4 if ends and random.random()<.7 else 0),1,.05,2,2)
me=D.meshes.new('ST_Shards'); bm.verts.index_update(); rows=sorted((d[0].index,)+d[1:] for d in [(x[0],)+x[1:] for x in data]) if False else sorted([(d[0].index,)+d[1:] for d in data],key=lambda d:d[0]); bm.to_mesh(me); bm.free()
for n,k in(('sc',1),('sv',2),('sax',3)): a=me.attributes.new(n,'FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',[x for d in rows for x in d[k]])
for n,k in(('sw',4),('sd',5),('sg',6),('sk',7)): a=me.attributes.new(n,'FLOAT','POINT'); a.data.foreach_set('value',[float(d[k]) for d in rows])
for m in(MS,ME,mat('green_metal_rust')): me.materials.append(m)
sh=D.objects.new('ST_Shards',me); FX.objects.link(sh); sh.parent=W; sh.visible_shadow=False
ng=D.node_groups.get('GN_Shards'); 
if ng: D.node_groups.remove(ng)
ng=D.node_groups.new('GN_Shards','GeometryNodeTree'); ng.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket(name='T',in_out='INPUT',socket_type='NodeSocketFloat'); ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N,L=ng.nodes,ng.links; gi=N.new('NodeGroupInput'); go=N.new('NodeGroupOutput')
def na(n,t): x=N.new('GeometryNodeInputNamedAttribute'); x.data_type=t; x.inputs['Name'].default_value=n; return x.outputs['Attribute']
def mm(op,a,b):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,x in enumerate((a,b)):
        if isinstance(x,(int,float)): n.inputs[i].default_value=x
        else: L.new(x,n.inputs[i])
    return n.outputs[0]
Te=mm('MAXIMUM',mm('SUBTRACT',gi.outputs['T'],na('sd','FLOAT')),0.); pos=N.new('GeometryNodeInputPosition'); vr=N.new('ShaderNodeVectorRotate'); L.new(pos.outputs[0],vr.inputs['Vector']); L.new(na('sc','FLOAT_VECTOR'),vr.inputs['Center']); L.new(na('sax','FLOAT_VECTOR'),vr.inputs['Axis']); L.new(mm('MULTIPLY',na('sw','FLOAT'),Te),vr.inputs['Angle'])
vt=N.new('ShaderNodeVectorMath'); vt.operation='SCALE'; L.new(na('sv','FLOAT_VECTOR'),vt.inputs[0]); L.new(mm('DIVIDE',Te,mm('ADD',mm('MULTIPLY',na('sk','FLOAT'),Te),1.)),vt.inputs['Scale']); cz=N.new('ShaderNodeCombineXYZ'); L.new(mm('MULTIPLY',mm('MULTIPLY',mm('MULTIPLY',Te,Te),na('sg','FLOAT')),-4.9),cz.inputs['Z'])
a1=N.new('ShaderNodeVectorMath'); L.new(vr.outputs[0],a1.inputs[0]); L.new(vt.outputs[0],a1.inputs[1]); a2=N.new('ShaderNodeVectorMath'); L.new(a1.outputs[0],a2.inputs[0]); L.new(cz.outputs[0],a2.inputs[1]); sp=N.new('ShaderNodeSeparateXYZ'); L.new(a2.outputs[0],sp.inputs[0]); co=N.new('ShaderNodeCombineXYZ'); L.new(sp.outputs[0],co.inputs[0]); L.new(sp.outputs[1],co.inputs[1]); L.new(mm('MAXIMUM',sp.outputs[2],1.004),co.inputs[2]); se=N.new('GeometryNodeSetPosition'); L.new(gi.outputs['Geometry'],se.inputs['Geometry']); L.new(co.outputs[0],se.inputs['Position']); L.new(se.outputs[0],go.inputs[0])
md=sh.modifiers.new('Shards','NODES'); md.node_group=ng; ident=next(i.identifier for i in ng.interface.items_tree if getattr(i,'name','')=='T'); sock=getattr(md.properties.inputs,ident)
for f,T in((1,0.),(916,0.),(935,.16),(949,.60),(979,1.5),(1042,3.6)): sock.value=T; sock.keyframe_insert('value',frame=f)
act=sh.animation_data.action
for fc in [fc for la in act.layers for s in la.strips for cb in s.channelbags for fc in cb.fcurves]:
    for k in fc.keyframe_points: k.interpolation='LINEAR'
sc['imp']=[IMP.x,IMP.y,EZ+iu*sa]; print('shard faces',len(me.polygons),'panes',len(panes),'impact z',EZ+iu*sa)
