# SET B: the fingertip as a cutaway. 1 unit = 1 mm, origin = the wound on the pad, finger points to -Y, pad up (+Z).
# The skin is the very same scanned finger as in set A (end pose), cut at y=0; the cut face is a deformable sheet.
hpose(); hand_to(EA,F1,N1); dg=bpy.context.evaluated_depsgraph_get(); he=HAND.evaluated_get(dg); me0=D.meshes.new_from_object(he); MW=M.Translation((0,0,0))@M.Diagonal((10,10,10,1))@M.Translation(-EA)@HAND.matrix_world; me0.transform(MW)
gi={g.index for g in HAND.vertex_groups if g.name.startswith("index")}; keepw=np.array([sum(g.weight for g in v.groups if g.group in gi) for v in HAND.data.vertices]); bm=bmesh.new(); bm.from_mesh(me0); bm.verts.ensure_lookup_table(); assert len(keepw)==len(bm.verts)
far=[v for v in bm.verts if keepw[v.index]<.45]; bmesh.ops.delete(bm,geom=far,context="VERTS")
def near(v,a): return abs(v.co.x)<a and abs(v.co.y)<a*1.15 and v.co.z>-4.5
for a,c_ in((8.5,2),(4.2,1)):
    es=[e for e in bm.edges if all(near(v,a) for v in e.verts) and e.calc_length()>.12]; bmesh.ops.subdivide_edges(bm,edges=es,cuts=c_,use_grid_fill=True,smooth=0)
g=lambda:list(bm.verts)+list(bm.edges)+list(bm.faces)
bmesh.ops.bisect_plane(bm,geom=g(),plane_co=(0,0,0),plane_no=(0,1,0),dist=1e-4); ce=[e for e in bm.edges if all(abs(v.co.y)<1e-3 for v in e.verts)]; bmesh.ops.split_edges(bm,edges=ce)
bmesh.ops.bisect_plane(bm,geom=g(),plane_co=(0,0,0),plane_no=(1,0,0),dist=1e-4); se=[e for e in bm.edges if all(abs(v.co.x)<1e-3 and abs(v.co.y)<3.2 and v.co.z>-3 for v in e.verts)]; bmesh.ops.split_edges(bm,edges=se)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
def part(sign,nm):
    b2=bm.copy(); bmesh.ops.delete(b2,geom=[f for f in b2.faces if sign*f.calc_center_median().y<0],context="FACES"); bmesh.ops.delete(b2,geom=[v for v in b2.verts if not v.link_faces],context="VERTS"); b2.normal_update(); b2.verts.ensure_lookup_table()
    m=D.meshes.new(nm); lay=np.array([(1. if v.link_faces and np.mean([f.calc_center_median().x for f in v.link_faces])>0 else -1.) for v in b2.verts]); b2.to_mesh(m); b2.free(); o=D.objects.new(nm,m); link(o,"02_Finger_Cutaway"); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); return o,lay
