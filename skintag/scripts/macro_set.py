"""Giant-skin world for the skin tag reel (S03-S09, S12). Rebuilds everything named MX_* . 1 unit = about 1 mm of skin. Section plane y=0, camera on -y.
Custom cutaway geometry (allowed by CLAUDE.md rule 3). Layout studied from Zack hdW-XeoDzzA f395; stalk, rooted vessel and skin nerves are ours."""
import bpy, math, random, numpy as np
from mathutils import Vector, kdtree, noise
NSEED=21
D=bpy.data; SC=bpy.context.scene
def wipe():
    for o in [o for o in D.objects if o.name.startswith("MX_")]: D.objects.remove(o,do_unlink=True)
    for c in (D.meshes,D.curves,D.materials,D.lights,D.cameras):
        for b in [b for b in c if b.name.startswith("MX_")]: c.remove(b)
def coll(n):
    c=D.collections.get(n) or D.collections.new(n)
    if n not in SC.collection.children: SC.collection.children.link(c)
    return c
def lin(h):
    v=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in v)+(1,)
# ---------- outline of the sliced tag: half widths left/right by height ----------
ZK=np.array([-.66,-.42,-.18,.00,.16,.34,.54,.80,1.10,1.45,1.80,2.15,2.45,2.66,2.76,2.80])
RK=np.array([ .04, .12, .20,.29,.24,.23,.32,.56, .70, .66, .72, .64, .47, .32, .17, .00])
LK=np.array([ .04, .14, .23,.33,.27,.24,.36,.62, .70, .62, .60, .50, .42, .29, .16, .00])
TOP=2.80
def herm(x,X,Y):
    h=np.diff(X);d=np.diff(Y)/h;m=np.zeros(len(X));m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2);t=(x-X[i])/h[i]
    return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h[i]*m[i+1]
RW=lambda z:herm(np.asarray(z,float),ZK,RK); LW=lambda z:herm(np.asarray(z,float),ZK,LK); CX=lambda z:.085*np.clip(z,0,3)**1.35
def tagpts(ths,zz):
    """skin of the tag. ths may run all the way round; the slice outline (th=0 and pi) is never disturbed"""
    V=[];B=[]
    for z in zz:
        r,l,c=float(RW(z)),float(LW(z)),float(CX(z));e=min(1,max(0,(z-.32)/.55));e=e*e*(3-2*e);g=e*min(1,max(0,(TOP-z)/.45))
        for t in ths:
            co_,si=math.cos(t),math.sin(t);w=r*(1+co_)/2+l*(1-co_)/2;s2=si*si
            fold=.17*math.sin(3*t+.6+.55*z)+.11*math.sin(5*t-1.1+.9*z)-.16*math.exp(-((math.sin((t-1.05-.12*z)/2))/.10)**2)-.15*math.exp(-((math.sin((t+1.25+.10*z)/2))/.11)**2)+.20*nz(co_,si,z*.7,.9,1)
            lump=1+e*s2*fold;fat=1+g*.58*math.sin(2*t)**2
            V.append((c+co_*w*lump*fat,si*w*lump*1.18,z+.12*s2*g));B.append(min(1,max(0,1-z/.42)))
    return V,B
def obj(name,V,F,mat,col,smooth=True):
    me=D.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]);me.update()
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    o=D.objects.new(name,me);o.data.materials.append(mat);coll(col).objects.link(o);return o
def grid(nu,nv,flip=False):
    a=np.arange(nu*nv).reshape(nv,nu);q=np.stack([a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1]],-1).reshape(-1,4);return q[:,::-1] if flip else q
def attr(o,n,vals): a=o.data.attributes.new(n,"FLOAT","POINT");a.data.foreach_set("value",np.asarray(vals,np.float32))
def nz(x,y,z,s=1.,o=3): return noise.fractal(Vector((x*s,y*s,z*s)),.9,2.,o)
# ---------- materials ----------
def mat(name,build,**k):
    m=D.materials.new("MX_"+name);m.use_nodes=True;nt=m.node_tree;b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    for q,v in k.items(): b.inputs[q].default_value=v
    if build: build(nt,b)
    return m
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for q,v in k.items():
        if q.startswith("_"): setattr(n,q[1:],v)
        else: n.inputs[q].default_value=v
    return n
