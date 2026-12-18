"""Bee stinger sound mix. Real CC0 recordings only, every cue locked to a frame of the animation. python beesting/audio/mix_beesting.py OUT.wav
Levels are dB re the voice's speech level; project taste (stitches v4/v5): effects sit well under the voice, hero hits about level with it."""
import math,sys,subprocess,numpy as np,json
from scipy.signal import butter,sosfiltfilt,resample_poly
from scipy.ndimage import uniform_filter1d,maximum_filter1d,minimum_filter1d
SR=48000;NF=1100;NS=int(round(NF/30*SR));D='assets/skintag/sfx/';D2=['assets/beesting/sfx/','assets/ingrown/sfx/'];OUT=sys.argv[1]
S=lambda f:int(round((f-1)/30*SR));C={}
def rd(p,ch=2):
    if p not in C: C[p]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    return C[p]
def flt(x,t,f): return sosfiltfilt(butter(2,f,t,fs=SR,output='sos'),x,axis=0)
rms=lambda x:np.sqrt(np.mean(np.square(x))+1e-15);db=lambda g:10**(g/20)
def ste(x,n=2400): return np.sqrt(uniform_filter1d(np.square(x).mean(1) if x.ndim>1 else np.square(x),n)+1e-15)
vo=rd('beesting/beesting_vo_LOCKED.wav')[:NS];vo=np.pad(vo,((0,NS-len(vo)),(0,0)));e=ste(vo,4800);act=e>e.max()*.06;VR=rms(vo[act]);act=uniform_filter1d(maximum_filter1d(act.astype(float),int(.12*SR)),int(.08*SR))
B={k:np.zeros((NS,2)) for k in('hero','fx','wh','amb')}
import os
P=lambda i:next(d for d in D2+[D] if os.path.exists(d+str(i)+'.mp3'))+str(i)+'.mp3'
def cue(i,f,g,a=0.,d=None,at='pk',bus='fx',sp=1.,lo=None,hi=None,fi=.004,fo=.08,pan=0.,sat=0.,env=None,wrap=False):
    """i=file id, f=frame, g=dB re voice, a/d=source window in s, at='pk' puts the loudest 10 ms on the frame, 'in' starts there"""
    x=rd(P(i));x=x[int(a*SR):int((a+d)*SR) if d else None].copy()
    if np.corrcoef(x[:,0],x[:,1])[0,1]<.6: x[:,1]=x[:,0]                    # keeps phones (mono) safe
    if sp!=1: x=resample_poly(x,100,int(round(100*sp)),axis=0)
    if hi: x=flt(x,'low',hi)
    x=flt(x,'high',lo or 45)
    if sat: k=np.max(abs(x))+1e-9;y=flt(np.tanh(x/k*8),'band',[140,1400]);x=x*.8+y*sat*k
    n=len(x);w=np.ones(n);q=min(n,int(fi*SR));w[:q]=np.linspace(0,1,q);q=min(n,int(fo*SR));w[-q:]*=np.linspace(1,0,q)**1.3;x*=w[:,None]
    if env: t=np.linspace(0,1,n);x*=db(np.interp(t,[p for p,_ in env],[v for _,v in env]))[:,None]
    ref=ste(flt(x,'high',140) if not (hi and hi<200) else x);x*=VR*db(g)/ref.max();x*=np.array([min(1,1-pan),min(1,1+pan)])
    s=S(f)-(int(np.argmax(uniform_filter1d(np.square(x).mean(1),480))) if at=='pk' else 0);b=B[bus]
    if s<0: x=x[-s:];s=0
    m=min(len(x),NS-s);b[s:s+m]+=x[:m]
def whoosh(f,g,sp=1.,deep=True,pan=0.,i=169867):
    cue(i,f,g,sp=sp,bus='wh',fi=.15,fo=.3,pan=pan)
    if deep: cue(877977,f,g-2,sp=sp*.9,hi=900,bus='wh',fi=.15,fo=.4)
