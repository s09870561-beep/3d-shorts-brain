"""The sea, as a pure function of (x, y, t). x = along the shore (right when facing the sea), y = out to sea, z up, shoreline near y=0, rip channel at x=0.
Waves travel towards the beach and break only over the sandbars, never in the channel. Foam stays where a crest left it and fades with age."""
import numpy as np
TEX="D:/3d shorts/assets/ripcurrent/tex/";T=6.5;G=9.81;RIP=1.52;BOOST=[1.]  # wave period s; rip speed 5 ft/s
ss=lambda a,b,v:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1))
TILES={}
def tile(n):
    if n not in TILES:
        try:
            import bpy;im=bpy.data.images.load(TEX+n+".png",check_existing=True);im.colorspace_settings.name="Non-Color";w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)[:,:,0]
        except ImportError:
            from PIL import Image;a=(np.array(Image.open(TEX+n+".png")).astype(np.float32)/65535)[::-1]
        TILES[n]=a
    return TILES[n]
def samp(n,u,v):
    a=tile(n);h,w=a.shape;u=u*w;v=v*h;i=np.floor(u).astype(np.int64);j=np.floor(v).astype(np.int64);fu=(u-i).astype(np.float32);fv=(v-j).astype(np.float32);i%=w;j%=h;i2=(i+1)%w;j2=(j+1)%h
    return (a[j,i]*(1-fu)+a[j,i2]*fu)*(1-fv)+(a[j2,i]*(1-fu)+a[j2,i2]*fu)*fv
def gap(x,y):
    "1 in the rip channel, 0 over the bars"
    c=1.6*np.sin(y/19.);w=6.4+5.2*ss(12,42,y)+.8*np.sin(y/13.+1)+4*ss(70,110,y);return np.exp(-(np.abs(x-c)/w)**5)
def bar_y(x):return 50+5*np.sin(x/31.+.6)+3*np.sin(x/13.7)-9*np.exp(-((np.abs(x)-17)/9)**2)
def bed(x,y):
    "height of the sand"
    d=np.where(y<32,.052*np.maximum(y,0),1.66+.017*(np.maximum(y,32)-32));d=np.minimum(d,7.5);g=gap(x,y)*ss(6,24,y)
    d=d-1.15*np.exp(-((y-bar_y(x))/(11.5))**2)*(1-g)+.75*g*(1-ss(75,120,y))
    land=np.where(y<0,np.minimum(-y*.062,1.5+.004*np.maximum(-y-24,0)),0);return land-d
_Y=np.linspace(-40,1500,15401);_D=np.where(_Y<32,np.maximum(.052*_Y,.16),1.66+.017*(_Y-32))-.85*np.exp(-((_Y-50)/12)**2);_TAU=np.cumsum(.1/np.sqrt(G*np.clip(_D,.22,8)))
tau=lambda y:np.interp(y,_Y,_TAU-np.interp(0,_Y,_TAU))
def breaking(x,y):
    g=gap(x,y);b=bar_y(x);o=ss(b+17,b+6,y)*(.30+.70*ss(b-28,b-4,y))*ss(3,11,y)*(1-g)
    return np.clip(o,0,1),ss(9,4,y)*ss(-6,0,y)*(.62-.50*g)
def crest(m,x):
    "strength of crest number m along the shore, 0.35 to 1"
    h=lambda a:np.sin(m*a)*43758.5453%1;return np.clip(.72+.26*np.sin(x/27.+h(12.9898)*6.28)+.2*np.sin(x/11.3+h(78.233)*6.28)+.22*(h(37.7)-.5),.25,1.1)
