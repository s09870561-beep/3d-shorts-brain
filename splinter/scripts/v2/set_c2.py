# SET C v2: cell scale. 1 unit = one white cell (13 microns). Wood tower at the origin, the side facing -X is the front.
for n,v in(("fr",.30),("fg",.030),("fb",.030),("fd",34.),("f0",7.)): P(n,v)
def fog(q,sh,k=1.):
    d=q.n("ShaderNodeCameraData").outputs["View Distance"]; t=q.f("SUBTRACT",1.,q.f("EXPONENT",q.f("MULTIPLY",q.f("MAXIMUM",q.f("SUBTRACT",d,q.prop("f0")),0.),q.f("DIVIDE",-k,q.prop("fd"))))); wn=q.sep(q.tc("Window")); r_=q.vf("LENGTH",q.comb(q.f("MULTIPLY",q.f("SUBTRACT",wn[0],.30),.95),q.f("MULTIPLY",q.f("SUBTRACT",wn[1],.62),1.15),0.)); g=q.mr(r_,.0,.75,2.1,.30,smooth=True); return q.mixs(t,sh,q.emis(q.vf("SCALE",q.comb(q.prop("fr"),q.prop("fg"),q.prop("fb")),sc=g),1.))
TL,TW=420.,38.
def tower_r(A,Z):
    a=A; r_=1+.13*np.cos(2*a+.6)+.07*np.cos(3*a+2.)+.035*np.cos(7*a+1.+.004*Z)+.022*np.cos(13*a+.5+.006*Z)+.016*np.cos(23*a+2.2+.01*Z)+.011*np.cos(41*a+.02*Z)
    st=.018*np.tanh(6*np.sin(.11*Z+3*a+1.))+.012*np.tanh(7*np.sin(.23*Z-5*a)); rd=TW/2*(r_+st)
    u=a*19.; w=u+.16*np.sin(.31*Z+1.)+.08*np.sin(.83*Z+2*u); f1=np.abs(np.sin(w*1.25))**.55; f2=np.abs(np.sin(w*3.1+.7*np.sin(.2*Z)))**.6; f3=np.abs(np.sin(w*7.3+.5*np.sin(.5*Z+u)))**.7; br=.5+.5*np.tanh(7*np.sin(.42*Z+2.6*np.floor(w*1.25/pi))); return rd+.42*f1+.16*f2+.05*f3+.16*br*f1          # bundles of wood fibres, some broken short
def tower_p(A,Z): r_=tower_r(A,Z); return np.stack([r_*np.cos(A)+.00006*Z*Z,r_*np.sin(A)*.8,Z],-1)
def wood_d(p): """signed distance to the wood, about right near its front"""; x=p[...,0]-.00006*p[...,2]**2; y=p[...,1]/.8; return (np.hypot(x,y)-tower_r(np.arctan2(y,x)%(2*pi),p[...,2]))*.9
def towmat(nm,far=False):
    q=NT(nm); uv=q.attr("UVMap","Vector"); c2=q.img(TEX4+"diff_4k.jpg",q.mp(uv,loc=(.3,.1,0),sc=(.060,.036,1))); g2=q.rgb(c2)[1]; n1=q.nmap(q.img(TEX4+"nor_gl_4k.jpg",q.mp(uv,loc=(.3,.1,0),sc=(.060,.036,1)),nc=True),1.3); fib=q.noise(q.mp(uv,sc=(9.,.5,1)),1.,4); fi2=q.noise(q.mp(uv,sc=(34.,1.6,1)),1.,3); cav=q.attr("cav")
    k=q.f("ADD",q.f("MULTIPLY",g2,.9),q.f("ADD",q.f("MULTIPLY",q.f("SUBTRACT",fib,.5),.55),q.f("MULTIPLY",q.f("SUBTRACT",fi2,.5),.35))); c=q.ramp(k,[(.02,(.022,.009,.006)),(.18,(.085,.036,.018)),(.38,(.21,.100,.046)),(.66,(.44,.26,.13))]); c=q.mix(q.mr(cav,.45,.0,0.,.9,smooth=True),c,(.016,.006,.005)); wet=q.prop("wet")
    h=q.f("ADD",q.f("MULTIPLY",fib,.7),q.f("MULTIPLY",fi2,.45)); q.fin(fog(q,q.bsdf(col=c,rough=q.mix(wet,q.mix(fib,(.62,)*3,(.40,)*3),(.22,)*3),nrm=q.bump(h,.8,.10,n1),spec=.4))); return q.m