HB=[(.05,.62),(1.15,.62),(1.95,.62)]
def beat(f,g,k=0,hi=1200): a,d=HB[k%3];cue(428874,f,g,a,d,bus='fx',sp=1.12,sat=1.1,hi=hi,fo=.12)

TK=[.02,.25,.48,.72,.95,1.18]
def tick(f,g,k=0,sp=1.): cue(142593,f,g,TK[k%6],.16,sp=sp,lo=500,fi=.002,fo=.05)
def squish(f,g,k=0,sp=1.): a,d=((3.3,.5),(21.0,.45),(12.0,.5))[k%3];cue(575333,f,g,a,d,at='in',sp=sp,fi=.03,fo=.15)
# ---- S01 sting, struggle, rip
whoosh(2,-12,1.5,False);cue(385966,5,-2.5,bus='hero',lo=70);cue(395373,5,-9,.15,.35,bus='hero');cue(754421,5,-3,0,1.2,at='in',hi=170,bus='hero',fo=.9);cue(846433,1,-11,.5,.45,at='in',bus='hero',fi=.01,fo=.12)
cue(134813,9,-9,.16,1.15,at='in',bus='hero',lo=150,fi=.06,fo=.05);cue(876909,16,-11,19.4,.85,at='in',sp=.95,fi=.1,fo=.04,env=[(0,-9),(1,0)]);tick(13,-8,2,.8)
cue(530919,41,-4,0,.6,at='in',bus='hero',fo=.3);cue(30931,42,-5,bus='hero');cue(355041,41,-6,23.0,.5,bus='hero',fo=.3);cue(754421,41,-3.5,0,1.6,at='in',hi=170,bus='hero',fo=1.2);whoosh(48,-10,1.2)
cue(846433,42,-9,.40,1.65,at='in',sp=1.06,bus='hero',lo=120,fi=.02,fo=.9,env=[(0,0),(.35,-4),(1,-17)]);cue(813088,80,-19,10,1.2,at='in',sp=1.1,lo=200,fi=.2,fo=.9,pan=.35)
# ---- the 20 second clock, one real tick a second, louder towards zero
for k in range(20): tick(77+30*k,-6.5+(0 if k<10 else .25*(k-9))+(1.0 if k>=15 else 0),0 if k%2 else 2)
for k in range(5): tick(77+30*(15+k)+15,-9.5,1)
cue(754422,677,-3,0,1.9,at='in',hi=180,bus='hero',fo=1.5);cue(640204,677,-8,bus='hero');tick(677,-3,2,.7);whoosh(671,-11,1.3,False)
# ---- S02 it keeps pumping
whoosh(100,-16,.9)
for k,f in enumerate((124,133,142,151,160)): squish(f,-10+.4*k,k,.85);cue(754420,f,-12,0,.6,at='in',hi=150,fo=.45)
# ---- S03 round to the back, muscles, nerves
whoosh(178,-10,1.0);cue(649982,208,-9);cue(876909,210,-13,17.1,.7,at='in',sp=.8,fi=.04,fo=.2);squish(226,-13,1,.8);whoosh(226,-14,1.1,False)
cue(398274,256,-11,0,.9,at='in',lo=300,fo=.5);cue(341617,258,-21,4,1.0,at='in',lo=200,fi=.1,fo=.6)
# ---- S04 skin opens, the two blades saw
whoosh(287,-10,1.0);cue(575333,284,-11,3.3,.9,at='in',sp=.75,fi=.05,fo=.3)
for k,f in enumerate(range(318,402,9)): cue(150238,f,-8+(1.5 if f>355 else 0),(2.42,2.66,3.07,3.48)[k%4],.2,sp=(.72,.86)[k%2],pan=(-.25,.25)[k%2],fi=.01,fo=.09);cue(876909,f,-17,17.3,.22,at='in',sp=.75,fi=.02,fo=.08)
cue(395373,362,-6,.15,.35,bus='hero');cue(754421,362,-5,0,1.2,at='in',hi=170,bus='hero',fo=.9);cue(530919,363,-11,.0,.4,at='in',fo=.2)
# ---- S05 pump
whoosh(408,-13,1.1)
for k,f in enumerate((419,436,448,458,468,478)): beat(f,(-10,-8.5,-8,-6,-9,-10)[k],k);cue(315915,f-1,(-13,-12,-11,-8,-11,-12)[k],(11.2,16.0,19.9)[k%3],.55,at='in',sp=1.05,lo=90,fi=.04,fo=.25)
cue(522159,458,-7,at='in',bus='hero');cue(754420,458,-5,0,1.2,at='in',hi=160,bus='hero',fo=.9);cue(638628,462,-18,16.0,1.2,at='in',fi=.2,fo=.6)
# ---- S06 scent, banana
whoosh(487,-11,1.1);cue(347943,491,-15,1.0,1.1,at='in',lo=300,fi=.15,fo=.6);cue(253956,515,-6,bus='hero');cue(401542,517,-9);cue(632344,516,-17,0,1.4,at='in',fo=.8);whoosh(512,-15,1.5,False)
# ---- S07 the others smell it, turn, dive
whoosh(546,-9,.9);cue(788025,543,-9,28,3.4,at='in',lo=130,fi=.5,fo=.35,env=[(0,-10),(.18,-5),(.42,-3),(.62,-2),(.9,2),(1,-3)],bus='wh')
for k,(f,p) in enumerate(((553,-.3),(555,0),(557,.3))): cue(134813,f,-13,(.33,.75,1.27)[k],.32,at='in',sp=(1.,1.1,.92)[k],lo=150,pan=p,fi=.03,fo=.12)
whoosh(580,-8,1.0);cue(754420,595,-8,0,1.,at='in',hi=160,bus='hero',fo=.8);tick(595,-8,2,.6);cue(754420,598,-10,0,.8,at='in',hi=160,bus='hero',fo=.6)
cue(846433,618,-5,.5,.75,at='in',sp=.93,lo=110,bus='hero',fi=.28,fo=.35,pan=-.3);whoosh(627,-7,1.2)
# ---- S08 the card, then the fingers
whoosh(657,-13,1.3,False,.4);cue(151177,664,-9,14.85,.12,bus='fx')
for f,a,d,g in((665,2.95,.30,-10),(675,3.45,.22,-10),(681,1.8,.25,-10)): cue(150238,f,g,a,d,at='in',sp=1.05,fi=.02,fo=.08,pan=.2)
cue(151177,686,-8,15.02,.14);whoosh(697,-11,1.2,False,-.3);whoosh(706,-13,1.0);cue(754420,716,-8,0,1.,at='in',hi=160,bus='hero',fo=.8);cue(568984,717,-15,4.4,.4,sp=.8);cue(568984,725,-16,4.4,.4,sp=.85)
whoosh(739,-5,1.0);cue(151177,737,-9,16.7,.3)
# ---- S09 seventy stings
cue(813088,741,-9,9,.95,at='in',lo=160,bus='hero',fi=.06,fo=.2);cue(395373,749,-6,.15,.3,bus='hero');cue(253956,750,-7,bus='hero');whoosh(764,-9,1.1)
POP=[763+46*(k/69)**.85 for k in range(1,70)]
for k,f in enumerate(POP): cue((506546,401542,447910)[k%3],f,-14-1.5*math.sin(k*2.1)+2.0*(k/69),sp=.78+.55*k/69+.06*((k*7)%5-2),pan=.5*math.sin(k*1.7),fo=.03)
cue(754421,811,-5,0,1.6,at='in',hi=170,bus='hero',fo=1.2);cue(253956,811,-8,sp=.7,bus='hero');whoosh(834,-9,1.1)
# ---- S10 both ways, then fast against slow
cue(151177,846,-9,15.02,.14,pan=-.3);cue(150238,847,-10,3.45,.2,at='in',pan=-.3);cue(649982,846,-13,pan=.3);cue(355041,849,-7,23.0,.4,bus='hero',fo=.25);cue(447910,848,-8,pan=-.3);whoosh(854,-12,1.4,False)
cue(754420,852,-7,0,1.1,at='in',hi=160,bus='hero',fo=.9);whoosh(869,-13,1.3);cue(649982,880,-13,pan=-.3);cue(355041,881,-5,23.0,.4,bus='hero',fo=.25);whoosh(884,-12,1.5,False,-.3)
cue(876909,886,-9,17.1,.8,at='in',sp=.62,fi=.1,fo=.25,pan=.2);squish(895,-13,0,.7);whoosh(908,-5,1.0);cue(151177,906,-9,16.7,.3)
# ---- S11 drop the card, pinch, pull
whoosh(931,-9,1.2,False,.3);cue(151177,930,-9,14.9,.2,pan=.2);cue(151177,944,-17,17.5,.3,pan=.4);whoosh(939,-13,1.4,False)
cue(649982,944,-7,bus='hero');cue(876909,946,-9,19.4,.54,at='in',sp=.95,fi=.06,fo=.02,env=[(0,-9),(1,0)]);cue(444750,950,-13,7.8,.4,at='in',fo=.04)
cue(355041,962,-2.5,23.0,.6,bus='hero',fo=.3);cue(873218,962,-7,.03,.9,at='in',sp=1.5,lo=110,bus='hero',fo=.5);cue(754422,962,-3,0,1.1,at='in',hi=180,bus='hero',fo=.8);whoosh(965,-8,1.3)
# ---- S12 rewind, the 20 s again but fast, too late, she lands again
cue(174363,981,-5,4.6,1.33,at='in',bus='hero',sp=1.2,lo=120,fi=.01,fo=.06);cue(395373,996,-7,.15,.3,bus='hero');cue(754421,996,-6,0,1.,at='in',hi=170,bus='hero',fo=.8)
for k in range(20): tick(981+2*k,-12+.2*k,k%6,1.+.015*k)
tick(1021,-4,2,.7);cue(754420,1021,-6,0,1.2,at='in',hi=160,bus='hero',fo=.9);whoosh(1024,-14,1.0)
for k,f in enumerate((1006,1015,1024,1033,1042,1051)): squish(f,-11,k,.85);beat(f,-12,k)
cue(315915,1044,-11,19.9,.8,at='in',sp=.95,lo=90,fi=.04,fo=.4);cue(876909,1062,-12,17.1,.6,at='in',sp=.62,fi=.08,fo=.2)
cue(846433,1063,-5,.40,1.2,at='in',sp=.96,lo=110,bus='hero',fi=.55,fo=.05,pan=-.1);whoosh(1078,-8,1.2);whoosh(1099,-12,1.6,False)
# room tone, looped
r=rd(D+'744447.mp3')[10*SR:10*SR+NS+SR].copy();q=np.linspace(0,1,SR)[:,None];r[:SR]=r[:SR]*q+r[NS:NS+SR]*(1-q);B['amb']=r[:NS]*VR*db(-30)/rms(r[:NS])
# music: "Orchestral Suspense Loop 1", exactly 120 bpm: its beat sits on every clock tick, its first swell starts on frame 677 (clock zero), its second on frame 992
m=rd(P(387223))[:,0];m=np.c_[m,m]                                      # its two channels are out of phase, so only the left one
def seg(f0,f1,t0,x=.02):
    n0,n1=S(f0),S(f1);s0=int(round(t0*SR));k=n1-n0+int(x*SR);y=m[s0:s0+k].copy();q=int(x*SR);y[:q]*=np.linspace(0,1,q)[:,None];y[-q:]*=np.linspace(1,0,q)[:,None];z=np.zeros((NS+int(SR),2));z[n0:n0+k]=y;return z[:NS]
