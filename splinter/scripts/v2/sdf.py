# small distance-field toolkit: shapes are numpy functions, surface_nets() turns them into smooth meshes
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sd_sph(p,c,r): return np.sqrt(((p-np.asarray(c,np.float32))**2).sum(-1))-r
def sd_ell(p,c,r): r=np.asarray(r,np.float32); q=(p-np.asarray(c,np.float32)); k0=np.sqrt(((q/r)**2).sum(-1)); k1=np.sqrt(((q/r**2)**2).sum(-1)); return k0*(k0-1)/np.maximum(k1,1e-6)
def sd_cap(p,a,b,ra,rb=None):
    a,b=np.asarray(a,np.float32),np.asarray(b,np.float32); rb=ra if rb is None else rb; d=b-a; t=np.clip(((p-a)@d)/(d@d+1e-9),0,1); return np.sqrt(((p-a-t[...,None]*d)**2).sum(-1))-(ra+(rb-ra)*t)
def grid3(lo,hi,h):
    ax=[np.arange(l,u+h,h,dtype=np.float32) for l,u in zip(lo,hi)]; return np.stack(np.meshgrid(*ax,indexing="ij"),-1)
def surface_nets(F,lo,h):
    """F: (nx,ny,nz) distances, negative inside -> vertices, quads"""
    S=F<0; nx,ny,nz=F.shape; c=np.zeros((nx-1,ny-1,nz-1),np.int8); crn=[(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]
    for i,j,k in crn: c+=S[i:nx-1+i,j:ny-1+j,k:nz-1+k]
    act=np.argwhere((c>0)&(c<8)); idx=-np.ones(c.shape,np.int32); idx[tuple(act.T)]=np.arange(len(act)); acc=np.zeros((len(act),3)); cnt=np.zeros(len(act))
    for a in crn:
        for ax in range(3):
            if a[ax]: continue
            b=list(a); b[ax]=1; fa=F[tuple((act+a).T)]; fb=F[tuple((act+b).T)]; m=(fa<0)!=(fb<0); t=np.where(m,fa/np.where(m,fa-fb,1),0); p=np.broadcast_to(np.array(a,float),(len(act),3)).copy(); p[:,ax]=t; acc+=p*m[:,None]; cnt+=m
    v=(act+acc/cnt[:,None])*h+np.asarray(lo); Q_=[]
    for ax in range(3):
        o=[k for k in range(3) if k!=ax]; a0=S; sl0=[slice(None)]*3; sl1=[slice(None)]*3; sl0[ax]=slice(0,-1); sl1[ax]=slice(1,None); ch=S[tuple(sl0)]!=S[tuple(sl1)]; e=np.argwhere(ch); e=e[(e[:,o[0]]>0)&(e[:,o[1]]>0)&(e[:,o[0]]<F.shape[o[0]]-1)&(e[:,o[1]]<F.shape[o[1]]-1)]; ins=S[tuple(e.T)]
        def at(d0,d1): q=e.copy(); q[:,o[0]]-=d0; q[:,o[1]]-=d1; return idx[tuple(q.T)]
        q=np.stack([at(0,0),at(1,0),at(1,1),at(0,1)],-1); fl=ins if ax!=1 else ~ins; q[~fl]=q[~fl][:,::-1]; Q_.append(q)
    return v,np.vstack(Q_)
def relax(v,f,it=3,lam=.5):
    e=np.vstack([f[:,[i,(i+1)%f.shape[1]]] for i in range(f.shape[1])]); n=len(v); dg_=np.maximum(1,np.bincount(e[:,0],minlength=n)+np.bincount(e[:,1],minlength=n))[:,None]
    for _ in range(it):
        for l in(lam,-lam*1.04): s=np.zeros_like(v); np.add.at(s,e[:,0],v[e[:,1]]); np.add.at(s,e[:,1],v[e[:,0]]); v=v+l*(s/dg_-v)
    return v
def remesh_obj(nm,v,f,mat,c):
    """replaces the mesh of object nm (or makes it)"""
    o=D.objects.get(nm); t=nmesh(nm+"_t",v,f,mat,c); m=t.data; D.objects.remove(t)
    if o: old=o.data; o.data=m; D.meshes.remove(old); return o
    return link(D.objects.new(nm,m),c)
print("SDF ok")