P("wet",0); TWM=towmat("Wood_Tower2")
def tower_part(nm,a0,a1,z0,z1,na,nz,pw=1.):
    A,Z=np.meshgrid(np.linspace(a0,a1,na),z0+(z1-z0)*np.linspace(0,1,nz)**pw); v=tower_p(A,Z); u=A*19.; w=u+.16*np.sin(.31*Z+1.)+.08*np.sin(.83*Z+2*u); o=nmesh(nm,v.reshape(-1,3),grid_faces(nz,na),TWM,"03_Cells"); setuv(o.data,np.stack([u,Z],-1).reshape(-1,2)); attrf(o.data,"cav",(np.abs(np.sin(w*1.25))**.55*(.4+.6*np.abs(np.sin(w*3.1+.7*np.sin(.2*Z)))**.6)).ravel()); return o
TNEAR=tower_part("TOWER_near",pi-.62,pi+.62,-4,34,1100,900); TFAR=tower_part("TOWER_far",pi-.62,pi+.62,34,420,420,380,1.6); TBK=tower_part("TOWER_back",pi+.62,3*pi-.62,-6,420,420,300,1.6)
# ---- cells: membrane = clear jelly with a bright edge; inside: nucleus and grains are real objects
def jelly(nm,body=(.60,.60,.80),rimc=(.62,.80,1.),rs=.35,a0=.20,hero=False):
    """membrane: see-through in the middle, milky and bright towards the edge"""
    q=NT(nm); p=q.attr("rp","Vector"); n1=q.noise(p,5.,3); n2=q.noise(p,16.,2); nb=q.bump(q.f("ADD",n1,q.f("MULTIPLY",n2,.4)),.40,.05); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; q.put(lw.inputs["Normal"],nb); fc=lw.outputs[1]; e=q.f("POWER",fc,2.2); gr=q.mr(q.vor(p,15.),.26,.08); cl=q.mr(q.noise(p,3.,3),.42,.68)
    c=q.mix(cl,body,tuple(.45*x+.36 for x in body)); c=q.mix(q.f("MULTIPLY",e,.8),c,(.80,.80,.80)); df=q.bsdf(col=c,rough=.20,nrm=nb,spec=.75,ec=q.mix(e,q.mix(.5,body,rimc),rimc),es=q.f("ADD",.05,q.f("MULTIPLY",e,rs)))
    al=q.f("ADD",q.f("ADD",a0,q.f("MULTIPLY",cl,.10)),q.f("ADD",q.f("MULTIPLY",gr,.16),q.f("MULTIPLY",e,.78)),clamp=True); gs=q.n("ShaderNodeBsdfGlossy"); q.put(gs.inputs["Roughness"],.10); q.put(gs.inputs["Normal"],nb); fr=q.n("ShaderNodeFresnel"); q.put(fr.inputs["IOR"],1.30); q.put(fr.inputs["Normal"],nb)
    bf=q.n("ShaderNodeNewGeometry").outputs["Backfacing"]; sh=q.mixs(fr.outputs[0],df,gs.outputs[0]); al=q.f("MAXIMUM",al,q.f("MULTIPLY",fr.outputs[0],1.)); al=q.f("MULTIPLY",al,q.f("SUBTRACT",1.,q.f("MULTIPLY",bf,1.))); q.fin(q.mixs(al,q.transp(),fog(q,sh))); q.m.surface_render_method="DITHERED"; q.m.use_transparent_shadow=False; return q.m