t0=24.0-(677-1)/30;A_=seg(1,677,t0);B_=seg(677,981,24.0);C_=seg(992,1100,40.0)
lift=lambda z:z+flt(z,'high',280)*(db(9)-1)        # the swells are dark; phones need their upper half
B_,C_=lift(B_),lift(C_);r0=rms(A_[S(80):S(670)]);mu=A_/r0+B_/rms(B_[S(700):S(960)])*db(.8)+C_/rms(C_[S(1000):S(1095)])*db(.8)
mu=flt(mu,'high',40);lowp=flt(mu,'low',320);F=np.arange(NS)/SR*30+1
ride=np.interp(F,[1,34,40,44,60,200,400,452,457,462,480,590,655,668,676,677,700,838,849,852,868,876,880,930,946,961,963,981,992,1000,1084,1094,1100],[0,0,-22,-3,0,0,.5,-5,-14,0,0,1.5,1,-6,-24,1.5,0,0,-3,-10,-9,-4,0,-1,-3,-22,-9,-30,1.5,0,0,-12,-18]);ins=np.clip(np.interp(F,[944,948,960,964],[0,1,1,0]),0,1)[:,None];mu=mu*(1-ins)+lowp*ins*1.1
mu*=VR*db(-9.5);hi_=flt(mu,'high',280);mu=(mu-hi_)*db(-2.5*act)[:,None]+hi_*db(-6*act)[:,None];mu*=db(ride)[:,None]
# effects step back while he talks, except the first instant of a hero hit
def carve(x,deep): b=flt(x,'band',[900,5000]);return x-b*(1-db(-deep*act))[:,None]
fx=carve(B['fx'],8);wh=carve(B['wh'],4);he=carve(B['hero'],3)
mix=vo+fx+wh+he+B['amb']+mu
side=(mix[:,0]-mix[:,1])/2;mid=mix.mean(1);side=flt(side,'high',150);mix=np.c_[mid+side,mid-side];mix=flt(mix,'high',32)
def lufs(x):
    o=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode().split('Summary')[-1];g=lambda k:float(o.split(k)[1].split()[0]);return g('I:'),g('LRA:'),g('Peak:')
