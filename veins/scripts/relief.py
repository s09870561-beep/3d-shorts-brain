# RELIEF: the cut faces as real geometry (not flat boxes): grape-like fat globules, wavy layer boundaries,
# rounded muscle bundles, tissue pressed in round the needle. Runs at the end of set_inside.py (same namespace).
from mathutils import kdtree
XA,XB=-14.,16.
def zf(x): return ZF+.07*np.sin(.85*x+.6)+.04*np.sin(2.1*x+2.)              # fat / fascia
def zm(x): return zf(x)-(.10+.035*np.sin(1.7*x+.3))                          # fascia / muscle
def zd(x): return ZD+.14*np.sin(.5*x+1.)+.07*np.sin(1.6*x)                   # fat / dermis
def ze(x): return ZE+.10*np.sin(.9*x+2.2)+.05*np.sin(2.7*x)                  # dermis / epidermis
def ndl_dist(x,z):
    """distance (in the cut plane) from the needle axis, and the axis coordinate s"""
    s_=x*ND.x+z*ND.z; return np.abs(-x*ND.z+z*ND.x),s_
def band(nm,x0,x1,zlo,zhi,nx_,nz_,mat,c="01_Tissue"):
    """grid between two curves z=zlo(x)..zhi(x); returns object, (X,Z) arrays"""
    xs_=np.linspace(x0,x1,nx_); v_=np.linspace(0,1,nz_); X,Vv=np.meshgrid(xs_,v_,indexing="ij"); Z=zlo(X)+(zhi(X)-zlo(X))*Vv
    idx=np.arange(nx_*nz_).reshape(nx_,nz_); a,b,c2,d2=idx[:-1,:-1].ravel(),idx[1:,:-1].ravel(),idx[1:,1:].ravel(),idx[:-1,1:].ravel()
    F_=np.stack([a,d2,c2,b],-1)                                              # normals toward -Y (camera)
    vs=np.stack([X.ravel(),np.zeros(X.size),Z.ravel()],-1); o=nmesh(nm,vs,F_,mat,c); return o,X.ravel(),Z.ravel()
def needle_relief(X,Z,y,press=.10):
    """tissue pushed in round the shaft (a groove that hugs it); inside the shaft it sits behind the steel"""
    dn,s_=ndl_dist(X,Z); on=(s_<S_TIP+.2); g=np.clip((dn-NRO)/.35,0,1); g=g*g*(3-2*g)
    y=np.where(on,y*g-.006*(1-g),y); return y
# ---------------------------------------------------------------- fat globules
rgF=np.random.default_rng(11); C_=[]; RR_=[]
def zone_ok(x,z): return (z>zf(x)-.1 and z<-VRO+.05) or (z>VRO-.05 and z<zd(x)+.1)
tries=0
while tries<60000 and len(C_)<2600:
    tries+=1; x=rgF.uniform(XA-.5,XB+.5); z=rgF.uniform(ZF-.3,ZD+.3); r_=rgF.uniform(.13,.40)**1.
    if not zone_ok(x,z): continue
    if C_:
        d_=np.hypot(np.array(C_)[:,0]-x,np.array(C_)[:,1]-z)
        if np.any(d_<(np.array(RR_)+r_)*.64): continue
    C_.append((x,z)); RR_.append(r_)
C_=np.array(C_); RR_=np.array(RR_); kd=kdtree.KDTree(len(C_))
for i,(x,z) in enumerate(C_): kd.insert((x,0,z),i)
kd.balance(); LOBR=rgF.uniform(0,1,len(C_))
def globules(X,Z,edge_lo,edge_hi):
    h=np.zeros(X.size); val=np.ones(X.size); lob=np.zeros(X.size)
    for i,(x,z) in enumerate(zip(X,Z)):
        best=0.; bi=0
        for (co,j,dist) in kd.find_n((x,0,z),5):
            rj=RR_[j]*1.30; t=1-(dist/rj)**2
            if t>0:
                cap=RR_[j]*math.sqrt(t)
                if cap>best: best=cap; bi=j
        h[i]=best; lob[i]=LOBR[bi]; val[i]=1-best/(RR_[bi] if best>0 else 1.)
    tap=np.clip(np.minimum(Z-edge_lo,edge_hi-Z)/.12,0,1); tap=tap*tap*(3-2*tap); return h*tap,np.clip(val,0,1),lob