JEL=jelly("Jelly",(.40,.28,.50),(.74,.74,1.),.26,.40); JELH=jelly("Jelly_hero",(.16,.46,.90),(.40,.82,1.),.80,.26,True)
def nucm(nm,c0,c1,es):
    q=NT(nm); p=q.tc("Object"); n=q.noise(p,5.,3); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.4; c=q.mix(q.mr(n,.35,.65),c0,c1); q.fin(fog(q,q.bsdf(col=c,rough=.35,spec=.4,nrm=q.bump(n,.5,.08),ec=c1,es=q.f("ADD",es*.5,q.f("MULTIPLY",q.mr(n,.4,.7),es))))); return q.m
NUC=nucm("Nucleus",(.12,.025,.30),(.28,.085,.52),.10); NUCH=nucm("Nucleus_hero",(.001,.035,.62),(.004,.16,1.),.42); q=NT("Grain_in"); q.fin(fog(q,q.bsdf(col=(.62,.50,.74),rough=.4,ec=(.6,.6,.9),es=.12))); GRN=q.m; q=NT("Grain_hero"); q.fin(fog(q,q.bsdf(col=(.60,.80,.95),rough=.3,ec=(.25,.65,1.),es=.35))); GRNH=q.m
def ico(n):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1.); v=np.array([x.co[:] for x in bm.verts]); f=np.array([[x.index for x in y.verts] for y in bm.faces]); bm.free(); return v,f
ICO={k:ico(k) for k in(1,2,3,4,5,6)}
def rotm(rg,n): q=rg.normal(0,1,(n,4)); q/=np.linalg.norm(q,axis=1)[:,None]; a,b,c,d=q.T; return np.stack([1-2*(c*c+d*d),2*(b*c-a*d),2*(b*d+a*c),2*(b*c+a*d),1-2*(b*b+d*d),2*(c*d-a*b),2*(b*d-a*c),2*(c*d+a*b),1-2*(b*b+c*c)],-1).reshape(n,3,3)
def crowd_mesh(nm,C,Rr,lod,seed=0,t=0.,wood_=True,mat=None,press=1.,extra=None):
    """cells with centres C and radii Rr as one mesh each vertex of which stops at its neighbours and at the wood. Returns centres' free radius"""
    bv_,bf=ICO[lod]; n=len(C); m=len(bv_); rg=np.random.default_rng(seed); RT=rotm(rg,n); V_=np.zeros((n,m,3)); rp=np.zeros((n,m,3)); allC=C if extra is None else np.vstack([C,extra[0]]); allR=Rr if extra is None else np.concatenate([Rr,extra[1]])
    for i in range(n):
        s=i*3.7+seed; nd=bv_; d=.09*ns(nd,1.6,s+t*.04)+.06*ns(nd,3.4,s*2-t*.05)+.035*np.abs(ns(nd,7.5,s+t*.05)); tt=Rr[i]*(1+d*1.2); dl=allC-C[i]; ds=np.linalg.norm(dl,axis=1); nb=np.where((ds>1e-4)&(ds<(Rr[i]+allR)*1.12))[0]
        for j in nb: u=dl[j]/ds[j]; cs=nd@u; pl=ds[j]*(.5+.5*(Rr[i]-allR[j])/(Rr[i]+allR[j])) if allR[j]<9 else ds[j]-allR[j]; lim=np.where(cs>.05,(pl-.012)/np.maximum(cs,.05),9.); tt=smin(tt,lim,.10*Rr[i])
        v=C[i]+nd*tt[:,None]
        if wood_:
            for _ in range(3): dw=wood_d(v); bad=np.maximum(.015-dw,0); rad=v*np.array([1,1.2,0]); rad/=np.linalg.norm(rad,axis=1)[:,None]+1e-9; v=v+rad*bad[:,None]
        V_[i]=v; rp[i]=(nd@RT[i])*.5+i*1.3
    f=(bf[None]+np.arange(n)[:,None,None]*m).reshape(-1,3); o=remesh_obj(nm,V_.reshape(-1,3),f,mat or JEL,"03_Cells"); attrf(o.data,"rp",rp.reshape(-1,3),"FLOAT_VECTOR"); return RT