def limit(x,c):
    u=np.max(abs(resample_poly(x,4,1,axis=0)),1).reshape(-1,4).max(1);g=np.minimum(1,c/(u+1e-12));n=int(.004*SR);g=uniform_filter1d(minimum_filter1d(g,2*n+1),n);return x*g[:,None]
g=1.
for _ in range(6):
    y=limit(mix*g,db(-2.6));I,L,P=lufs(y)
    if abs(I+14.8)<.08: break
    g*=db(-14.8-I)
subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_s24le',OUT],input=y.astype(np.float32).tobytes(),check=True)
ph=lambda z:flt(z.mean(1),'band',[300,7000]);a=act>.9;vr=rms(ph(vo)[a]);print(f'LUFS {I:.1f} LRA {L:.1f} TP {P:.1f}')
for n,z in(('music',mu),('fx',fx),('whoosh',wh),('hero',he),('amb',B['amb'])): w=ph(z);print(f'{n:7s} phone band re voice: speaking {20*np.log10(rms(w[a])/vr):6.1f}  gaps {20*np.log10(rms(w[act<.1])/vr):6.1f}  loudest 50 ms {20*np.log10(ste(w).max()/vr):6.1f} at f{int(ste(w).argmax()/SR*30+1)}')
mo=y.mean(1);print('mono fold-down loss dB at f5, f41, f677, f962:',[round(20*np.log10(rms(mo[S(f):S(f+8)])/rms(y[S(f):S(f+8)])),1) for f in(5,41,677,962)])
