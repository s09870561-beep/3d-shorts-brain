"""The set: crowd, umbrellas, towels, towers, and the graphic elements (arrows, rings, ruler, cut faces, drops, flecks)."""
import bpy,math,numpy as np
from mathutils import Matrix,Vector,Quaternion
D=bpy.data;S=bpy.context.scene;CL="D:/3d shorts/ripcurrent/clips/"
def link(o,c):
    for k in list(o.users_collection):k.objects.unlink(o)
    D.collections[c].objects.link(o);return o
def obj(name,me,col):
    o=D.objects.get(name)
    if o:old=o.data;o.data=me;(old.users==0) and D.meshes.remove(old)
    else:o=D.objects.new(name,me);D.collections[col].objects.link(o)
    return o
def emi(name,c,k=1.5,alpha=False):
    m=D.materials.get(name) or D.materials.new(name);m.use_nodes=True;n=NT(m.node_tree);e=n.n("ShaderNodeEmission",{"Color":(*c,1),"Strength":k},name="E").outputs[0]
    if alpha:e=n.n("ShaderNodeMixShader",{0:attr(n,"a"),1:n.n("ShaderNodeBsdfTransparent").outputs[0],2:e}).outputs[0]
    n.n("ShaderNodeOutputMaterial",(e,));return m
def plain(name,c,r=.8):
    m=D.materials.get(name) or D.materials.new(name);m.use_nodes=True;n=NT(m.node_tree);p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":(*c,1),"Roughness":r});n.n("ShaderNodeOutputMaterial",(p.outputs[0],));return m
# ------------------------------------------------ poses made by hand
DOWN={"upper_arm.L":R(("y",17)),"upper_arm.R":R(("y",-17))}
def arms(l=(0,0,0),r=(0,0,0),el=0,er=0):
    "arm angles from hanging down: (forward, out to the side, twist); elbows bend forward"
    P={}
    for s,a,e,k in(("L",l,el,1),("R",r,er,-1)):P["upper_arm."+s]=R(("y",17*k),("z",a[2]*k),("y",-a[1]*k),("x",-a[0]));P["forearm."+s]=R(("x",-e))
    return P
def legs(l=(0,0),r=(0,0),kl=0,kr=0,pt=0):
    P={}
    for s,a,e,k in(("L",l,kl,1),("R",r,kr,-1)):P["thigh."+s]=R(("y",-a[1]*k),("x",-a[0]));P["shin."+s]=R(("x",e));P["foot."+s]=R(("x",pt))
    return P
def fist(k,sides="LR"):
    "fingers curl towards the palm, 0 open .. 1 closed"
    P={}
    for s in sides:
        ax=Vector((.15,1,.1)) if s=="L" else Vector((.15,-1,-.1));ax.normalize()
        for f in("f_index","f_middle","f_ring","f_pinky"):
            for i,d in((1,62),(2,85),(3,50)):P["%s.0%d.%s"%(f,i,s)]=Matrix.Rotation(math.radians(d*k),3,ax)
    return P
SITG={**arms((-30,16,0),(-30,16,0),14,14),**legs((86,12),(80,12),62,42,10),"spine.001":R(("x",6)),"spine.002":R(("x",6)),"head":R(("x",-4))}
LIE={**arms((0,22,0),(160,30,0),20,70),**legs((4,8),(18,6),8,42,25)}
def crawl(ph):
    "front crawl for a body lying face down; ph counts stroke cycles"
    P={};rl=math.sin(2*math.pi*ph)*24
    for s,k,o in(("L",1,0.),("R",-1,.5)):
        q=(ph+o)%1.;a=-180+360*q;rec=max(0,math.sin((q-.5)*2*math.pi)) if q>.5 else 0;pull=math.sin(q*2*math.pi) if q<.5 else 0
        P["upper_arm."+s]=R(("y",(17+rec*-38)*k),("x",a));P["forearm."+s]=R(("x",-(12+68*rec+38*pull)));P["hand."+s]=R(("x",-8+20*rec))
        w=math.sin(2*math.pi*(ph*3+o));P["thigh."+s]=R(("x",-6+13*w));P["shin."+s]=R(("x",9-9*math.cos(2*math.pi*(ph*3+o))));P["foot."+s]=R(("x",48))
    P["spine"]=R(("z",rl*.6));P["spine.002"]=R(("z",rl*.5));P["neck"]=R(("x",-18),("z",-rl*.4));P["head"]=R(("x",-16),("z",-rl*.6));return P