def m_fat2():
    q=NT("Fat2"); p=q.tc("Object"); val=q.attr("val"); lob=q.attr("lob"); n=q.noise(p,3.,3)
    sep=q.mr(val,.62,.92,0.,1.,smooth=True); c=q.mix(lob,(.78,.50,.10),(.68,.38,.06)); c=q.mix(q.f("MULTIPLY",n,.35),c,(.62,.30,.06))
    c=q.mix(q.f("MULTIPLY",q.mr(val,.0,.35,1.,0.),.18),c,(.80,.62,.28))                  # light domes (thin translucent tops)
    cap=q.mr(q.f("ABSOLUTE",q.f("SUBTRACT",q.noise(p,1.6,2,.5,dist=.7),.5)),0.,.02,1.,0.); c=q.mix(sep,c,(.62,.38,.32)); c=q.mix(q.f("MULTIPLY",cap,sep),c,(.42,.04,.05))
    st=q.f("MAXIMUM",stain(q,p,"fat"),stain(q,p,"fat2",aspect=1.2)); seep=q.f("MULTIPLY",st,q.mr(val,.35,.85,0.,1.,smooth=True)); c=q.mix(q.f("MULTIPLY",st,.25),c,(.55,.12,.05)); c=q.mix(seep,c,(.16,.006,.012))
    fine=q.n("ShaderNodeTexVoronoi",feature="SMOOTH_F1"); q.put(fine.inputs["Vector"],p); q.put(fine.inputs["Scale"],7.); nrm=q.bump(fine.outputs["Distance"],.06,.02)
    return q.fin(q.bsdf(col=c,rough=q.mr(seep,0.,1.,q.mr(val,.2,.9,.20,.42),.10),sss=.55,sssr=.30,coat=q.f("ADD",.35,q.f("MULTIPLY",seep,.5)),coatr=.08,nrm=nrm,spec=.55))
MF2=m_fat2()
for nm,zlo,zhi,nz_ in(("FAT_FACE_LO",zf,lambda x:-VRO+0*x,64),("FAT_FACE_HI",lambda x:VRO+0*x,zd,80)):
    o,X,Z=band(nm,XA,XB,zlo,zhi,860,nz_,MF2); h,val,lob=globules(X,Z,zlo(X),zhi(X))
    y=-(.012+.30*h)+.004*ns(np.stack([X,X*0,Z],-1),9.); y=needle_relief(X,Z,y)
    co=np.stack([X,y,Z],-1); setv(o,co); attrf(o.data,"val",val); attrf(o.data,"lob",lob)