BACK,sb=part(1,"B_skin_back"); FRONT,sf_=part(-1,"B_skin_front"); bm.free()
def getv(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
def getn(o): a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("normal",a); return a.reshape(-1,3).astype(float)
# real ridges: same formula as the skin shader, pushed out along the normal
def pad_of(p):
    X=p/10.; return np.stack([-X[:,0] if PADSGN<0 else X[:,0],-X[:,1],-X[:,2]],-1)
y_=V(F1).normalized(); z_=(V(N1)-y_*V(N1).dot(y_)).normalized(); x_=y_.cross(z_); PB=np.array([x_,y_,z_]); pad_of=lambda p:(p/10.)@PB.T
def ridges(p): s=pad_of(p); rr=np.sqrt(s[:,0]**2+.42*(s[:,1]-.12)**2+.0004); return np.sin(rr*2*pi/.052)*sstep(s[:,2],.75,.35)*sstep(-s[:,1],2.6,1.2)
for o in(BACK,FRONT): attrf(o.data,"pad",pad_of(getv(o)),"FLOAT_VECTOR"); o.data.materials.clear(); o.data.materials.append(D.materials.get("Skin_B") or skin("Skin_B",10.,.5))
RB,RF=getv(BACK),getv(FRONT); RB+=0; print("skin verts",len(RB),len(RF))
# profile of the cut: skin height along x at y=0, from the cut edge of the back part
bvB=BVHTree.FromPolygons([tuple(p) for p in RB],[tuple(p.vertices) for p in BACK.data.polygons])
xs=np.linspace(-9.5,9.5,761); tz=[];bz=[]
for x in xs:
    a=bvB.ray_cast(V((x,.004,30)),V((0,0,-1))); b_=bvB.ray_cast(V((x,.004,-40)),V((0,0,1))); tz.append(a[0].z if a[0] and a[0].z>-12 else np.nan); bz.append(b_[0].z if b_[0] and b_[0].z>-25 else np.nan)
tz,bz=np.array(tz),np.array(bz); ok=np.isfinite(tz)&np.isfinite(bz)&(tz-bz<20)&(abs(xs)<9.2)
i0=len(xs)//2
while not ok[i0]: i0+=1
a=i0
while a>0 and ok[a-1]: a-=1
b_=i0
while b_<len(xs)-1 and ok[b_+1]: b_+=1
XL,XR=xs[a],xs[b_]; print("cut x",XL,XR,"z",tz[i0],bz[i0]); fx,ft,fb=xs[a:b_+1],tz[a:b_+1],bz[a:b_+1]; ZT=lambda x:np.interp(x,fx,ft); ZB=lambda x:np.interp(x,fx,fb)
# --- deformation, shared by skin, cut face, vessels. state dict S_ : c (centre), Rv (pocket size), gap etc.
KZ=1.45; LOBE=None
def deform(p,S_,side,flat=False,tuck=.22):
    c=np.array(S_["c"]); q=(p-c)/np.array([1,1,KZ])
    if flat: q[:,1]=0.; yk=p[:,1].copy()
    r3=np.sqrt((q**2).sum(1))+1e-9; Rr=S_["R"]; k=((r3**3+Rr**3)**(1/3)/r3)[:,None]; o=c+q*k*np.array([1,1,KZ])
    if flat: o[:,1]=yk+3.*sstep(-r3,-tuck,-tuck*.8)*ss(Rr,.05,.4)
    if S_.get("gap",0)>0 or S_.get("gap0",0)>0:
        dpt=S_["gd"]; z0=p[:,2]; low=sstep(z0,-dpt-.25,-dpt+.35); lens=np.clip(1-(p[:,1]/S_.get("gl",1.6))**2,0,1)**.8; fall=np.exp(-np.abs(p[:,0])/1.1); g_=S_["gap"]*low*lens*fall; o[:,0]+=side*g_; o[:,2]+=.55*g_*np.exp(-np.abs(p[:,0])/.5)*sstep(z0,-.9,0)
    return o
# --- cut face: grid in x and depth, finer near the middle and the skin
def spaced(lo,hi,n,c=0.,k=2.2):
    t=np.linspace(-1,1,n); s=np.sinh(k*t)/np.sinh(k); return np.where(s<0,c+(c-lo)*s,c+(hi-c)*s)
nL=190; gxl=-(np.linspace(0,1,nL)**1.35)*(-XL); gxr=(np.linspace(0,1,nL)**1.35)*XR; nZ=330; dz=np.linspace(0,1,nZ)**1.25
def lob(x,z,s,sd):
    """rounded lumps (fat lobules): returns 0 at the seams, 1 on top, plus a random id"""
    gx,gz=x/s,z/s; ix,iz=np.floor(gx),np.floor(gz); d1=np.full(x.shape,9.); d2=d1.copy(); idn=np.zeros_like(x)
    for i in(-1,0,1):
        for j in(-1,0,1):
            cx,cz=ix+i,iz+j; h=np.sin(cx*127.1+cz*311.7+sd)*43758.5453; h2=np.sin(cx*269.5+cz*183.3+sd)*43758.5453; px_=cx+.5+.42*(2*(h%1)-1); pz=cz+.5+.42*(2*(h2%1)-1); d=np.hypot(gx-px_,gz-pz); n_=d<d1; d2=np.where(n_,d1,np.minimum(d2,d)); idn=np.where(n_,h%1,idn); d1=np.where(n_,d,d1)
    return np.clip(d2-d1,0,1),idn
def relief(Xg,Z,dep,fat0,bone=True):
    fl=fat0+.45*np.sin(Xg*.9+1)+.25*np.sin(Xg*2.3); l1,id1=lob(Xg+.18*np.sin(Z*1.7)+.1*np.sin(Z*4),Z+.15*np.sin(Xg*2.1),1.0,3.); l2,id2=lob(Xg,Z,.30,9.); fat=sstep(dep,fl-.25,fl+.35)
    p3=np.stack([Xg,np.zeros_like(Xg),Z],-1).reshape(-1,3); col=.04*ns(p3@np.array([[.8,0,.6],[0,1,0],[-.6,0,.8]]),1.9,ns(p3,.7)[:,None]*2).reshape(Xg.shape)+.018*ns(p3@np.array([[.6,0,-.8],[0,1,0],[.8,0,.6]]),4.7,ns(p3,1.3,2.)[:,None]*2).reshape(Xg.shape)
    rel=fat*(.40*(1-(1-np.clip(l1,0,.8)/.8)**2.4)+.035*np.clip(l2,0,.5)**.5)+(1-fat)*(col+.02); rel*=sstep(dep,0,.12); bm_=sstep(np.hypot(Xg/3.1,(Z+8.6)/2.2),1.06,.97) if bone else np.zeros_like(Xg); rel=rel*(1-bm_)+bm_*(.12+.02*ns(p3,3.).reshape(Xg.shape)); return rel,fat,l1,id1,bm_
def face(nm,gx,ZT_,ZB_,side,c_,mat,fat0=3.9,epi=.95,bone=True,yoff=0.):
    Xg,Dg=np.meshgrid(gx,dz); T_=ZT_(gx); Hh=T_-ZB_(gx); dep=Dg*Hh[None,:]; Z=T_[None,:]-dep; rel,fat,l1,id1,bm_=relief(Xg,Z,dep,fat0,bone)
    vs=np.stack([Xg,-rel+yoff,Z],-1).reshape(-1,3); n=len(gx); fs=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(nZ-1) for i in range(n-1)]; o=mesh(nm,vs,fs,mat,c_); attrf(o.data,"rest",np.stack([Xg,dep,Z],-1).reshape(-1,3),"FLOAT_VECTOR"); attrf(o.data,"fat",fat.ravel()); attrf(o.data,"lid",id1.ravel()); attrf(o.data,"seam",l1.ravel()); attrf(o.data,"bone",bm_.ravel()); return o,vs,np.full(len(vs),side)