def tread(t,up=0.):
    "upright in deep water, hands sculling"
    a=math.sin(t*3.4);b=math.sin(t*2.9+1);return {**arms((34+10*a,52+14*b,0),(34-10*a,52+14*b,0),34,34),**legs((24+14*b,8),(24-14*b,8),40+20*a,40-20*a,30),"head":R(("x",-6-8*up))}
def lay(d):"d=+1 face down, -1 face up, 0 upright; head towards the beach (-y)";return Quaternion((1,0,0),math.radians(90*d))
# ------------------------------------------------ crowd: posed copies with shared meshes
def bake(name,p,P,q=None,drop="feet",ratio=1.):
    p.set(P,(0,0,0),q=q,feet=drop=="feet");bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();e=p.mesh.evaluated_get(dg);me=D.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);me.transform(p.mesh.matrix_world)
    if drop=="low":
        z=min(v.co.z for v in me.vertices);me.transform(Matrix.Translation((0,0,-z-.02)))
    if ratio<1:
        o=D.objects.new("t",me);S.collection.objects.link(o);d=o.modifiers.new("d","DECIMATE");d.ratio=ratio;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();m2=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);D.objects.remove(o);D.meshes.remove(me);me=m2
    old=D.meshes.get(name);me.name=name+"_";
    if old:old.user_remap(me);D.meshes.remove(old)
    me.name=name;me.use_fake_user=True;return me
def towel_mat(i,a,b,f):
    m=D.materials.get("M_Towel%d"%i) or D.materials.new("M_Towel%d"%i);m.use_nodes=True;n=NT(m.node_tree);y=n.n("ShaderNodeSeparateXYZ",(n.n("ShaderNodeTexCoord").outputs["Object"],)).outputs[1];k=n.m("GREATER_THAN",n.m("FRACT",n.m("MULTIPLY",y,f)),.5);p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":n.mix(k,(*a,1),(*b,1)),"Roughness":.95});n.n("ShaderNodeOutputMaterial",(p.outputs[0],));return m
def towel_mesh(i,mat):
    xs,ys=np.linspace(-.5,.5,9),np.linspace(-.95,.95,17);r=np.random.default_rng(i);v=[(x+.02*math.sin(y*5+i),y,.02+.012*r.random()) for y in ys for x in xs];f=[(j*9+k,j*9+k+1,j*9+k+10,j*9+k+9) for j in range(16) for k in range(8)]
    me=D.meshes.get("TOWEL%d"%i) or D.meshes.new("TOWEL%d"%i);me.clear_geometry();me.from_pydata(v,[],f);me.materials.clear();me.materials.append(mat);me.polygons.foreach_set("use_smooth",np.ones(len(f),bool));return me