def ramp(nt,src,stops):
    r=nt.nodes.new("ShaderNodeValToRGB");e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for s,(p,c) in zip(e,stops): s.position=p;s.color=lin(c) if isinstance(c,str) else (c,c,c,1)
    nt.links.new(src,r.inputs[0]);return r.outputs[0]
def mixc(nt,f,a,b,mode="MIX"):
    m=nt.nodes.new("ShaderNodeMix");m.data_type="RGBA";m.blend_type=mode
    I=[s for s in m.inputs if s.type=="RGBA"];fi=m.inputs[0]
    for s,v in ((fi,f),(I[0],a),(I[1],b)):
        if hasattr(v,"links") or isinstance(v,bpy.types.NodeSocket): nt.links.new(v,s)
        else: s.default_value=v
    return next(s for s in m.outputs if s.type=="RGBA")
def bump(nt,b,h,st,dist,prev=None):
    u=N(nt,"ShaderNodeBump",Strength=st,Distance=dist);nt.links.new(h,u.inputs["Height"])
    if prev: nt.links.new(prev,u.inputs["Normal"])
    nt.links.new(u.outputs[0],b.inputs["Normal"]);return u.outputs[0]
def obc(nt,scale):
    t=N(nt,"ShaderNodeTexCoord");m=N(nt,"ShaderNodeMapping",Scale=scale);nt.links.new(t.outputs["Object"],m.inputs[0]);return m.outputs[0]
def at(nt,n): a=nt.nodes.new("ShaderNodeAttribute");a.attribute_name=n;return a.outputs["Fac"]
def skin_b(nt,b):
    c=ramp(nt,at(nt,"h"),[(0.,"#B06A48"),(.5,"#D08A60"),(1.,"#E0A27C")])
    n=N(nt,"ShaderNodeTexNoise",Scale=1.3,Detail=4);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"])
    c=mixc(nt,.35,c,ramp(nt,n.outputs[0],[(.3,"#BC7450"),(.7,"#E2AE8A")]),"SOFT_LIGHT");nt.links.new(c,b.inputs["Base Color"])
    f=N(nt,"ShaderNodeTexNoise",Scale=16,Detail=4);nt.links.new(obc(nt,(1,1,1)),f.inputs["Vector"]);q=bump(nt,b,f.outputs[0],.10,.03)
    v=N(nt,"ShaderNodeTexVoronoi",Scale=9,_feature="DISTANCE_TO_EDGE");wv=nt.nodes.new("ShaderNodeVectorMath");wv.operation="MULTIPLY_ADD";wv.inputs[1].default_value=(.35,)*3;nt.links.new(n.outputs[1],wv.inputs[0]);nt.links.new(obc(nt,(.8,1.3,1)),wv.inputs[2]);nt.links.new(wv.outputs[0],v.inputs["Vector"])
    bump(nt,b,ramp(nt,v.outputs[0],[(0.,0.),(.10,1.)]),.16,.012,q)
    nt.links.new(ramp(nt,f.outputs[0],[(.3,.44),(.7,.60)]),b.inputs["Roughness"])
def tag_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=2.2,Detail=5);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"])
    c=ramp(nt,n.outputs[0],[(.3,"#5C3E38"),(.7,"#86625A")]);c=mixc(nt,at(nt,"base"),c,lin("#B4745A"));nt.links.new(c,b.inputs["Base Color"])
    f=N(nt,"ShaderNodeTexNoise",Scale=20,Detail=6);nt.links.new(obc(nt,(1,1,.6)),f.inputs["Vector"]);bump(nt,b,f.outputs[0],.11,.025)
    nt.links.new(ramp(nt,f.outputs[0],[(.3,.36),(.7,.50)]),b.inputs["Roughness"])
def core_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=7,Detail=5,Distortion=.4);nt.links.new(obc(nt,(1,1,.55)),n.inputs["Vector"])
    c=ramp(nt,n.outputs[0],[(.30,"#D26E72"),(.52,"#DE8584"),(.74,"#EBA19C")])
    c=mixc(nt,ramp(nt,at(nt,"rim"),[(.88,0.),(.94,1.)]),c,lin("#F2C6B8"));c=mixc(nt,ramp(nt,at(nt,"rim"),[(.955,0.),(.975,1.)]),c,lin("#7A4E40"))
    c=mixc(nt,at(nt,"deep"),c,lin("#B85A5C"));nt.links.new(c,b.inputs["Base Color"]);bump(nt,b,n.outputs[0],.18,.04)
