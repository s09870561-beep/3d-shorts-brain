# analytic ground height near the target (shared by the mesh builder and the foot placement)
import numpy as np,math
_s=np.sin
def G(X,Y):
    X=np.asarray(X,float);Y=np.asarray(Y,float)
    warp=.55*_s(X*.83+1.1*_s(Y*.47))+.30*_s(X*1.9-Y*.9+2)+.16*_s(X*3.7+Y*2.2+1.3*_s(Y*1.7)); ph=2*math.pi*(Y+.18*X+warp*.42)/.30; rp=(.5+.5*_s(ph+.55*_s(ph)))**1.25
    amp=np.clip((.5+.5*_s(X*.52+1.7*_s(Y*.39+.6)))*1.35-.12,0,1)*.017; edge=np.clip(np.minimum.reduce([X+21,13-X,Y+9,11-Y])/2.5,0,1)
    calm=np.clip((np.hypot(X,Y-.4)-.55)/.9,0,1); calm=.35+.65*calm*calm*(3-2*calm)          # trampled, calmer sand where the soldier stands
    return (rp*amp*calm+.018*_s(X*1.1+.7)*_s(Y*.9+1.9)+.022)*edge-.012*(1-edge)
# foot plan, soldier space (x forward, y left) -> world (-y, x); ankle positions, yaw in degrees
FOOT={"L0":(.03,.125,8),"R0":(-.05,-.125,-13),"L1":(.82,.115,6)}
def sole_mask(X,Y,key,grow=0.0):
    """signed distance-ish field of a boot outline in world XY (negative inside)"""
    ax,ay,yaw=FOOT[key]; a=math.radians(yaw); wx,wy=-ay,ax; dx,dy=X-wx,Y-wy; f=(math.cos(a),math.sin(a)); fw=(-f[1],f[0]); u=dx*fw[0]+dy*fw[1]; v=dx*fw[1]*-1+dy*fw[0]
    u=u-.058; hw=.046+.010*np.clip(u/.12,-1,1); return np.maximum(np.abs(v)-hw,np.abs(u)-.150)-grow if False else np.hypot(np.maximum(np.abs(u)-.105,0),np.maximum(np.abs(v)-hw+.045,0))-.045-grow