def crowd():
    r=np.random.default_rng(11);C=D.collections["04_Beach_Props"]
    for o in[o for o in D.objects if o.name.startswith(("CR_","TW_","UM_"))]:D.objects.remove(o)
    B={"stand":[],"sit":[],"lie":[]}
    for n in("G1","G2","G3","F1","F2","F3"):
        p=PP[n];c=Clip(CL+"idle.npz",p);B["stand"].append(bake("B_st_"+n,p,c.at(40+len(B["stand"])*37)[0],ratio=.5));B["sit"].append(bake("B_si_"+n,p,SITG,drop="low",ratio=.5));B["lie"].append(bake("B_li_"+n,p,LIE,q=lay(-1),drop="low",ratio=.5))
        c=Clip(CL+"walk.npz",p);B.setdefault("walk",[]).append(bake("B_wa_"+n,p,c.at(3+len(B["walk"] if "walk" in B else [])*5)[0],ratio=.5))
    B["stand"]+=[D.objects[n].data for n in("M_SWIM_A","M_SWIM_B","W_STAND")]
    T=[towel_mesh(i,towel_mat(i,*a)) for i,a in enumerate((((.55,.10,.08),(.70,.68,.62),5.),((.05,.22,.45),(.70,.70,.66),4.),((.70,.50,.08),(.68,.66,.60),3.),((.05,.35,.30),(.60,.66,.60),6.),((.45,.10,.28),(.68,.55,.58),4.)))]
    U=umbrellas();cells=[]
    def add(pre,me,x,y,rz,dz=0.,s=1.,tilt=0.):
        o=D.objects.new("%s%03d"%(pre,len(C.objects)),me);C.objects.link(o);o.location=(x,y,ground(x,y)+dz);o.rotation_euler=(tilt,0,rz);o.scale=(s,)*3;return o
    for ix in range(-13,14):
        for iy in range(4):
            x=ix*5.6+r.uniform(-1.8,1.8);y=-9.5-iy*6.2+r.uniform(-1.6,1.6)
            if abs(x)<6.5 and y>-21:continue
            if r.random()<.26:continue
            a=r.uniform(-.5,.5);k=r.random()
            if k<.62:
                add("UM_",U[r.integers(len(U))],x+.9,y,a,-.10,1.,r.uniform(-.12,.12))
            for j in range(2 if r.random()<.6 else 1):
                tx_=x-.1-j*1.25;add("TW_",T[r.integers(5)],tx_,y,a);g=B["lie" if r.random()<.5 else "sit"];q=g[r.integers(len(g))]
                if r.random()<.82:add("CR_",q,tx_,y+(0 if q in B["lie"] else .3),a+math.pi,.03)
    for i in range(46):
        x=r.uniform(-85,85);y=r.uniform(-34,-1.0) if i>18 else r.uniform(-3.5,4.5)
        if abs(x)<(15 if y>-8 else 5):continue
        w=r.random()<.45;g=B["walk" if w else "stand"];add("CR_",g[r.integers(len(g))],x,y,(r.choice([1,-1])*math.pi/2 if w else r.uniform(0,6.28)),0)
    for n in("M_SWIM_A","M_SWIM_B","W_STAND","UMBRELLA","BUOY"):D.objects[n].hide_render=True;D.objects[n].location=(0,-200,0)
    return len([o for o in D.objects if o.name.startswith(("CR_","UM_","TW_"))])
def umbrellas():
    "colour versions of the downloaded umbrella: two-tone panels"
    base=D.objects["UMBRELLA"].data;sl=[m.name for m in base.materials];out=[]
    use=np.empty(len(base.polygons),np.int32);base.polygons.foreach_get("material_index",use);cnt=np.bincount(use,minlength=len(sl));z=np.array([p.center.z for p in base.polygons]);top=[i for i in range(len(sl)) if cnt[i] and z[use==i].mean()>1.7 and cnt[i]<120]
    for j,(a,b) in enumerate((((.55,.06,.05),(.74,.72,.68)),((.03,.20,.50),(.74,.72,.68)),((.74,.50,.05),(.74,.72,.68)),((.03,.36,.34),(.72,.70,.62)),((.60,.12,.28),(.74,.70,.64)),((.05,.12,.30),(.70,.45,.10)))):
        me=base.copy();me.name="UMB%d"%j
        for k,i in enumerate(top):me.materials[i]=plain("M_Umb%d%s"%(j,"ab"[k%2]),a if k%2==0 else b,.8)
        out.append(me)
    return out
