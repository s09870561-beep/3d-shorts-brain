# fluid of set B as a distance field: level cream inside the pocket, a low wide mound that wells up around the wood and sags over the cut edge
def wallmesh(S_,k=.955):
    c=np.array(S_["c"]); R_=S_["R"]; u,v=np.meshgrid(np.linspace(0,2*pi,200,endpoint=False),np.linspace(0,pi/2,70)); lb=lobf(np.stack([np.cos(u),0*u,np.sin(u)],-1)); rr=R_*lb*(1.035+(k-1.035)*np.sin(np.minimum(v*3,pi/2))); x=rr*np.cos(v)*np.cos(u); z=rr*np.cos(v)*np.sin(u)*KZ; y=R_*k*np.sin(v)-.015; return remesh_obj("POCKET",(c+np.stack([x,y,z],-1)).reshape(-1,3),grid_faces(70,200,True),WALLM,"02_Finger_Cutaway")
def skinmap(S_,ax,ay):
    """height of the swollen skin (closed) on a grid; in front of the cut the edge is carried on"""
    v=deform(RB,dict(S_,gap=0),sb); t=BVHTree.FromPolygons([tuple(p) for p in v],[tuple(p.vertices) for p in BACK.data.polygons]); H=np.zeros((len(ax),len(ay)))
    for j,y in enumerate(ay):
        for i,x in enumerate(ax): h=t.ray_cast(V((x,max(y,.02),30)),V((0,0,-1)))[0]; H[i,j]=h.z if h else -9.
    return H
def pus_mesh(S_,spt,spd,mound=.5,wide=.9,trick=(),drops=(),h=.05,f=0,level=.28):
    c=np.array(S_["c"]); R_=S_["R"]; top=c[2]+R_*KZ; lo=np.array([-R_-.35,-.95,c[2]-R_*KZ-.2]); hi=np.array([R_+.35,R_+.1,top+2.2]); G=grid3(lo,hi,h); X_,Y_,Z_=G[...,0],G[...,1],G[...,2]; q=G-c; pn=G.reshape(-1,3); lump=(.11*ns(pn,1.15,f*.02)+.045*ns(pn,3.6,2.+f*.03)).reshape(X_.shape)
    lb=lobf(q/np.array([1,1,KZ],np.float32)); ell=sd_ell(q/lb[...,None],(0,0,0),(R_*.985,R_*.93,R_*KZ*.985)); rr=np.sqrt((q[...,0]/R_)**2+(q[...,2]/(R_*KZ))**2)/lb; d=smax(ell,(level-.10*np.clip(1-rr**2,0,1))-Y_-1.1*lump,.07)
    g0=np.random.default_rng(6)                                     # soft dead cells showing at the level surface
    for i in range(80): a=g0.uniform(0,2*pi); r_=R_*.90*g0.random()**.5; p_=c+np.array([r_*cos(a),0,r_*sin(a)*KZ]); s_=g0.uniform(.06,.20); p_[1]=level-.02; d=smin(d,sd_ell(G,p_,(s_,s_*.7,s_)),.05)
    if mound>0:
        ax=lo[0]+h*np.arange(G.shape[0]); ay=lo[1]+h*np.arange(G.shape[1]); st=3; H=skinmap(S_,ax[::st],ay[::st]); H=np.stack([np.interp(ay,ay[::st],r_) for r_ in H]); H=np.stack([np.interp(ax,ax[::st],H[:,j]) for j in range(H.shape[1])],1); XY=np.stack([X_[...,0],Y_[...,0]],-1); dz=(Z_-H[...,None])*.85
        s2=np.sqrt(((XY[...,0]+.06)/wide)**2+((XY[...,1]-.10)/(wide*.80))**2); an=np.arctan2(XY[...,1],XY[...,0]); s2=(s2*(1+.10*np.sin(3*an+1.)+.07*np.sin(5*an+2.))-1)*wide*.8
        for pts,w_ in trick:
            for a,b in zip(pts,pts[1:]): a,b=np.array(a),np.array(b); u=b-a; t=np.clip(((XY-a)@u)/(u@u),0,1); s2=smin(s2,np.sqrt(((XY-a-t[...,None]*u)**2).sum(-1))-w_,.16)
            s2=smin(s2,np.sqrt(((XY-np.array(pts[-1]))**2).sum(-1))-w_*1.45,.14)
        th=mound*np.clip(-s2/(wide*.62),0,1)**.55; fm=smax(s2[...,None],dz-th[...,None]-.6*lump,.09); fm=smax(fm,-dz-.16,.06); fm=smax(fm,-(Y_+.26),.16); ov=sd_ell(G,(-.16,-.14,top-.04),(wide*.50,.20,.30)); ov=smin(ov,sd_cap(G,(-.42,-.17,top-.1),(-.46,-.17,top-.62),.11,.15),.14); fm=smin(fm,ov,.20); g=S_["gap"]; sl=smax(np.abs(X_)-g*.95,np.maximum(Z_-top-.35,(top-.8)-Z_),.35); sl=smax(sl,smax(level-.14-Y_,Y_-.8,.1),.1); d=smin(smin(d,sl,.12),fm,.14)
    sd=sd_cap(G,np.array(spt)+np.array(spd)*.5,np.array(spt)+np.array(spd)*(SPL_L-.1),.14,.33); d=smax(smin(d,sd+.035,.20),-(sd-.005),.04)
    v,fa=surface_nets(d,lo,h); return remesh_obj("PUS2",relax(v,fa,4),fa,PUS2,"02_Finger_Cutaway")
def pus_drops(drops):
    """flying drops: smooth, stretched along their flight"""
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.); v0=np.array([x.co[:] for x in bm.verts]); f0=np.array([[x.index for x in y.verts] for y in bm.faces]); bm.free(); vs=[];fs=[]
    for i,(p_,r_,e_2) in enumerate(drops):
        e_2=np.array(e_2); L_=np.linalg.norm(e_2); u=e_2/(L_+1e-9); ax=v0@u; tail=np.clip(ax,0,1); v=v0*(1+.10*ns(v0,1.4,i*3.)[:,None]); v=v-np.outer(v@u,u)*0; w=(v-np.outer(v@u,u))*(1-.55*tail**1.5)[:,None]+np.outer(v@u,u)*(1+(L_/r_*.9)*tail)[:,None]; vs.append(np.array(p_)+w*r_); fs.append(f0+i*len(v0))
    return remesh_obj("PUS_drops",np.vstack(vs),np.vstack(fs),PUS2,"02_Finger_Cutaway")
print("PUS2 ok")