def sea(x,y,t,chop=True):
    """returns z, foam (0-1 solid white), lace age field (0 fresh .. 1 gone), break strength, bed height"""
    zb=bed(x,y);g=gap(x,y);jit=.55*np.sin(x/24.+t*.03)+.28*np.sin(x/9.1+1.3)+.10*np.sin(x/3.7+.4)+.5*g
    u=(t+tau(y)+jit)/T;m=np.round(u);dl=(u-m)*T;n=np.floor(u);age=(u-n)*T
    B,S=breaking(x,y);A=crest(m,x);An=crest(n,x);Ap=crest(n-1,x)
    b=bar_y(x);bo=1+(BOOST[0]-1)*ss(24,12,y)*(1-g);amp=.34+.72*ss(b+45,b+8,y);amp=amp*(1-.55*ss(b-2,b-24,y))*(1-.45*g);amp=amp*(.28+.72*ss(1,15,y))+.10*ss(9,3,y)*ss(-8,1,y);amp=amp*bo
    front=.42+.75*(1-np.clip(B+S,0,1));back=1.15;h=1/np.cosh(np.clip(np.where(dl<0,-dl/front,dl/back),0,30)*1.5)**2
    z=amp*A*h*1.25-.10*amp+.05*np.sin(x/7.+y/5.-t*1.1)*ss(2,20,y)*.6
    BS=np.maximum(B,S*.8)
    q=dl+.10;roll=np.exp(-np.abs(q/np.where(q<0,.34,.62))**2.4)*BS*A                      # whitewater: from the toe of the face to just behind the crest
    bl=samp("billow",x/5.2+.1*np.sin(t*.9),(y+t*2.2)/5.2)-.45;b2=samp("billow",x/1.7+.3,(y+t*3.)/1.7)-.45
    z=z+np.clip(roll,0,1)**.7*(.10+.52*bl+.17*b2)*np.clip(.30+amp,0,1.1);lum=bl
    dy=-(.95*np.clip(BS,0,1)+.25*ss(b+24,b+8,y)*(1-g))*amp*A*np.exp(-np.abs((dl-.05)/.42)**2)*ss(3,14,y)         # the crest leans towards the beach
    if chop:z=z+((samp("chop",x/23.+t*.012,y/23.+t*.05)-.45)*.42+(samp("chop",y/9.-t*.04,x/9.+t*.02)-.45)*.15)*ss(-1,14,y)*(.85-.35*g*ss(70,40,y))
    solid=ss(.22,.55,roll+.45*lum*ss(.05,.3,roll))
    life=lambda a,s:np.clip(a/(1.2+8.5*np.clip(s,0,1)),0,1)           # fraction of its life this foam has used
    e=np.minimum(life(age,BS*An),life(age+T,np.clip(BS*Ap-.12,0,1)));e=np.where(BS*An>.06,e,1)
    return z,np.clip(solid,0,1),np.clip(e,0,1),BS,zb,dy
def rip_streaks(x,y,t):
    "loose foam dragged out to sea by the rip"
    return gap(x/1.15,y)*ss(8,24,y)*ss(118,70,y)

def spray(t,n=160000,seed=5):
    "droplets thrown up by the breaking crests: x,y,z,radius; pure function of t"
    r=np.random.default_rng(seed);x=r.uniform(-75,75,n);life=r.uniform(.35,.95,n);ph=r.random(n)*T;k=np.floor((t-ph)/T);tb=ph+k*T;a=t-tb      # each droplet is born once per wave period
    y0=r.uniform(6,66,n);tt=np.linspace(0,1,1)                               # find where the crest is at birth time, near y0
    yy=np.linspace(4,68,1300);u=(tb[:,None]*0);jit=.55*np.sin(x/24.+tb*.03)+.28*np.sin(x/9.1+1.3)+.10*np.sin(x/3.7+.4)+.5*gap(x,y0)
    U=(tb+tau(y0)+jit)/T;m=np.round(U);ty=m*T-tb-jit;y=np.interp(ty,_TAU-np.interp(0,_Y,_TAU),_Y);ok=(a<life)&(y>5)&(y<66)&(np.abs(y-y0)<9)
    x,y,a,tb,m,life,rr=[q[ok] for q in(x,y,a,tb,m,life,r.random(n)**3)];B,_=breaking(x,y);A=crest(m,x);ok=r.random(len(x))<B*A*1.1;x,y,a,tb,life,rr,B,A=[q[ok] for q in(x,y,a,tb,life,rr,B,A)]
    z0=sea(x,y,tb,False)[0];g=np.random.default_rng(seed+1);v=g.normal(size=(len(x),3));vz=1.1+np.abs(v[:,2])*1.0*A;vy=-2.6+v[:,1]*.9;vx=v[:,0]*.7
    return np.stack([x+vx*a,y+vy*a-.5,z0+.05+vz*a-4.9*a*a],1),(.004+.020*rr)*(1-.5*a/life)