def towers():
    "beachfront blocks far behind the dunes"
    C=D.collections["04_Beach_Props"];m=D.materials.get("M_Tower") or D.materials.new("M_Tower");m.use_nodes=True;n=NT(m.node_tree);P=n.n("ShaderNodeTexCoord").outputs["Object"];x,y,z=n.n("ShaderNodeSeparateXYZ",(P,)).outputs
    u=n.m("ADD",x,y);w=n.m("MULTIPLY",n.m("GREATER_THAN",n.m("FRACT",n.m("DIVIDE",z,3.2)),.42),n.m("GREATER_THAN",n.m("FRACT",n.m("DIVIDE",u,4.4)),.18));c=n.mix(w,n.n("ShaderNodeObjectInfo").outputs["Color"],(.16,.26,.34,1))
    p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":c,"Roughness":n.mr(w,0,1,.85,.25)}).outputs[0];k=n.m("SUBTRACT",1.,n.m("EXPONENT",n.m("DIVIDE",n.n("ShaderNodeCameraData").outputs["View Distance"],-1400.)));n.n("ShaderNodeOutputMaterial",(n.n("ShaderNodeMixShader",{0:k,1:p,2:n.n("ShaderNodeEmission",{"Color":(.36,.56,.78,1),"Strength":1.}).outputs[0]}).outputs[0],))
    r=np.random.default_rng(4)
    for o in[o for o in D.objects if o.name.startswith("TOWER")]:D.objects.remove(o)
    for i,x0 in enumerate((-330,-262,-205,-150,-96,-38,30,84,139,200,268,340)):
        h=[22,48,30,64,20,38,56,18,44,70,26,50][i];a,b=r.uniform(26,44)/2,r.uniform(16,22)/2;v=[(sx*a,sy*b,z_) for z_ in(0,h) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]+[(sx*a*.4,sy*b*.5,z_) for z_ in(h,h+4) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))];f=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)];f+=[tuple(q+8 for q in g) for g in f]
        me=D.meshes.new("TOWER");me.from_pydata(v,[],f);me.materials.append(m);o=D.objects.new("TOWER%02d"%i,me);C.objects.link(o);o.location=(x0,-150-r.uniform(0,50),1.);o.color=[(.72,.66,.56,1),(.74,.72,.70,1),(.62,.50,.42,1),(.70,.60,.48,1)][i%4]
# ------------------------------------------------ graphics
def arrow_geo(path,s0,s1,w,up=.0,head=2.3,hl=2.2,th=.05,a=1.,ref=(0,0,1.)):
    "arrow lying along path (n x 3) between arc lengths s0 and s1, flat side towards ref; a wider dark layer sits behind it so it reads on sand, foam and water"
    p=np.asarray(path,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];s0,s1=max(s0,0),min(s1,d[-1]);ref=np.array(ref,float)
    if s1-s0<w*.8:return None
    out=[]
    for g,off,c in((0.,0.,0.),(.11*w,-.05-.02*w,1.)):
        a0,a1=s0-g,s1+g*1.5;hb=max(a1-hl*w-g,a0+.05);ss_=np.r_[np.linspace(a0,hb,22),hb,np.linspace(hb,a1,5)[1:]];wd=np.r_[np.interp(np.linspace(0,1,22),[0,.25,1],[.25,.85,1.])*w/2+g,head*w/2+g*1.6,np.linspace(head*w/2+g*1.6,.002,5)[1:]]
        e=.05;q0,q1=(np.interp(x,d,p[:,0]) for x in(0,d[-1]));P_=lambda u:np.stack([np.interp(u,d,p[:,k]) for k in range(3)],1)+np.outer(np.maximum(u-d[-1],0),(p[-1]-p[-2])/max(d[-1]-d[-2],1e-6))+np.outer(np.minimum(u,0),(p[1]-p[0])/max(d[1],1e-6))
        q=P_(ss_);t=P_(ss_+e)-P_(ss_-e);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;nrm=np.cross(t,ref);nrm/=np.linalg.norm(nrm,axis=1)[:,None]+1e-9;L=q-nrm*wd[:,None];R__=q+nrm*wd[:,None];n=len(q);V=np.r_[L,R__]+ref*off+np.array((0,0,up));f=[(i,i+1,n+i+1,n+i) for i in range(n-1)]
        out.append((V,f,np.tile(np.interp(ss_,[a0,a0+(a1-a0)*.40],[0.,1.]),2)*a,np.full(2*n,c)))
    return out