def nuclei(nm,C,Rr,RT,mat,lod=3,k=1.):
    v0,f0=ICO[lod]; lo=np.array([(-.30,.12,.10),(.02,-.16,-.04),(.30,.10,.02)])*1.05; F_=[];vs=[]
    P_=v0*1.; d=None; 
    for c_,r_ in zip(lo,(.27,.29,.26)):                         # push a ball onto the union of three beads
        b=(P_*c_).sum(1); t=b+np.sqrt(np.maximum(b*b-(c_@c_)+r_*r_,0)); t=np.where(b*b-(c_@c_)+r_*r_>0,t,.0); d=t if d is None else smax(d,t,.10)
    shp=P_*np.maximum(d,.12)[:,None]*k; n=len(C); vs=(np.einsum("nij,mj->nmi",RT,shp)*Rr[:,None,None]+C[:,None]).reshape(-1,3); f=(f0[None]+np.arange(n)[:,None,None]*len(v0)).reshape(-1,3); return remesh_obj(nm,vs,f,mat,"03_Cells")
def grains(nm,C,Rr,num,mat,seed=1,lo=.45,hi=.82,sz=.030):
    rg=np.random.default_rng(seed); v0,f0=ICO[2]; n=len(C)*num; d=rg.normal(0,1,(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; c=np.repeat(C,num,0)+d*(np.repeat(Rr,num)*rg.uniform(lo,hi,n))[:,None]; s=np.repeat(Rr,num)*sz*rg.uniform(.6,1.4,n); vs=(c[:,None]+v0[None]*s[:,None,None]).reshape(-1,3); f=(f0[None]+np.arange(n)[:,None,None]*len(v0)).reshape(-1,3); return remesh_obj(nm,vs,f,mat,"03_Cells")
# ---- flesh behind: wet pink strands at every depth
q=NT("Strand"); u=q.attr("cuv","Vector"); st=q.noise(q.mp(u,sc=(6.,.35,1)),1.,4); n1=q.noise(u,.3,2); c=q.mix(q.mr(st,.35,.65),(.44,.035,.035),(.78,.27,.22)); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; q.fin(fog(q,q.bsdf(col=c,rough=.30,spec=.5,nrm=q.bump(st,.7,.2),ec=(1.,.16,.10),es=q.f("MULTIPLY",q.f("POWER",lw.outputs[1],2.),.35)))); STR=q.m
def strand(nm,P_,rad,n=20):
    P_=np.array(P_,float); d=np.gradient(P_,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross(d,[.13,.31,.94]); u/=np.linalg.norm(u,axis=1)[:,None]; w_=np.cross(d,u); a=np.linspace(0,2*pi,n,endpoint=False); rad=np.broadcast_to(rad,(len(P_),)); s=np.linspace(0,1,len(P_)); rr=rad[:,None]*(1+.12*np.cos(3*a+s[:,None]*6)+.07*np.cos(7*a+s[:,None]*11)); vs=(P_[:,None]+rr[...,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w_[:,None])).reshape(-1,3); o=nmesh(nm,vs,grid_faces(len(P_),n,True),STR,"03_Cells"); L_=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]); attrf(o.data,"cuv",np.stack([np.broadcast_to(np.abs(a-pi)[None],(len(P_),n)),np.broadcast_to(L_[:,None],(len(P_),n)),np.zeros((len(P_),n))],-1).reshape(-1,3),"FLOAT_VECTOR"); return o
print("SET C2 ok")