def flesh(nm,ridge=.52,epi=.95,fatc=((.66,.20,.085),(.74,.30,.14)),derm=((.60,.085,.07),(.68,.16,.13)),scar=False):
    q=NT(nm); rs=q.attr("rest","Vector"); s=q.sep(rs); x,d,z=s[0],s[1],s[2]; fat=q.attr("fat"); lid=q.attr("lid"); seam=q.attr("seam"); bone=q.attr("bone"); p=q.comb(x,0.,z)
    n1=q.noise(p,1.3,3); n2=q.noise(q.mp(p,sc=(1,1,2.6)),4.5,3); n3=q.noise(p,16.,2)
    # dermis: fibres and colour drift
    c=q.mix(q.mr(n1,.3,.7),derm[0],derm[1]); c=q.mix(q.f("MULTIPLY",q.mr(n2,.52,.68),.55),c,(.76,.33,.27)); c=q.mix(q.f("MULTIPLY",q.mr(n2,.45,.30),.5),c,(.40,.03,.028))
    cf=q.mix(lid,fatc[0],fatc[1]); cf=q.mix(q.mr(seam,.26,.0,smooth=True),cf,(.42,.05,.04)); c=q.mix(fat,c,cf)
    # living skin layer with finger-like pegs, then the dry striped outer layer
    peg=q.f("POWER",q.f("ABSOLUTE",q.f("SINE",q.f("ADD",q.f("MULTIPLY",x,pi/ridge),q.f("MULTIPLY",q.f("SUBTRACT",n1,.5),1.6)))),1.4); db=q.f("ADD",epi-.20,q.f("ADD",q.f("MULTIPLY",peg,.34),q.f("MULTIPLY",q.f("SUBTRACT",q.noise(p,5.,1),.5),.12)))
    dc=q.f("ADD",epi*.46,q.f("MULTIPLY",q.f("SUBTRACT",n1,.5),.12)); live=q.mr(d,q.f("ADD",db,.012),q.f("SUBTRACT",db,.012)); cells=q.vor(q.comb(q.f("MULTIPLY",x,1.),0.,q.f("MULTIPLY",d,1.25)),17.); ce_=q.mix(q.mr(cells,.25,.62),(.50,.055,.085),(.29,.014,.04)); base=q.mr(q.f("ABSOLUTE",q.f("SUBTRACT",d,q.f("SUBTRACT",db,.035))),.045,.02); ce_=q.mix(q.f("MULTIPLY",base,.7),ce_,(.20,.008,.04)); c=q.mix(live,c,ce_)
    dry=q.mr(d,q.f("ADD",dc,.015),q.f("SUBTRACT",dc,.015)); st=q.f("SINE",q.f("ADD",q.f("MULTIPLY",d,95.),q.f("MULTIPLY",q.noise(p,3.5,2),9.))); cd_=q.mix(q.mr(st,-1,1),(.72,.30,.20),(.82,.50,.38)); cd_=q.mix(q.mr(d,.07,.0),cd_,(.62,.17,.10)); c=q.mix(dry,c,cd_)
    cb=q.mix(q.mr(q.noise(p,2.2,4),.35,.65),(.78,.58,.40),(.70,.44,.28)); cb=q.mix(q.mr(q.vor(p,3.6),.16,.05),cb,(.45,.14,.08)); c=q.mix(bone,c,cb)
    # inflammation around the splinter
    inf=q.f("MULTIPLY",q.prop("infl"),q.mr(q.vf("DISTANCE",q.comb(x,0.,q.f("MULTIPLY",z,.62)),(0,0,-2.3)),3.2,.3,smooth=True)); c=q.mix(q.f("MULTIPLY",inf,.6),c,(.56,.018,.016))
    h=q.f("ADD",q.f("MULTIPLY",n2,.6),q.f("ADD",q.f("MULTIPLY",n3,.35),q.f("MULTIPLY",q.f("MULTIPLY",live,cells),-.5))); h=q.f("ADD",h,q.f("MULTIPLY",q.f("MULTIPLY",dry,st),.12)); nb=q.bump(h,.6,.07)
    pw=q.f("MULTIPLY",q.mr(q.f("ABSOLUTE",q.f("SUBTRACT",q.vf("DISTANCE",q.comb(x,0.,z),(.35,0,-4.6)),q.prop("pulse"))),1.9,0.,smooth=True),q.prop("pulse_on")); thin=q.attr("thin"); glow=q.f("MULTIPLY",thin,q.prop("daylight")); em=q.mix(pw,q.mix(glow,c,(.42,.72,1.)),(1.,.012,.008)); rg=q.mix(dry,q.mix(fat,(.36,)*3,(.30,)*3),(.62,)*3)
    q.fin(q.bsdf(col=c,rough=rg,nrm=nb,spec=.42,ec=em,es=q.f("ADD",q.f("ADD",.06,q.f("MULTIPLY",inf,.10)),q.f("ADD",q.f("MULTIPLY",glow,.9),q.f("MULTIPLY",pw,.34))))); return q.m