def arrows(items,name="ARROWS"):
    "items: results of arrow_geo; one mesh"
    items=[l for i in items if i for l in i];me=D.meshes.new(name);V=[];Fa=[];A_=[];C_=[];k=0
    for v,f,a,c in items:V.append(v);Fa+=[tuple(q+k for q in g) for g in f];A_.append(a);C_.append(c);k+=len(v)
    if V:me.from_pydata(np.concatenate(V).tolist(),[],Fa);put(me,"a",np.concatenate(A_));put(me,"c",np.concatenate(C_))
    m=D.materials.get("M_Arrow2")
    if not m:
        m=D.materials.new("M_Arrow2");m.use_nodes=True;n=NT(m.node_tree);c=attr(n,"c");e=n.n("ShaderNodeEmission",{"Color":n.mix(c,(.80,.95,1.,1),(.004,.10,.30,1)),"Strength":n.mr(c,0,1,2.1,.9)}).outputs[0];n.n("ShaderNodeOutputMaterial",(n.n("ShaderNodeMixShader",{0:n.m("MULTIPLY",attr(n,"a"),n.mr(c,0,1,1.,.85)),1:n.n("ShaderNodeBsdfTransparent").outputs[0],2:e}).outputs[0],))
    me.materials.append(m);o=obj(name,me,"05_Cutaway");o.hide_render=not V;o.visible_shadow=False;return o
def ring(name,loc,rad,w,k,col):
    "flat glowing ring lying on the water, k = 0..1 slam scale"
    o=D.objects.get(name)
    if not o:
        n=96;a=np.linspace(0,2*math.pi,n,endpoint=False);V=[];f=[]
        for r_,z in((1.-w,.0),(1.,.0),(1.,.06),(1.-w,.06)):V+=[(r_*math.cos(t),r_*math.sin(t),z) for t in a]
        for i in range(n):
            j=(i+1)%n
            for b in range(4):c=(b+1)%4;f.append((b*n+i,b*n+j,c*n+j,c*n+i))
        me=D.meshes.new(name);me.from_pydata(V,[],f);me.materials.append(emi("M_"+name,col,1.35));o=obj(name,me,"05_Cutaway");o.visible_shadow=False
    o.hide_render=k<=0;o.location=loc;o.scale=(rad*k,)*2+(rad,);return o
def points(name,p,rad,mat):
    "round drops: a small ball on every point"
    o=D.objects.get(name)
    if not o:
        o=D.objects.new(name,D.meshes.new(name));D.collections["06_FX"].objects.link(o);g=D.node_groups.new("GN_"+name,"GeometryNodeTree")
        for k in("INPUT","OUTPUT"):g.interface.new_socket("Geometry",in_out=k,socket_type="NodeSocketGeometry")
        q=NT(g);i=q.n("NodeGroupInput");ra=q.n("GeometryNodeInputNamedAttribute",{"Name":"rad"},data_type="FLOAT");b=q.n("GeometryNodeMeshIcoSphere",{"Radius":1.,"Subdivisions":2});sm=q.n("GeometryNodeSetShadeSmooth",{"Geometry" if "Geometry" in [x.name for x in D.node_groups["GN_"+name].nodes[-1].inputs] else 0:b.outputs[0]});st=q.n("GeometryNodeSetMaterial",{"Geometry":sm.outputs[0],"Material":mat});n=q.n("GeometryNodeInstanceOnPoints",{"Points":i.outputs[0],"Instance":st.outputs[0],"Scale":ra.outputs[0]});q.n("NodeGroupOutput",(n.outputs[0],));o.modifiers.new("GN","NODES").node_group=g;o.visible_shadow=False
    me=o.data;me.clear_geometry()
    if len(p):me.vertices.add(len(p));me.vertices.foreach_set("co",np.asarray(p,np.float32).ravel());put(me,"rad",rad);me.update()
    o.hide_render=not len(p);return o
