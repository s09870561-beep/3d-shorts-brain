# Order-of-magnitude check of script claims only (G1 drag, .50-cal class bullet, warm air).
import numpy as np
M=[0,.5,.7,.8,.9,.95,1,1.05,1.1,1.2,1.4,1.6,1.8,2,2.2,2.5,3]
C=[.263,.203,.217,.255,.342,.408,.481,.543,.588,.639,.662,.647,.621,.593,.569,.540,.513]
c=348.; R=3540.
def fly(bc,rho,v0=823.,dt=.002):
    k=rho*np.pi/8/(bc*703.07)           # bc lb/in2 -> kg/m2
    def run(th):
        x=y=t=0.;vx=v0*np.cos(th);vy=v0*np.sin(th);v1=None
        while x<R:
            v=np.hypot(vx,vy);d=k*np.interp(v/c,M,C)*v
            vx-=d*vx*dt;vy-=(d*vy+9.81)*dt;x+=vx*dt;y+=vy*dt;t+=dt
            if v1 is None and t>=1:v1=v
        return y,t,np.hypot(vx,vy),v1
    a,b=.02,.3
    for _ in range(40):
        m=(a+b)/2
        if run(m)[0]<0:a=m
        else:b=m
    y,t,v,v1=run(m);return t,R*np.tan(m),v,v1
for bc,rho in((1.05,1.15),(1.05,1.05),(1.15,1.10)):
    t,drop,v,v1=fly(bc,rho)
    print(f"BC{bc} rho{rho}: flight {t:.1f}s  drop {drop:.0f}m  v@1s {v1:.0f} (M{v1/c:.2f})  v_end {v:.0f} (M{v/c:.2f})  drift@3.5m/s {3.5*(t-R/823):.0f}m  coriolis@35N {7.292e-5*np.sin(np.radians(35))*R*t:.1f}m  sound {R/c:.1f}s")
print("--- sweep: weaker bullets / denser air until flight ~10 s")
for bc in(1.05,.95,.85,.80,.75,.70,.65):
    for rho in(1.10,1.20):
        t,drop,v,v1=fly(bc,rho)
        print(f"BC{bc} rho{rho}: flight {t:.1f}s drop {drop:.0f}m v_end M{v/c:.2f} drift@3.5m/s {3.5*(t-R/823):.0f}m  @5m/s {5*(t-R/823):.0f}m coriolis {7.292e-5*np.sin(np.radians(35))*R*t:.1f}m")