def epi_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=9,Detail=3);nt.links.new(obc(nt,(1,1,3)),n.inputs["Vector"])
    nt.links.new(ramp(nt,n.outputs[0],[(.3,"#DE9C94"),(.7,"#F0BDB0")]),b.inputs["Base Color"]);bump(nt,b,n.outputs[0],.15,.03)
def derm_b(nt,b):
    c=ramp(nt,at(nt,"hue"),[(0.,"#A8494E"),(.5,"#BB6062"),(1.,"#CF807C")]);c=mixc(nt,ramp(nt,at(nt,"gap"),[(.25,0.),(.85,.85)]),c,lin("#641C22"))
    n=N(nt,"ShaderNodeTexNoise",Scale=1.1,Detail=3);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);c=mixc(nt,.40,c,ramp(nt,n.outputs[0],[(.35,"#8C3B40"),(.65,"#D08C88")]),"SOFT_LIGHT");nt.links.new(c,b.inputs["Base Color"])
    f=N(nt,"ShaderNodeTexNoise",Scale=9,Detail=4,Distortion=1.);nt.links.new(obc(nt,(1,1,1.6)),f.inputs["Vector"]);bump(nt,b,f.outputs[0],.22,.03);nt.links.new(ramp(nt,f.outputs[0],[(.3,.12),(.7,.30)]),b.inputs["Roughness"])
def cells(x,z):
    """brick-like skin cells: returns relief (0..1 plus tilt), gap mask, random tint"""
    xw=x+.12*np.sin(z*3.1+x*.9)+.06*np.sin(x*4.3+z*2.)+.030*np.sin(z*17+x*5);zw=z+.060*np.sin(x*2.3+1)+.030*np.sin(x*6.1+z*3.)+.022*np.sin(x*13+2)+.014*np.sin(x*23+z*7)
    R_=lambda a,b,k:np.modf(np.abs(np.sin(a*127.1+b*311.7+k*74.7)*43758.5453))[0];H=.088;row=np.floor(zw/H);W_=.13+.09*R_(row,0,7);u=xw/W_+R_(row,0,1)*3;u=u+.28*np.sin(u*2.1+row*1.7);col=np.floor(u);fu=2*(u-col)-1;fv=2*(zw/H-row)-1
    fu=np.clip(fu+.22*fv*(R_(row,col,5)-.5)*2,-1,1);b=np.clip(1-np.abs(fu)**4,0,1)*np.clip(1-np.abs(fv)**3.2,0,1);b=b**.65;t1,t2,h=R_(row,col,2)-.5,R_(row,col,3)-.5,R_(row,col,4);return b*(.62+.38*R_(row,col,6)+.8*t1*fu+.8*t2*fv),1-b,h
def deep_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=.9,Detail=4,Distortion=.6);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"])
    nt.links.new(ramp(nt,n.outputs[0],[(.3,"#7A161B"),(.55,"#A3262B"),(.75,"#B93A38")]),b.inputs["Base Color"]);q=b.inputs["Base Color"].links[0].from_socket
    c=mixc(nt,ramp(nt,at(nt,"rimz"),[(.0,.85),(.055,.35),(.11,0.)]),q,lin("#D8643A"));nt.links.new(c,b.inputs["Base Color"])
    f=N(nt,"ShaderNodeTexNoise",Scale=3.2,Detail=5,Distortion=1.2);nt.links.new(obc(nt,(1,1,1)),f.inputs["Vector"]);q=bump(nt,b,f.outputs[0],.22,.10);k=N(nt,"ShaderNodeTexNoise",Scale=11,Detail=5,Distortion=2.2);nt.links.new(obc(nt,(1,1,.5)),k.inputs["Vector"]);bump(nt,b,ramp(nt,k.outputs[0],[(.46,0.),(.50,1.),(.54,0.)]),.10,.02,q)