def splash(events,t,g=9.81):
    "events: (t0,x,y,z,vx,vy,vz,spread,n,size); ballistic drops, pure function of t"
    P=[];Q=[]
    for i,(t0,x,y,z,vx,vy,vz,sp,n,size) in enumerate(events):
        a=t-t0
        if a<0 or a>1.3:continue
        r=np.random.default_rng(100+i);v=r.normal(size=(n,3))*sp+np.array((vx,vy,vz));d=r.uniform(0,.07,n);b=np.maximum(a-d,0);o=r.normal(size=(n,3))*.05+np.array((x,y,z));p=o+v*b[:,None];p[:,2]-=.5*g*b*b;k=(p[:,2]>z-.25)&(b>0);P.append(p[k]);Q.append((size*(.25+r.random(n)**3))[k])
    return (np.concatenate(P),np.concatenate(Q)) if P else (np.zeros((0,3)),np.zeros(0))
def foam_mat():
    "lacy foam: holes cut by the foam texture, soft white"
    m=D.materials.get("M_Foam") or D.materials.new("M_Foam");m.use_nodes=True;n=NT(m.node_tree);P=n.n("ShaderNodeNewGeometry").outputs["Position"];x,y,z=n.n("ShaderNodeSeparateXYZ",(P,)).outputs;q=n.n("ShaderNodeTexNoise",{"Vector":P,"Scale":75.,"Detail":3.,"Roughness":.7}).outputs[0]
    p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":(.78,.80,.80,1),"Roughness":.7}).outputs[0];n.n("ShaderNodeOutputMaterial",(n.n("ShaderNodeMixShader",{0:n.mr(q,.44,.60,0.,.85),1:n.n("ShaderNodeBsdfTransparent").outputs[0],2:p}).outputs[0],));return m
def flecks(t,x0,x1,y0,y1,n,v=(0.,1.52),size=.03,seed=2,stretch=1.):
    "patches of foam lying on the water and carried by the current: they show which way it goes"
    r=np.random.default_rng(seed);x=x0+(r.uniform(0,1,n)*(x1-x0)+v[0]*t)%(x1-x0);y=y0+(r.uniform(0,1,n)*(y1-y0)+v[1]*t)%(y1-y0);e=np.clip(np.minimum(y-y0,y1-y)/(.12*(y1-y0)),0,1);m=10;a=np.linspace(0,2*np.pi,m,endpoint=False)[None]+r.uniform(0,6,n)[:,None];rr=size*.85*(.25+1.1*r.random(n)**2.5)[:,None]*(.6+.5*r.random((n,m)))*e[:,None]
    X=x[:,None]+np.cos(a)*rr;Y=y[:,None]+np.sin(a)*rr*stretch;Z=np.maximum(W.sea(X,Y,t)[0],W.bed(X,Y))+.006;o=D.objects.get("FLECKS")
    if not o or len(o.data.polygons)!=n:
        me=D.meshes.new("FLECKS");me.from_pydata(np.zeros((n*m,3)).tolist(),[],[tuple(range(i*m,i*m+m)) for i in range(n)]);me.materials.append(foam_mat());o=obj("FLECKS",me,"06_FX")
        for q in list(o.modifiers):o.modifiers.remove(q)
        o.visible_shadow=False
    o.data.vertices.foreach_set("co",np.stack([X,Y,Z],-1).astype(np.float32).ravel());o.data.update();o.hide_render=False