FLESH=flesh("Flesh_B"); P("infl",0); P("daylight",0)
FL,RFL,sFL=face("B_cut_left",gxl[::-1],ZT,ZB,-1.,"02_Finger_Cutaway",FLESH); FR,RFR,sFR=face("B_cut_right",gxr,ZT,ZB,1.,"02_Finger_Cutaway",FLESH)
for o,v in((FL,RFL),(FR,RFR)): attrf(o.data,"thin",np.zeros(len(v)))
# back of the sliding front part (its own cut face, seen edge-on only)
FB,_,_=face("B_front_face",np.linspace(XL,XR,60),ZT,ZB,0,"02_Finger_Cutaway",FLESH); FB.data.vertices.foreach_set("co",(getv(FB)*np.array([1,-.0,1])+np.array([0,-.02,0])).astype(np.float32).ravel()); attrf(FB.data,"thin",np.zeros(len(FB.data.vertices)))
# --- splinter
q=wood("Wood_Splinter",.10,.11,1.5,(1.,.80,.62),.50); fr_=q.n("ShaderNodeLayerWeight"); fr_.inputs[0].default_value=.4; q.fin(q.bsdf(col=q.col,rough=q.rg,nrm=q.nn,spec=.35)); WOODB=q.m; SLEN=3.5; SPL=shard("SPLINTER","02_Finger_Cutaway",WOODB,L=SLEN,W=.56,seed=12,n=56,m=160,tip=.62,jag=.07,flat=.75,uvs=1.); SPL.rotation_mode="QUATERNION"; SP_TIP=V((.35,-.36,-4.75)); SP_DIR=V((-.13,0,1)).normalized()
def spl(tip,dr,vis=True): SPL.location=V(tip); SPL.rotation_quaternion=V(dr).normalized().to_track_quat("Z","X"); SPL.hide_render=not vis
# --- vessels, nerve, sweat ducts: tubes laid on the cut face
tubes=[]
def tube(nm,pts,rad,mat,n=10,taper=.35,side=None,bulge=.55):
    pts=np.array(pts,float); T=np.linspace(0,1,len(pts)); m=max(24,len(pts)*9); t=np.linspace(0,1,m); P_=np.stack([np.interp(t,T,pts[:,k]) for k in range(3)],-1)
    for _ in range(14): P_[1:-1]=.5*P_[1:-1]+.25*(P_[:-2]+P_[2:])
    P_[:,0]+=.07*np.sin(t*23+pts[0,0]*3)*rad**.3; P_[:,2]+=.07*np.sin(t*19+pts[0,2]*5)*rad**.3; d=np.gradient(P_,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; u=np.array([0,1.,0]); nrm=np.cross(d,u); nrm/=np.linalg.norm(nrm,axis=1)[:,None]+1e-9; rr=rad*(1-(1-taper)*t)*(1+.10*np.sin(t*31)); a=np.linspace(0,2*pi,n,endpoint=False)
    vs=(P_[:,None]+rr[:,None,None]*(np.cos(a)[None,:,None]*nrm[:,None]+np.sin(a)[None,:,None]*u)).reshape(-1,3); xc=np.repeat(P_[:,0],n); zc=np.repeat(P_[:,2],n); vs[:,1]-=rad*bulge+np.repeat(np.array([relief(P_[:,0:1],P_[:,2:3],ZT(P_[:,0:1])-P_[:,2:3],3.9)[0][:,0]]).ravel()*.9,n); fs=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)]; o=mesh(nm,vs,fs,mat,"02_Finger_Cutaway"); ds=np.linalg.norm(P_-np.array([.35,0,-4.6]),axis=1); attrf(o.data,"dist",np.repeat(ds,n)); sd=np.where(vs[:,0]>=0,1.,-1.) if side is None else np.full(len(vs),side); tubes.append((o,vs,sd)); return o