def build():
    wipe();rnd=random.Random(4)
    sss=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
    M=dict(skin=mat("skin",skin_b,**sss(.15,.15)),tag=mat("tag",tag_b,**sss(.16,.12),**{"Coat Weight":.15,"Coat Roughness":.35}),
      core=mat("core",core_b,Roughness=.36,**sss(.25,.15),**{"Coat Weight":.25,"Coat Roughness":.2}),epi=mat("epi",epi_b,Roughness=.42,**sss(.3,.12)),
      derm=mat("derm",derm_b,Roughness=.20,**sss(.12,.08),**{"Coat Weight":1.,"Coat Roughness":.05}),
      deep=mat("deep",deep_b,Roughness=.27,**sss(.2,.2),**{"Coat Weight":.5,"Coat Roughness":.07}),
      art=mat("artery",None,**{"Base Color":lin("#B0161B"),"Roughness":.24,"Coat Weight":.5}),
      nerve=mat("nerve",None,**{"Base Color":lin("#F2C92E"),"Roughness":.32,"Coat Weight":.3,"Emission Color":lin("#FFD23A"),"Emission Strength":.25}),
      dvein=mat("deepvein",None,**{"Base Color":lin("#8E1C20"),"Roughness":.10,"Coat Weight":.8}),
      hair=mat("hair",None,**{"Base Color":lin("#3A302C"),"Roughness":.30}))
    # skin surface: leathery pads = cellular pattern, denser rows near the cut
    nx,ny=420,300;X=np.linspace(-7,7,nx);Y=np.concatenate([[0],np.cumsum(np.geomspace(.018,.13,ny-1))]);Y=Y*(15/Y[-1])
    pr=np.random.default_rng(3);P=np.c_[pr.uniform(-7.6,7.6,620),pr.uniform(-.6,15.6,620)]
    kd=kdtree.KDTree(len(P));[kd.insert((p[0]*.72,p[1]*1.25,0),i) for i,p in enumerate(P)];kd.balance()
    V=[];H=[]
    for y in Y:
        for x in X:
            wx=x+.22*nz(x,y,0,.9,2);wy=y+.16*nz(x+9,y,3,.9,2);q=kd.find_n((wx*.72,wy*1.25,0),2);e=min(1,(q[1][2]-q[0][2])/.50)
            e=e*e*(3-2*e);b=.16*nz(x,y,7,.33,2);r=math.hypot(x,y);k=min(1,max(0,(r-.45)/.6))
            z=(.062*e-.045)*(.35+.65*k)+b*k+.10*math.exp(-max(0,r-.28)/.16);V.append((x,y,z));H.append(e)
    top=np.array([v[2] for v in V[:nx]]);o=obj("MX_Skin",V,grid(nx,ny),M["skin"],"01_Terrain");attr(o,"h",H)
    srf=lambda x:np.interp(x,X,top)
    # section bands
    def band(name,zt,zb,nv,m,bul,y0=0.):
        V=[]
        for j in range(nv):
            t=j/(nv-1)
            for i,x in enumerate(X): V.append((x,y0-bul*math.sin(math.pi*min(1,max(0,t)))**.5,zt[i]+(zb[i]-zt[i])*t))
        return obj(name,V,grid(nx,nv,True),m,"02_Cutters")
    w1=np.array([.17+.035*nz(x,0,1,1.1,2) for x in X]);w2=np.array([1.18+.10*math.sin(x*2.1+.6)+.12*nz(x,2,1,.8,2) for x in X])
    band("MX_Epidermis",top,top-w1,14,M["epi"],.035)
    Xd=np.linspace(-7,7,1300);nd=190;zt=np.interp(Xd,X,top-w1);zb=np.interp(Xd,X,-w2-.12);T_=np.linspace(0,1,nd)[:,None];Zd=zt+(zb-zt)*T_;Xg=np.broadcast_to(Xd,Zd.shape);rel,gap,hue=cells(Xg,Zd);Yd=.050-.058*rel*np.clip(T_/.03,0,1)
    o=obj("MX_Dermis",np.c_[Xg.ravel(),Yd.ravel(),Zd.ravel()],grid(1300,nd,True),M["derm"],"02_Cutters");attr(o,"gap",gap.ravel());attr(o,"hue",hue.ravel())
    V=[];nv=70
    for j in range(nv):
        t=j/(nv-1);a=min(1,t/.22)
        for i,x in enumerate(X):
            z=-w2[i]-3.2*t;V.append((x,.12-.42*math.sin(a*math.pi/2)-.22*nz(x,z,5,.7,3)*a,z))
    o=obj("MX_Deep",V,grid(nx,nv,True),M["deep"],"02_Cutters");attr(o,"rimz",np.repeat(np.linspace(0,1,nv),nx))
    # tag: brown back half + sliced face
    nt_,nz_=96,150;zz=np.linspace(-.05,TOP,nz_);V,B=tagpts([math.pi*k/(nt_-1) for k in range(nt_)],zz)
    o=obj("MX_TagBody",V,grid(nt_,nz_),M["tag"],"03_Props");attr(o,"base",B)
    nu,nz2=90,220;zz=np.linspace(-.66,TOP,nz2);V=[];R=[];DP=[]
    for z in zz:
        r,l,c=float(RW(z)),float(LW(z)),float(CX(z))
        for i in range(nu):
            u=-1+2*i/(nu-1);x=c+(u*r if u>0 else u*l);e=max(abs(u),1-(TOP-z)/.10 if z>TOP-.10 else 0)
            V.append((x,-.012-.055*(1-abs(u)**7)*(1 if z<TOP-.14 else max(0,(TOP-z)/.14)**.5),z));R.append(e if z>.02 else min(e,.80));DP.append(min(1,max(0,(-.05-z)/.45)))
    o=obj("MX_TagFace",V,grid(nu,nz2),M["core"],"03_Props");attr(o,"rim",R);attr(o,"deep",DP)
    # tubes
    def tube(name,paths,m,col="03_Props",rs=1.):
        cu=D.curves.new(name,"CURVE");cu.dimensions="3D";cu.bevel_depth=1.;cu.bevel_resolution=4;cu.resolution_u=6;cu.use_fill_caps=True
        for pts,rad in paths:
            s=cu.splines.new("BEZIER");s.bezier_points.add(len(pts)-1)
            for p,c,r in zip(s.bezier_points,pts,rad): p.co=c;p.radius=r*rs;p.handle_left_type=p.handle_right_type="AUTO"
        o=D.objects.new(name,cu);cu.materials.append(m);coll(col).objects.link(o);return o
    inside=lambda x,z,f=.80:(0<z<TOP-.12) and -float(LW(z))*f<x-float(CX(z))<float(RW(z))*f
    yf=-.070
    OC=[]
    def free(x,z,own):
        return all((x-a)**2+(z-b)**2>.085**2 for a,b,k in OC if k is not own)
    def grow(x,z,a,r,L,lev,out):
        """2D branch inside the tag face: wandering path, tapering, children on alternating sides"""
        pts=[(x,yf,z)];rad=[r];n=max(3,int(L/.10));side=rnd.choice((-1,1));kids=[];w=rnd.uniform(-.2,.2);own=object()
        for i in range(n):
            w+=rnd.uniform(-.42,.42);w*=.8
            for tr in (0,.35,-.35,.8,-.8,1.3,-1.3):
                q=a+w+tr;nx_,nz_2=x+math.sin(q)*L/n,z+math.cos(q)*L/n
                if inside(nx_,nz_2) and (i<1 or free(nx_,nz_2,own)): a=q*.94;break
            else: break
            x,z=nx_,nz_2;f=(i+1)/n;rr=r*(1-.62*f);pts.append((x,yf,z));rad.append(rr);OC.append((x,z,own))
            if lev<3 and i>0 and i%2==(lev%2) and rnd.random()<.85: kids.append((x,z,a+side*rnd.uniform(.55,1.05),rr*.68,L*rnd.uniform(.45,.68)));side=-side
        rad[-1]=.004;out.append((pts,rad))
        for k in kids: grow(*k,lev+1,out)
    A=[([(.20,.16,-1.62),(.12,-.03,-1.18),(-.02,-.075,-.78),(.035,yf,-.30),(0,yf,.05),(.02,yf,.36),(.07,yf,.66),(.10,yf,.92)],[.078,.076,.072,.067,.063,.060,.056,.050])]
    prim=[([(.0,.92),(-.17,1.06),(-.36,1.24),(-.33,1.52),(-.43,1.80),(-.34,2.10),(-.36,2.34)],.046),([(.0,.92),(.20,1.08),(.30,1.34),(.21,1.62),(.34,1.92),(.24,2.22),(.28,2.45)],.044),
      ([(-.24,1.12),(-.10,1.34),(-.15,1.62),(-.02,1.90),(-.09,2.20),(-.02,2.52)],.030),([(-.02,.80),(-.20,.84),(-.42,.94),(-.52,1.14),(-.47,1.36)],.026),([(-.01,.84),(.19,.86),(.40,.98),(.50,1.18),(.43,1.40),(.53,1.62)],.026)]
    for k,(pp,r0) in enumerate(prim):
        q=[(x+float(CX(z)),z) for x,z in pp];A.append(([(x,yf,z) for x,z in q],[r0*(1-.62*i/(len(q)-1)) for i in range(len(q)-1)]+[.005]))
        for u,v in zip(q,q[1:]): OC.extend([(u[0]+(v[0]-u[0])*t/6,u[1]+(v[1]-u[1])*t/6,k) for t in range(6)])
    for k,(pp,r0) in enumerate(prim):
        for i in range(1,len(pp)-1):
            x,z=pp[i];x+=float(CX(z));d=1 if (i+k)%2 else -1
            for sd in ((d,) if k>1 else (d,-d)): grow(x,z,sd*rnd.uniform(.65,1.15),r0*(1-.6*i/len(pp))*.50,rnd.uniform(.38,.62),2,A)
    tube("MX_Artery",A,M["art"])
    # nerves: in the skin only, climbing to the epidermis and to the foot of the stalk
    NV=[];yn=-.052;rnd=random.Random(NSEED);OC.clear();OC.extend([(q[0],q[2],"art") for q in A[0][0]])
    def nerve(x,z,a,r,L,lev,tgt=None):
        y0=z;pts=[(x,.30 if lev==0 else yn,z)];rad=[r];n=max(4,int(L/.085));w=0;kids=[];side=rnd.choice((-1,1));own=object()
        for i in range(n):
            w=(w+rnd.uniform(-.55,.55))*.78
            if tgt: t=math.atan2(tgt[0]-x,tgt[1]-z);a+=.16*((t-a+math.pi)%(2*math.pi)-math.pi)
            for tr in (0,.5,-.5,1.,-1.):
                q=a+w+tr;X2,Z2=x+math.sin(q)*L/n,z+math.cos(q)*L/n
                if Z2<float(srf(X2))-.15 and (i<2 or free(X2,Z2,own)): break
            else: break
            if tgt and math.hypot(tgt[0]-x,tgt[1]-z)<.07: break
            x,z=X2,Z2;f=(i+1)/n;rr=r*(1-.55*f);pts.append((x,yn+(.35*max(0,1-(z-y0)/.34) if lev==0 else 0),z));rad.append(rr);OC.append((x,z,own))
            if lev<2 and i>5-3*lev and rnd.random()<.34: kids.append((x,z,a+side*rnd.uniform(.5,1.),rr*.62,L*rnd.uniform(.30,.48)));side=-side
        rad[-1]=.004;NV.append((pts,rad))
        for k in kids: nerve(*k,lev+1)
    for x0,a0,r0,L0,tg in ((-.95,.25,.028,1.75,(-.20,-.22)),(.90,-.3,.028,1.75,(.24,-.22)),(-2.2,.15,.024,1.6,(-.9,-.16)),(2.15,-.1,.024,1.6,(1.05,-.16)),(-3.1,.2,.022,1.3,None),(3.2,-.3,.022,1.3,None),(-1.5,-.5,.018,1.3,None),(1.6,.5,.018,1.3,None)): nerve(x0,-1.42,a0,r0,L0,0,tg)
    tube("MX_Nerves",NV,M["nerve"])
    DV=[]
    for k in range(26):
        x=rnd.uniform(-4.2,4.2);z=rnd.uniform(-2.3,-1.45);pts=[];rad=[];r=rnd.uniform(.014,.034);sx=rnd.choice((-1,1))
        for i in range(9): pts.append((x,-.305-.22*nz(x,z,5,.7,3),z));rad.append(r*(1-.09*i) if 0<i<8 else .002);x+=sx*rnd.uniform(.02,.30);z-=rnd.uniform(.10,.32)
        DV.append((pts,rad))
    tube("MX_DeepVeins",DV,M["dvein"])
    # hairs: tall tapered trunks in small clumps behind the cut
    HR=[];spots=[(-1.75,2.0,2),(2.25,3.0,1),(-3.2,3.0,1),(1.2,7.5,2),(-1.6,8.5,2),(4.4,8.5,2),(-4.8,9.5,2)]
    for cx,cy,n in spots:
        for k in range(n):
            x,y=cx+rnd.uniform(-.28,.28),cy+rnd.uniform(-.2,.2);h=rnd.uniform(2.1,3.2);bx,by=rnd.uniform(-.10,.16),rnd.uniform(-.05,.1);r=rnd.uniform(.034,.048)
            HR.append(([(x+bx*t*t*1.4,y+by*t*t,-.12+h*t) for t in (0,.04,.3,.65,1)],[r*1.35,r*1.08,r,r*.62,.006]))
    tube("MX_Hairs",HR,M["hair"])
    for o in D.objects:
        if o.name in("MX_Artery","MX_Nerves","MX_DeepVeins"): o.data.bevel_resolution=3
    return dict(objs=len([o for o in D.objects if o.name.startswith("MX_")]),art=len(A),nerve=len(NV))