def cutface(x,t,alpha=.6,bot=-5.2,y0=-13.9,y1=118.,wcol=(.02,.30,.33)):
    "the two faces of the cake at x: water on top, layered sand below"
    y=np.linspace(0,1,520);y=y0+(y1-y0)*y;X=np.full_like(y,x);z=W.sea(X[None],y[None],t)[0][0];b=W.bed(X[None],y[None])[0]+.10*(W.samp("soft",X/21.,y/21.)-.5)*W.ss(3,-8,y)+.05*(W.samp("soft",X/6.,y/6.)-.5)*W.ss(2,-6,y);dry=z<b+.004
    for name,top,low,mat in(("CUT_WATER",np.maximum(z,b),b,"M_CutWater"),("CUT_SAND",b,np.minimum(np.full_like(b,bot-60.),b-60.),"M_CutSand")):
        o=D.objects.get(name);n=len(y);rows=8;V=np.stack([np.stack([X,y,top+(low-top)*k/(rows-1)],1) for k in range(rows)]).reshape(-1,3)
        if not o:
            me=D.meshes.new(name);me.from_pydata(V.tolist(),[],[(r_*n+i,r_*n+i+1,(r_+1)*n+i+1,(r_+1)*n+i) for r_ in range(rows-1) for i in range(n-1)]);m=D.materials.get(mat) or D.materials.new(mat);m.use_nodes=True;q=NT(m.node_tree)
            if name=="CUT_WATER":
                d=attr(q,"dep");c=q.ramp(q.m("DIVIDE",d,3.,clamp=True),[(0.,(.16,.62,.60)),(.06,(.05,.46,.47)),(1.,(.004,.16,.22))]);e=q.n("ShaderNodeEmission",{"Color":c,"Strength":1.}).outputs[0];al=q.m("MAXIMUM",val(q,"ALPHA",.6),q.mr(d,.07,.03));s=q.n("ShaderNodeMixShader",{0:al,1:q.n("ShaderNodeBsdfTransparent",{"Color":(.80,.97,.95,1)}).outputs[0],2:e}).outputs[0];q.n("ShaderNodeOutputMaterial",(s,))
            else:
                P=q.n("ShaderNodeNewGeometry").outputs["Position"];px,py,pz=q.n("ShaderNodeSeparateXYZ",(P,)).outputs;d=q.m("ADD",attr(q,"dep"),q.m("MULTIPLY",q.m("SUBTRACT",q.n("ShaderNodeTexNoise",{"Vector":P,"Scale":.35,"Detail":3.}).outputs[0],.5),1.1))
                c=q.ramp(q.m("DIVIDE",d,8.,clamp=True),[(0.,(.62,.53,.38)),(.13,(.66,.56,.40)),(.16,(.46,.35,.22)),(.30,(.52,.40,.26)),(.33,(.36,.27,.18)),(.55,(.40,.31,.21)),(.58,(.27,.21,.16)),(1.,(.20,.17,.15))]);g=q.n("ShaderNodeTexNoise",{"Vector":P,"Scale":9.,"Detail":6.,"Roughness":.7}).outputs[0];c=q.mix(1.,c,q.ramp(g,[(.2,(.70,.70,.70)),(.8,(1.,1.,1.))]),"MULTIPLY");p=q.n("ShaderNodeBsdfPrincipled",{"Base Color":c,"Roughness":.9,"Normal":q.n("ShaderNodeBump",{"Strength":.6,"Distance":.05,"Height":g}).outputs[0]});q.n("ShaderNodeOutputMaterial",(p.outputs[0],))
            me.materials.append(m);o=obj(name,me,"05_Cutaway");o.visible_shadow=False
        me=o.data;me.vertices.foreach_set("co",V.astype(np.float32).ravel());put(me,"dep",np.repeat(np.arange(rows)/(rows-1),n)*np.tile(top-low,rows));me.update();o.hide_render=False
    D.materials["M_CutWater"].node_tree.nodes["ALPHA"].outputs[0].default_value=alpha
def ruler(y,x0,x1,k,z=.5):
    "measuring line across the stripe, grows with k"
    o=D.objects.get("RULER")
    if k<=0:
        if o:o.hide_render=True
        return
    c=(x0+x1)/2;h=(x1-x0)/2*k;V=[];f=[]
    def box(a,b,u,v):
        i=len(V);V.extend([(a,u,z),(b,u,z),(b,v,z),(a,v,z)]);f.append((i,i+1,i+2,i+3))
    box(c-h,c+h,y-.45,y+.45);[box(s-.45,s+.45,y-2.8,y+2.8) for s in(c-h,c+h)]
    for i in range(1,8):
        s=x0+(x1-x0)*i/8
        if abs(s-c)<h:box(s-.2,s+.2,y-1.3,y+1.3)
    me=D.meshes.new("RULER");me.from_pydata(V,[],f);me.materials.append(D.materials.get("M_Ruler") or emi("M_Ruler",(1.,.62,.03),1.9));o=obj("RULER",me,"05_Cutaway");o.hide_render=False;o.visible_shadow=False