def vessel(nm,c1,c2):
    q=NT(nm); n=q.noise(q.tc("Object"),3.,2); c=q.mix(n,c1,c2); d=q.attr("dist"); w_=q.f("ABSOLUTE",q.f("SUBTRACT",d,q.prop("pulse"))); pl=q.f("MULTIPLY",q.mr(w_,1.7,.0,smooth=True),q.prop("pulse_on")); q.fin(q.bsdf(col=c,rough=.25,spec=.55,nrm=q.bump(n,.4,.05),ec=q.mix(pl,c,(1.,.055,.02)),es=q.f("ADD",.08,q.f("MULTIPLY",pl,1.5)))); return q.m
ART=vessel("Artery",(.62,.012,.010),(.48,.006,.006)); VEI=vessel("Vein",(.10,.022,.11),(.07,.014,.075)); P("pulse",0); P("pulse_on",0)
rv=random.Random(11)
def tree(nm,p,ang,rad,ln,mat,dep=0,ymin=-9.):
    pts=[p]; a=ang
    for i in range(6):
        a+=rv.uniform(-.38,.38); p2=(p[0]+cos(a)*ln/6,0.,p[2]+sin(a)*ln/6); lim=float(ZT(p2[0]))-1.75
        if p2[2]>lim: a=-.15 if cos(a)>0 else pi+.15; p2=(p[0]+cos(a)*ln/6,0.,min(p[2],lim+.1)+sin(a)*ln/6)
        p=p2; pts.append(p)
    if max(abs(q[0]) for q in pts)>7.6 and dep>0: return
    tube(f"{nm}_{len(tubes)}",pts,rad,mat,n=12 if rad>.09 else 8,taper=.55)
    if dep<3:
        for k in(-1,1): tree(nm,pts[-1] if k>0 else pts[4],a+k*rv.uniform(.35,.8),rad*.56,ln*rv.uniform(.55,.72),mat,dep+1)
