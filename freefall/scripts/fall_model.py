"""Free-fall model: standard atmosphere, quadratic drag, pose changes mid-fall."""
import math
def rho(h):
    T=288.15-0.0065*h; p=101325*(T/288.15)**5.2559
    return p/(287.05*T)
def run(h0ft, pose, dt=.005):
    """pose(t)-> sea-level terminal speed in mph. Returns rows t,h_ft,mph"""
    h=h0ft*.3048; v=0; t=0; out=[]
    while h>0:
        vt=pose(t)/2.23694
        v+=(9.80665-9.80665*rho(h)/1.225*(v/vt)**2)*dt; h-=v*dt; t+=dt
        out.append((t,h/.3048,v*2.23694))
    return out
def at(r,s): return min(r,key=lambda x:abs(x[0]-s))
if __name__=="__main__":
    H=22000
    for up in (160,170,180):
        a=run(H,lambda t:up); pk=max(a,key=lambda x:x[2])
        print('upright',up,'total %.1f impact %.0f peak %.0f at t=%.0f h=%.0f'%(a[-1][0],a[-1][2],pk[2],pk[0],pk[1]), 'v@20=%.0f'%at(a,20)[2])
        for ts in (25,30,35,40):
            b=run(H,lambda t:up if t<ts else 120)
            print('  spread at',ts,'h=%.0f'%at(b,ts)[1],'total %.1f (+%.1f) impact %.0f energy ratio %.2f'%(b[-1][0],b[-1][0]-a[-1][0],b[-1][2],(b[-1][2]/a[-1][2])**2),'v 5s later %.0f'%at(b,ts+5)[2])
    for f in (1500,2000,2200,22000): print(f,'spread impact %.1f'%run(f,lambda t:120)[-1][2])
    for d in (.1,.3,1,3): print('stop in',d,'m: %.0f g'%((120/2.23694)**2/2/d/9.80665))
