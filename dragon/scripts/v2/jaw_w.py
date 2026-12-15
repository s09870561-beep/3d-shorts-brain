# jaw weights for WY_head: harmonic blend on the welded mesh, seeded on skull / jaw / palate / tongue+floor
import numpy as np, bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V_
hd=W_["WY_head"]; M=hd.matrix_world
P0=np.array([M@v.co for v in hd.data.vertices]); key=np.round(P0/2e-4).astype(int)
_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); Q=P0[first]; n=len(Q)
E_=np.array([e.vertices[:] for e in hd.data.edges]); E_=inv[E_]; E_=E_[E_[:,0]!=E_[:,1]]; E_=np.unique(np.sort(E_,1),axis=0)
F_=[[int(inv[i]) for i in p.vertices] for p in hd.data.polygons]
bvh=BVHTree.FromPolygons([V_(q) for q in Q],F_)
H=np.array((0,-1.05,5.60)); a=np.array((0,-.4,-.7)); a/=np.linalg.norm(a); LIP=np.array([(-1.10,5.66),(-1.19,5.475),(-1.215,5.43),(-1.27,5.32),(-1.33,5.2),(-1.39,5.075),(-1.44,4.975),(-1.60,4.80)])
def side(p):  # signed distance to the lip line in profile, + = jaw side
    best=1e9;s=0
    for A,B in zip(LIP[:-1],LIP[1:]):
        d=B-A;t=np.clip(np.dot(p-A,d)/np.dot(d,d),0,1);r=p-(A+d*t);L=np.hypot(*r)
        if L<best: best=L;s=np.sign(-(d[0]*r[1]-d[1]*r[0]))*-1
    return best*s
sd=np.array([side(q[1:]) for q in Q]); print("side check: chin",side(np.array((-1.2,5.0))),"skull",side(np.array((-1.5,5.3))))
t=(Q-np.array((0,-1.15,5.6)))@a
rng=np.random.default_rng(1); D=rng.normal(size=(64,3)); D/=np.linalg.norm(D,axis=1)[:,None]
op=np.zeros(n)
for i,q in enumerate(Q):
    c=0
    for d in D:
        o=V_(q+d*.004); c+=bvh.ray_cast(o,V_(d),3.)[0] is None
    op[i]=c/64
near=(Q[:,1]<-.6)
# interior seeds from the midline trace
TP=np.array([(-1.44,5.04),(-1.43,5.11),(-1.40,5.18),(-1.36,5.26),(-1.33,5.30),(-1.30,5.34),(-1.25,5.39),(-1.20,5.42)])
TL=np.array([(-1.25,5.45),(-1.27,5.38),(-1.27,5.29),(-1.26,5.19),(-1.27,5.12),(-1.29,5.04),(-1.32,5.00),(-1.24,5.08),(-1.22,5.14),(-1.22,5.24),(-1.23,5.34),(-1.21,5.32),(-1.23,5.26),(-1.27,5.19),(-1.30,5.12),(-1.34,5.04),(-1.39,5.01)])
TH=np.array([(-1.07,5.60),(-1.05,5.62)])
mid=abs(Q[:,0])<.02
def seeds(T,r=.02): return np.array([mid[i] and op[i]<.12 and np.min(np.hypot(*(T-Q[i,1:]).T))<r for i in range(n)])
val=np.full(n,np.nan)
out=op>.22
val[out&(sd<-.012)]=0; val[out&(sd>.012)&(t>.18)]=1; val[(t<-.22)|~near]=0; val[out&(sd>.012)&(t<-.20)]=0
def comps(tc):
    ok=t>tc; par=np.arange(n)
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for x,y in E_:
        if ok[x] and ok[y]: par[f(x)]=f(y)
    r=np.array([f(i) if ok[i] else -1 for i in range(n)]); return r
sk=np.argmin(np.linalg.norm(Q-np.array((0,-1.57,5.06)),axis=1)); ch=np.argmin(np.linalg.norm(Q-np.array((0,-1.34,4.80)),axis=1)); tg=np.argmin(np.linalg.norm(Q-np.array((0,-1.32,5.00)),axis=1))
TC=None
for tc in np.arange(.10,.5,.01):
    r=comps(tc)
    if r[sk]!=r[ch] and r[sk]!=r[tg]: TC=tc; break
u,c=np.unique(r[r>=0],return_counts=True); print("lips part at t=",TC,"pieces",sorted(c)[::-1][:8])
lab=np.full(n,-1); lab[r==r[sk]]=0; lab[r==r[ch]]=1; lab[r==r[tg]]=1
for x in u:    # small loose bits (spike caps, nostril plugs) follow whichever piece they sit nearest
    m=r==x
    if lab[m][0]<0: d=np.linalg.norm(Q[:,None][lab>=0]-Q[m].mean(0),axis=2).ravel(); lab[m]=lab[lab>=0][d.argmin()]
val[:]=np.nan; val[lab>=0]=lab[lab>=0]; val[(t<-.22)|~near]=0; val[(lab<0)&out&(sd<-.02)]=0
h_=seeds(TH); val[h_]=0
print("free",np.isnan(val).sum())
L=1/np.maximum(np.linalg.norm(Q[E_[:,0]]-Q[E_[:,1]],axis=1),1e-4)
A=np.zeros((n,n)); A[E_[:,0],E_[:,1]]=L; A[E_[:,1],E_[:,0]]=L
fr=np.isnan(val); w=val.copy(); Lp=np.diag(A.sum(1)+1e-9)-A
w[fr]=np.linalg.solve(Lp[np.ix_(fr,fr)],-Lp[np.ix_(fr,~fr)]@val[~fr]); del A,Lp
w=np.nan_to_num(w); w=np.clip(w,0,1)
W1=w[inv]; np.save("jaw_w.npy",W1); np.save("jaw_open.npy",op[inv]); print("w hist",np.histogram(W1,5)[0])
# mouth lining mask (tongue, palate, floor, throat) and the two gum rims for teeth
nn=np.array((0,a[2],-a[1])); nv=(Q-np.array((0,-1.15,5.6)))@nn
mo=((op<.10)&(t>-.12)&(abs(Q[:,0])<.21)&(nv>-.20)&(nv<.06)&near).astype(float)
if tg>=0: mo[r==r[tg]]=1
for _ in range(2):
    s_=np.zeros(n);c_=np.zeros(n); np.add.at(s_,E_[:,0],mo[E_[:,1]]);np.add.at(s_,E_[:,1],mo[E_[:,0]]);np.add.at(c_,E_.ravel(),1); mo=.5*mo+.5*s_/np.maximum(c_,1)
MO=mo[inv]
def rim(lb,sg):
    """lip edge of one jaw as (x,t,n) sorted round the mouth, from left corner to right corner"""
    m=np.where((r==r[ch if lb else sk])&(t>.25))[0]; th=np.degrees(np.arctan2(Q[m,0],t[m]-.28)); R_=[]
    for k in np.arange(-100,101,5.):
        q_=m[abs(th-k)<5]; q_=q_[np.abs(Q[q_,0])<.21]
        if not len(q_): continue
        rad=np.hypot(Q[q_,0],t[q_]-.28); g=q_[rad>rad.max()*.72]; b=g[np.argmax(sg*nv[g])]; R_.append((Q[b,0],t[b],nv[b]))
    return np.array(R_)
RL,RU=rim(1,1),rim(0,-1)