tree("art",(-6.8,0,-5.1),.10,.19,4.2,ART); tree("art",(6.9,0,-5.6),pi-.12,.20,4.4,ART); tree("vein",(-7.,0,-6.3),-.02,.23,5.0,VEI,1); tree("vein",(7.1,0,-6.7),pi+.05,.22,4.2,VEI,1); tree("art",(-2.6,0,-5.2),1.15,.10,1.9,ART,2); tree("art",(2.9,0,-5.4),1.9,.10,1.9,ART,2)
for x in np.arange(-6.24,6.3,.52):                                      # capillary loops in the pegs
    if abs(x)<.3: continue
    z0=float(ZT(x)); tube(f"cap{x:.1f}",[(x-.05,0,z0-1.75),(x-.06,0,z0-1.15),(x,0,z0-.93),(x+.06,0,z0-1.15),(x+.05,0,z0-1.75)],.022,ART,n=6,taper=1.)
dq=NT("Duct"); dq.fin(dq.bsdf(col=(.70,.36,.30),rough=.35,ec=(.7,.3,.25),es=.05))
for x,zb,sd in((-3.15,-3.5,-1.),(1.95,-3.3,1.),(4.55,-3.6,1.),(-5.0,-3.6,-1.)):   # sweat ducts: coiled gland below, corkscrew through the dry layer
    z0=float(ZT(x)); pts=[(x+.28*cos(i*1.25)*(.4+.6*sin(i*.7)**2),0,zb+.26*sin(i*1.25)-.1*sin(i*.5)) for i in range(20)]+[(x+.05*sin(k*2.1),0,zb+(z0-.85-zb)*k/6) for k in range(1,7)]+[(x+.055*sin(k*1.57),0,z0-.85+.84*k/14) for k in range(15)]; tube(f"duct{x:.1f}",pts,.052,dq.m,n=8,taper=.8,side=sd)
# --- pus: closed body that exactly fills the pocket, flat on the cut, plus a puddle on the skin
def pusmat(nm,fogn=False):
    q=NT(nm); p=q.tc("Object"); n1=q.noise(p,1.4,2); v1=q.vor(p,7.5,"SMOOTH_F1"); lum=q.mr(v1,.12,.5); c=q.mix(lum,(.80,.60,.19),(.64,.40,.085)); c=q.mix(q.mr(n1,.4,.7),c,(.80,.65,.29)); q.fin(q.bsdf(col=c,rough=.23,spec=.5,nrm=q.bump(q.f("ADD",q.f("MULTIPLY",lum,-1.),n1),.5,.05),ec=(.80,.58,.20),es=.12,coat=.25,coatr=.1)); return q.m
PUS=pusmat("Pus"); nu,nv=96,64; U_,Vv=np.meshgrid(np.linspace(0,2*pi,nu,endpoint=False),np.linspace(0,1,nv)); fsq=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)]
PB1=mesh("PUS_pocket",np.zeros((nu*nv,3)),fsq,PUS,"02_Finger_Cutaway"); PB2=mesh("PUS_back",np.zeros((nu*nv,3)),fsq,PUS,"02_Finger_Cutaway")
def pus(S_,f):
    c=np.array(S_["c"]); Rr=S_["R"]; vis=bool(Rr>.06)
    for o in(PB1,PB2): o.hide_render=not vis
    if not vis: return
    rim=1.05+.012*np.sin(5*U_+f*.09)+.01*np.sin(9*U_-f*.07); nk=S_.get("neck",0.)*np.exp(-((U_-pi/2)/.20)**2)*Vv**3; rr=Rr*Vv*rim*(1+nk); x=rr*np.cos(U_); z=rr*np.sin(U_)*KZ; lump=.05*np.sin(3.1*x+f*.05)*np.sin(2.7*z-f*.06)+.03*np.sin(6.3*x-f*.06+1)*np.sin(5.2*z+f*.05)
    y=-.20-.06*(1-Vv**4)-.5*lump*(1-Vv**3)*min(1,Rr); y=np.where(Vv>.985,.05,y); v=np.stack([c[0]+x,y,c[2]+z],-1).reshape(-1,3); side=np.sign(v[:,0]); setv(PB1,v)
    yb=Rr*np.sqrt(np.clip(1-Vv**2,0,1)); setv(PB2,np.stack([c[0]+x,yb,c[2]+z],-1).reshape(-1,3))