# ---------------------------------------------------------------- fascia, dermis, epidermis faces (wavy edges, slight bulge)
o,X,Z=band("FASCIA_FACE",XA,XB,zm,zf,860,8,MFa); t_=(Z-zm(X))/np.maximum(zf(X)-zm(X),1e-3); y=-(.015+.025*np.sin(pi*t_)); setv(o,np.stack([X,needle_relief(X,Z,y),Z],-1))
o,X,Z=band("DERMIS_FACE",XA,XB,zd,ze,700,40,MDe); y=-(.02+.01*ns(np.stack([X,X*0,Z],-1),3.)); setv(o,np.stack([X,needle_relief(X,Z,y),Z],-1))
o,X,Z=band("EPI_FACE",XA,XB,ze,lambda x:ZS+.03*np.sin(1.3*x),700,8,MEp); setv(o,np.stack([X,needle_relief(X,Z,np.full(X.size,-.02)),Z],-1))
# ---------------------------------------------------------------- muscle: rounded fascicles with perimysium grooves
def m_muscle2():
    q=NT("Muscle2"); p=q.tc("Object"); bnd=q.attr("bnd"); bid=q.attr("bid"); fib=q.noise(q.mp(p,sc=(.30,1.,14.)),2.,3,.5); fib2=q.noise(q.mp(p,sc=(.12,1.,5.)),2.,2)
    fine=q.noise(q.mp(p,sc=(.05,1.,30.)),2.,4,.6,dist=.3)
    c=q.mix(bid,(.30,.02,.03),(.46,.06,.06)); c=q.mix(q.mr(fib,.4,.62),q.mix(.5,c,(.24,.02,.03)),c); c=q.mix(q.mr(fine,.42,.6,0.,.45),c,(.56,.16,.13)); c=q.mix(q.mr(fib2,.3,.7,0.,.25),c,(.52,.12,.10))
    grv=q.mr(bnd,.72,.97,0.,1.,smooth=True); c=q.mix(grv,c,(.16,.01,.02))                                      # deep wet grooves
    peri=q.mr(q.f("ABSOLUTE",q.f("SUBTRACT",bnd,.86)),.035,.0,0.,1.); c=q.mix(q.f("MULTIPLY",peri,.55),c,(.58,.42,.40))   # thin pale perimysium lip
    marb=q.f("MULTIPLY",grv,q.mr(q.noise(q.mp(p,sc=(.12,1.,.5)),1.2,2),.58,.66)); c=q.mix(marb,c,(.74,.56,.24))
    st=stain(q,p,"mus",aspect=1.1,soft=.8); seep=q.f("MULTIPLY",st,q.mr(bnd,.55,.9,0.,1.,smooth=True)); c=q.mix(seep,c,(.14,.006,.012))
    wet=q.f("MAXIMUM",seep,q.f("MULTIPLY",grv,.8)); h=q.f("ADD",q.f("MULTIPLY",fine,.7),q.f("ADD",fib,q.f("MULTIPLY",fib2,.4)))
    return q.fin(q.bsdf(col=c,rough=q.mr(wet,0.,1.,.55,.14),sss=.25,sssr=.2,coat=q.mr(wet,0.,1.,.06,.7),coatr=.08,sheen=.25,nrm=q.bump(h,.45,.012),spec=.4))
MM2=m_muscle2()
o,X,Z=band("MUSCLE_FACE",XA,XB,lambda x:-11.+0*x,zm,700,190,MM2)
bw=.36+.08*np.sin(.37*X+.8*np.floor((zm(X)-Z)/.6))                          # bundle width varies
w_=(zm(X)-Z+.10*np.sin(.6*X+1.3)+.06*np.sin(1.9*X))/bw; fr_=w_-np.floor(w_); edge=np.minimum(fr_,1-fr_)
bnd=1-np.clip(edge/.5,0,1); dome=np.sqrt(np.clip(1-(1-2*edge)**2,0,1))
bid=(np.sin(np.floor(w_)*12.9898+np.floor(X/7.)*4.1)*43758.5453)%1.; hv_=.55+.9*((np.sin(np.floor(w_)*78.233+1.7)*43758.5453)%1.)
y=-(.02+.07*dome*hv_)-.006*ns(np.stack([X,X*0,Z],-1),6.); top=np.clip((zm(X)-Z)/.12,0,1); y=y*top+(-.015)*(1-top)
setv(o,np.stack([X,y,Z],-1)); attrf(o.data,"bnd",bnd); attrf(o.data,"bid",bid)
for nm in("FAT_FACE_LO","FAT_FACE_HI","FASCIA_FACE","DERMIS_FACE","EPI_FACE","MUSCLE_FACE"):
    me=D.objects[nm].data; me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.update()
# ---------------------------------------------------------------- red cells escaping inside the leak (half sunk in the pool surface)
pv_=np.array([v.co[:] for v in POOL.data.vertices]); pn_=np.array([v.normal[:] for v in POOL.data.vertices]); rgE=np.random.default_rng(5)
cand=np.where((pn_[:,1]<-.35)&(pv_[:,1]<-.05))[0]; pick=rgE.choice(cand,min(14,len(cand)),replace=False) if len(cand) else []
for k_,i_ in enumerate(pick):
    o=D.objects.new(f"RBC_ESC_{k_:02d}",SRC.data); link(o,"03_Blood"); o.location=V(pv_[i_])-V(pn_[i_])*.075
    o.rotation_mode="QUATERNION"; o.rotation_quaternion=(V(pn_[i_])+V(rgE.normal(0,.6,3))).normalized().to_track_quat('Z','Y'); o.scale=(.95,.95,.95)
print("relief:",len(C_),"fat globules,",len(pick),"escaping cells")