def world():
    """camera rays: soft bright-centre cyan backdrop in screen space; lighting rays: pale blue dome"""
    w=SC.world or D.worlds.new("W");SC.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear()
    tc=N(nt,"ShaderNodeTexCoord");mp=N(nt,"ShaderNodeMapping",Location=(-.5,-.56,0));nt.links.new(tc.outputs["Window"],mp.inputs[0])
    ln=N(nt,"ShaderNodeVectorMath",_operation="LENGTH");nt.links.new(mp.outputs[0],ln.inputs[0])
    no=N(nt,"ShaderNodeTexNoise",Scale=1.7,Detail=5);nt.links.new(tc.outputs["Window"],no.inputs["Vector"])
    ad=N(nt,"ShaderNodeMath",_operation="MULTIPLY_ADD");ad.inputs[1].default_value=.34;nt.links.new(no.outputs[0],ad.inputs[0]);nt.links.new(ln.outputs["Value"],ad.inputs[2])
    c=ramp(nt,ad.outputs[0],[(.22,"#DCF9FF"),(.46,"#C8F1FD"),(.66,"#A4DCEF"),(.92,"#45A6C2")])
    a=N(nt,"ShaderNodeBackground",Strength=1.22);nt.links.new(c,a.inputs[0]);b=N(nt,"ShaderNodeBackground",Color=lin("#CDE9F5"),Strength=.55)
    lp=N(nt,"ShaderNodeLightPath");m=N(nt,"ShaderNodeMixShader");nt.links.new(lp.outputs["Is Camera Ray"],m.inputs[0]);nt.links.new(b.outputs[0],m.inputs[1]);nt.links.new(a.outputs[0],m.inputs[2])
    nt.links.new(m.outputs[0],N(nt,"ShaderNodeOutputWorld").inputs[0])