npx=150; GX,GY=np.meshgrid(np.linspace(-6,6,npx),np.linspace(-7,7,npx)); PUD=mesh("PUS_puddle",np.stack([GX,GY,GX*0],-1).reshape(-1,3),[(j*npx+i,j*npx+i+1,(j+1)*npx+i+1,(j+1)*npx+i) for j in range(npx-1) for i in range(npx-1)],PUS,"02_Finger_Cutaway"); bvF=BVHTree.FromPolygons([tuple(p) for p in RF],[tuple(p.vertices) for p in FRONT.data.polygons]); SURF=np.array([((bvB if y>0 else bvF).ray_cast(V((x,y,30)),V((0,0,-1)))[0] or V((0,0,-12))).z for x,y in zip(GX.ravel(),GY.ravel())])
LX,LZ=np.meshgrid(np.linspace(-.8,.8,20),np.linspace(-3.4,-.16,30)); RLIN=np.stack([LX,LX*0+.42,LZ+ZT(LX)-ZT(0)],-1).reshape(-1,3); lq=NT("Wound_Lining"); lq.fin(lq.bsdf(col=(.20,.010,.010),rough=.35)); LIN=mesh("B_lining",RLIN,[(j*20+i,j*20+i+1,(j+1)*20+i+1,(j+1)*20+i) for j in range(29) for i in range(19)],lq.m,"02_Finger_Cutaway")
# inner walls of the opening, behind the cut
def apply_b(S_,f,front=0.,fronthide=False):
    """S_: pocket/opening state. front: how far (mm) the front of the finger has slid down"""
    setv(BACK,deform(RB,S_,sb))
    for o,v,s in((FL,RFL,sFL),(FR,RFR,sFR)): setv(o,deform(v,S_,s,True))
    for o,v,s in tubes: setv(o,deform(v,S_,s,True,.80))
    setv(LIN,deform(RLIN,dict(S_,gap=0),0.))
    fronthide=fronthide or front>25; FRONT.hide_render=FB.hide_render=fronthide
    if not fronthide: setv(FRONT,deform(RF,S_,sf_)); FRONT.location=FB.location=(0,-.03-.5*ss(front,0,1.5),-front)
    if S_.get("thin",0)>0:
        for o,v in((FL,RFL),(FR,RFR)): attrf(o.data,"thin",np.exp(-(v[:,0]/1.5)**2)*sstep(v[:,2],S_["c"][2],S_["c"][2]+.3)*S_["thin"])
    pus(S_,f); LIN.hide_render=bool(S_["R"]>.3)
def puddle(h,wx,wy,cx=0.,cy=0.,f=0,ymin=-9.):
    """pus on the skin: height h, spread wx/wy (mm)"""
    PUD.hide_render=bool(h<.02)
    if h<.02: return
    x,y=GX-cx,GY-cy; S3=(SURF+PUDB).reshape(GX.shape); a=np.arctan2(y,x); d=np.hypot(x/wx,y/wy)*(1+.13*np.sin(3*a+1.)+.09*np.sin(5*a+2.6)+.05*np.sin(9*a)); z=h*np.sqrt(np.clip(1-d**2.2,0,1))*(1+.10*np.sin(2.1*x+f*.05)*np.sin(1.8*y-f*.04)); k=np.minimum(1,1/np.maximum(d,1e-6)); X_=cx+x*k; Y_=np.maximum(cy+y*k,ymin); i=np.clip((X_+6)/12*(npx-1),0,npx-1.001); j=np.clip((Y_+7)/14*(npx-1),0,npx-1.001); i0,j0=i.astype(int),j.astype(int); u,v=i-i0,j-j0; s=S3[j0,i0]*(1-u)*(1-v)+S3[j0,i0+1]*u*(1-v)+S3[j0+1,i0]*(1-u)*v+S3[j0+1,i0+1]*u*v
    setv(PUD,np.stack([X_,Y_,s+np.where(d<1,z,0)-.03],-1).reshape(-1,3))
PUDB=0.
print("SET B ok",sum(len(o.data.vertices) for o in coll("02_Finger_Cutaway").objects))
