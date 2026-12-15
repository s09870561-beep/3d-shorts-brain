import numpy as np
from scipy.optimize import minimize
P=np.load("pts.npz")["LEG"]; P=P[(P[:,2]>.1)]
T={"med":(dict([(300,72),(500,118),(700,153),(900,170),(1100,197),(1300,217),(1400,217)]),dict([(500,520),(700,555),(900,550),(1100,510),(1300,480),(1400,470)])),
"close":(dict([(800,5),(1000,25),(1250,45),(1400,52)]),dict([(120,665),(500,725),(800,755),(950,755),(1150,720),(1300,680),(1410,665)])),
"wide":(dict([(480,270),(640,310),(880,335),(1060,370),(1150,370)]),dict([(520,510),(620,530),(740,552),(900,540),(1060,520),(1150,522)]))}
def proj(q,lens=60):
    d,y,z,yaw,pit,roll=q; c=np.array([.14,y,z]); a=np.radians(yaw); e=np.radians(pit); f=-np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]); p=c-f*d
    r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); ro=np.radians(roll); r,u=r*np.cos(ro)+u*np.sin(ro),u*np.cos(ro)-r*np.sin(ro)
    v=P-p; w=v@f; s=lens/36*1422; return 400+v@r/w*s, 711-v@u/w*s, p, c
def cost(q,t):
    x,y,_,_=proj(q); e=[]
    for k,side in ((0,x.min),(1,x.max)):
        for row,tx in t[k].items():
            m=abs(y-row)<5
            e.append(((x[m].min() if k==0 else x[m].max())-tx) if m.any() else 300)
    return np.mean(np.square(e))+.02*(q[3]**2+q[4]**2+q[5]**2)
for n,t in T.items():
    d0=dict(med=.72,close=.42,wide=1.35)[n]; best=None
    for yw in (-10,0,10):
        r=minimize(cost,[d0,-.02,.33,yw,0,0],args=(t,),method="Nelder-Mead",options=dict(maxiter=3000,xatol=1e-4,fatol=1e-3,initial_simplex=np.array([[d0,-.02,.33,yw,0,0]]+[[d0+.08*(i==0),-.02+.03*(i==1),.33+.04*(i==2),yw+6*(i==3),4*(i==4),3*(i==5)] for i in range(6)])))
        if best is None or r.fun<best.fun: best=r
    _,_,p,c=proj(best.x); print(n,"rms px/800",round(best.fun**.5,1),"q",best.x.round(3),"cam",p.round(4),"tgt",c.round(4))