def light(name,kind,loc,aim,e,col,size=None):
    l=D.lights.new("MX_"+name,kind);l.energy=e;l.color=lin(col)[:3]
    if kind=="SUN": l.angle=size
    else: l.shape="RECTANGLE";l.size,l.size_y=size
    o=D.objects.new("MX_"+name,l);o.location=loc;o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat("-Z","Y").to_euler();coll("06_Lights").objects.link(o);return o
def lights():
    light("Key","SUN",(4,-6,7),(0,0,0),3.0,"#FFF1DF",math.radians(5))
    light("Soft","AREA",(-4.5,-6,3.2),(0,0,.3),190,"#E8F4FF",(3.5,2.2));light("Strip","AREA",(3.2,-5,-.2),(0,0,-1.6),110,"#FFFFFF",(.5,2.6));light("Spark","AREA",(-1.5,-6.5,3.6),(0,0,-.7),150,"#FFFFFF",(4.5,.35));light("Rim","AREA",(-3,5,5),(0,0,1.2),150,"#CFEFFF",(4,3)).data.specular_factor=.25
def cam(loc,aim,lens=40,dof=None,name="MX_Cam"):
    c=D.cameras.get(name) or D.cameras.new(name);o=D.objects.get(name) or D.objects.new(name,c)
    if not o.users_collection: coll("07_Cameras").objects.link(o)
    c.lens=lens;c.sensor_width=36;c.clip_start=.02;o.location=loc;o.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    c.dof.use_dof=bool(dof)
    if dof: c.dof.focus_distance,c.dof.aperture_fstop=dof
    SC.camera=o;return o
def settings(pct=50,spp=24):
    r=SC.render;r.engine="BLENDER_EEVEE";r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,pct;r.fps=30;SC.frame_start,SC.frame_end=1,931
    v=SC.view_settings;v.view_transform="Khronos PBR Neutral";v.look="None";v.exposure=0;v.gamma=1;e=SC.eevee;e.taa_render_samples=spp;e.use_raytracing=True
    r.image_settings.media_type="IMAGE";r.image_settings.file_format="PNG";r.image_settings.color_management="FOLLOW_SCENE"
def still(path):
    import time;t=time.time();SC.render.filepath=path;bpy.ops.render.render(write_still=True);return round(time.time()-t,1)
