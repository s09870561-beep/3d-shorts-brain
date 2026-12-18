"""Bee stinger sound design v3. Real CC0 recordings only. python beesting/audio/mix_beesting_v3.py OUT.wav [stems]     (project root)
Idea: three places (bright meadow / inside the skin / the deadpan test), one clock, one "pump" motif that dies when the sac is empty, bees that move with the picture.
Every cue is timed from the animation code or audio/v3/motion.json (2 samples a frame), not from the shot table. Levels: dB re the voice's speech level."""
import math,sys,os,subprocess,json,numpy as np
from scipy.signal import butter,sosfiltfilt,resample_poly,fftconvolve
from scipy.ndimage import uniform_filter1d,maximum_filter1d,minimum_filter1d,gaussian_filter1d
SR=48000;NF=1100;NS=int(round(NF/30*SR));OUT=sys.argv[1];DS=['assets/beesting/sfx/','assets/ingrown/sfx/','assets/skintag/sfx/'];C={};USED=set()
S=lambda f:int(round((f-1)/30*SR));db=lambda g:10**(np.asarray(g)/20);rms=lambda x:np.sqrt(np.mean(np.square(x))+1e-15);FR=np.arange(NS)/SR*30+1
def rd(p):
    if p not in C: C[p]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    return C[p]
def P(i): USED.add(str(i));return next(d for d in DS if os.path.exists(f'{d}{i}.mp3'))+f'{i}.mp3'
def flt(x,t,f,o=2): return sosfiltfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
def ste(x,n=2400): return np.sqrt(uniform_filter1d(np.square(x).mean(1) if x.ndim>1 else np.square(x),n)+1e-15)
def safe(x): return x if np.corrcoef(x[:,0],x[:,1])[0,1]>=.6 else np.c_[x[:,0],x[:,0]]       # phones are mono
vo=rd('beesting/beesting_vo_LOCKED.wav')[:NS];vo=np.pad(vo,((0,NS-len(vo)),(0,0)));e_=ste(vo,4800);act=e_>e_.max()*.06;VR=rms(vo[act]);act=uniform_filter1d(maximum_filter1d(act.astype(float),int(.12*SR)),int(.08*SR))
B={k:np.zeros((NS,2)) for k in('hero','fx','wh','bee','clock','amb')};LOG=[]
def put(b,x,s):
    if s<0: x=x[-s:];s=0
    m=min(len(x),NS-s)
    if m>0: B[b][s:s+m]+=x[:m]
def cue(i,f,g,a=0.,d=None,at='pk',bus='fx',sp=1.,lo=45,hi=None,fi=.004,fo=.08,pan=0.,sat=0.,env=None,tau=None):
    """i=file, f=frame, g=dB re voice, a/d=source window (s). at: 'pk' loudest 10 ms on the frame, 'in' starts there, 'end' ends there, a number = that source second lands on the frame. pan: -1..1 or (from,to)"""
    x=rd(P(i));x=safe(x[int(a*SR):int((a+d)*SR) if d else None].copy())
    if sp!=1: x=resample_poly(x,200,int(round(200*sp)),axis=0)
    if hi: x=flt(x,'low',hi)
    x=flt(x,'high',lo)
    if sat: k=np.max(abs(x))+1e-9;x=x*.8+flt(np.tanh(x/k*8),'band',[140,1400])*sat*k
    n=len(x);w=np.ones(n);q=max(1,min(n,int(fi*SR)));w[:q]=np.linspace(0,1,q);q=max(1,min(n,int(fo*SR)));w[-q:]*=np.linspace(1,0,q)**1.3;x*=w[:,None]
    pk=int(np.argmax(uniform_filter1d(np.square(x).mean(1),480)))
    if tau: t=np.maximum(0,np.arange(n)-pk)/SR;x*=np.exp(-t/tau)[:,None]
    if env: x*=db(np.interp(np.linspace(0,1,n),[p for p,_ in env],[v for _,v in env]))[:,None]
    ref=ste(flt(x,'high',140) if not(hi and hi<260) else x);x*=VR*db(g)/ref.max();p=np.linspace(*pan,n) if isinstance(pan,tuple) else np.full(n,pan);x*=np.c_[np.minimum(1,1-p),np.minimum(1,1+p)]
    off=pk if at=='pk' else 0 if at=='in' else n if at=='end' else int((at-a)/sp*SR);put(bus,x,S(f)-off);LOG.append((float(f),str(i),bus,float(g),int(S(f)-off),len(x)))
# ------------------------------------------------ vocabulary
WH=dict(air=(332003,.1,.55,.04,.16),trail=(171255,.03,1.1,.10,.35),quick=(683101,.1,.35,.01,.15),sword=(60004,0,.38,.01,.12),body=(169867,0,None,.12,.35),h1=(730959,1.0,1.5,.15,.5),h2=(730959,6.8,1.1,.12,.4),h3=(730959,12.2,1.9,.2,.6),h4=(730959,17.3,2.1,.25,.7),deep=(558827,.35,1.5,.1,.5),long=(462879,.3,3.4,.4,1.2),by=(877980,.5,1.1,.12,.35),low=(877977,0,None,.15,.4))
def whoosh(n,f,g,sp=1.,pan=0.,**k): i,a,d,fi,fo=WH[n];cue(i,f,g,a,d,sp=sp,bus='wh',fi=fi/sp,fo=fo/sp,pan=pan,**k)
def sub(f,g,n=2,d=1.3,bus='hero'): cue(754419+n,f,g,0,d,at='in',hi=180,lo=32,bus=bus,fo=d*.7)      # n=1..3, weight only
def thud(f,g,sp=1.,**k): cue(369394,f,g,0,1.2,sp=sp*TUNE,lo=55,bus=k.pop('bus','hero'),sat=k.pop('sat',.5),fo=.8,tau=.35,**k)                      # real timpani, tuned to the music
def creak(f,g,k=0,sp=1.,**q): i,a,d=((536187,6.12,.50),(536187,6.50,.42),(536187,7.40,.55),(536187,7.88,.50),(559079,14.33,.40),(559079,5.2,.28))[k%6];cue(i,f,g,a,d,sp=sp,lo=180,fi=.03,fo=.08,**q)
def wet(f,g,k=0,sp=1.,**q): i,a,d=((547446,3.50,.22),(547446,.60,.22),(207142,6.06,.26),(680447,59.6,.55),(649982,0,.9),(680447,62.84,.14),(207142,10.82,.34),(207142,12.28,.42))[k%8];cue(i,f,g,a,d,sp=sp,lo=q.pop('lo',110),fi=.015,fo=.1,**q)
DOP=[];_d=safe(rd(P(871122)));_e=ste(flt(_d[:,:1],'band',[300,1500]),1500)[:,0] if False else ste(flt(_d[:,0],'band',[300,1500]),1500)
t0=int(24*SR)
while len(DOP)<12: w=_e[t0:t0+int(.40*SR)];p_=t0+int(w.argmax());DOP.append(p_/SR);t0=p_+int(.30*SR)
def pulse(f,g,k=0,sp=.85,hi=2600,**q): cue(871122,f,g,DOP[k%12]-.16,.40,at=DOP[k%12],sp=sp,hi=hi,lo=90,fi=.05,fo=.14,**q)          # blood through a Doppler probe: the pump motif
HB=[.05,1.15,1.95]
def heart(f,g,k=0,hi=1200): cue(428874,f,g,HB[k%3],.62,sp=1.12,sat=1.1,hi=hi,fo=.12)
SAW=[(2.64,.21),(2.88,.19),(3.08,.22),(3.31,.20),(3.53,.22),(3.86,.30)];RAT=[1.10,1.74,2.20,2.41,2.49,2.76,2.95,3.26]
def saw(f,g,k,sp=.9,pan=0.): a,d=SAW[k%6];cue(272223,f,g,a,d,sp=sp,lo=160,fi=.02,fo=.07,pan=pan)
def barb(f,g,k,sp=1.,pan=0.): cue(870838,f,g,RAT[k%8],.12,sp=sp,lo=250,fi=.002,fo=.05,pan=pan)
TK=[.02,.25,.48,.72,.95,1.18]
def tick(f,g,k=0,sp=1.,close=0.):
    cue(142593,f,g,TK[k%6],.16,sp=sp,lo=420,fi=.002,fo=.05,bus='clock');cue(275802,f,g-5+close,(1.47,1.97)[k%2],.16,sp=.8*sp,lo=700,fi=.002,fo=.05,bus='clock')
    if close: cue(62849,f,g-4+close,CT[k%2],.25,sp=.92*sp,lo=200,fi=.003,fo=.1,bus='clock')
_c=safe(rd(P(62849)));_ce=ste(flt(_c[:,0],'high',300),480);CT=[max(0,int(a*SR+_ce[int(a*SR):int((a+1.02)*SR)].argmax())/SR-.02) for a in(4.,5.)]
# ------------------------------------------------ music: the beat is the clock
m=rd(P(387223))[:,0];m=np.c_[m,m]
def seg(f0,f1,t0,src=m,x=.02):
    n0,n1=S(f0),S(f1);s0=int(round(t0*SR));k=n1-n0+int(x*SR);y=src[s0:s0+k].copy();q=int(x*SR);y[:q]*=np.linspace(0,1,q)[:,None];y[-q:]*=np.linspace(1,0,q)[:,None];z=np.zeros((NS+SR,2));z[n0:n0+len(y)]=y;return z[:NS]
_l=flt(m[int(24*SR):int(30*SR),0],'band',[50,200]);_s=abs(np.fft.rfft(_l*np.hanning(len(_l)),2**20));_q=np.fft.rfftfreq(2**20,1/SR);MF=_q[_s.argmax()];_t=safe(rd(P(369394)))[:,0][:int(1.5*SR)];_s=abs(np.fft.rfft(_t*np.hanning(len(_t)),2**20));TF=_q[(_q<200)*_s.argmax() if False else np.where((_q>50)&(_q<200),_s,0).argmax()]
TUNE=MF/TF
while TUNE>1.35: TUNE/=2
while TUNE<.7: TUNE*=2
print(f'music root {MF:.1f} Hz, timpani {TF:.1f} Hz, tune x{TUNE:.3f}')
t0_=24.-(677-1)/30;A_=seg(1,677,t0_);B_=seg(677,981,24.);C_=seg(992,1100,40.);lift=lambda z:z+flt(z,'high',280)*(db(9)-1);B_,C_=lift(B_),lift(C_);r0=rms(A_[S(80):S(670)])
mu=A_/r0+B_/rms(B_[S(700):S(960)])*db(.8)+C_/rms(C_[S(1000):S(1095)])*db(.8)
dl=safe(rd(P(843467)));dl=dl/rms(dl[:20*SR]);bar=lambda f0,f1,b,g:seg(f0,f1,b*2.,dl,.01)*db(g)      # downbeats: f 317 377 437 | 557 617 | 737.. 917 | 992 1052
dr=bar(317,377,8,-7)+bar(377,437,4,-5)+bar(437,452,1,-3.5)+bar(458,482,12,-4)+bar(557,617,12,-4)+bar(617,668,0,-1.5)+bar(764,811,4,-6)+bar(917,960,16,-5)+bar(1052,1094,0,-4)+bar(1022,1052,2.5,-6)
dr=dr+flt(dr,'band',[250,3000])*.5
mu=flt(mu,'high',40);lowp=flt(mu,'low',320);ride=np.interp(FR,
 [1,34,40,44,60,76,200,288,400,452,455,462,482,500,540,590,655,667,674,677,700,735,745,811,815,831,838,851,853,866,872,880,905,930,946,961,963,981,992,1000,1046,1060,1084,1094,1100],
 [1,0,-24,-2,0,-1,0,.5,1,0,-26,0,-1,-2.5,-1,1.5,2,0,-30,2,0,-2,-3,-1,-12,-9,-3,-2,-24,-22,-6,-2,0,-1,-2,-28,0,-30,1.5,0,-1,1,0,-12,-14])
ins=np.interp(FR,[284,300,480,488],[0,.45,.45,0])+np.interp(FR,[944,948,960,964],[0,1,1,0]);mu=mu*(1-ins)[:,None]+lowp*(ins*1.15)[:,None]
mu=mu+dr*db(np.interp(FR,[1,100],[0,0]))[:,None];mu*=VR*db(-10.);h_=flt(mu,'high',280);mu=(mu-h_)*db(-2.5*act)[:,None]+h_*db(-6*act)[:,None];mu*=db(ride)[:,None]
# ------------------------------------------------ the three places
def bed(i,a,g,keys,x=1.2,hp=60,lp=None,sp=1.):
    """looping ambience with a level curve keys={frame:dB}; crossfaded with itself so the reel loops"""
    y=safe(rd(P(i))) if i!=815552 else rd(P(i));y=y[int(a*SR):int(a*SR)+int((NS+x*SR)*sp)+SR]
    if sp!=1: y=resample_poly(y,200,int(200*sp),axis=0)
    while len(y)<NS+int(x*SR): y=np.concatenate([y,y])
    q=int(x*SR);r=y[:NS+q].copy();w=np.sqrt(np.linspace(0,1,q))[:,None];r[:q]=r[:q]*w+r[NS:NS+q]*w[::-1];r=flt(r[:NS],'high',hp);r=flt(r,'low',lp) if lp else r;K=sorted(keys)
    ev=gaussian_filter1d(ste(r,9600)[::480],20).repeat(480)[:NS,None];r=r/np.maximum(ev,.8*np.median(ev));B['amb'][:]+=r*VR*db(g)*db(np.interp(FR,K,[keys[k] for k in K]))[:,None]
IN={1:0,280:0,296:-22,482:-22,492:2,512:0,545:1,736:0,742:-5,809:-4,813:0,831:0,836:-4,852:1,867:1,872:-5,904:-5,912:0,962:0,966:4,980:3,983:-12,995:0,1100:0}
bed(529573,30,-24,IN,hp=350);bed(815552,26,-20,IN,hp=250)                                                # summer meadow: insects, birds, a little wind
BODY={1:-60,284:-60,296:0,404:0,412:-3,434:-1,452:0,455:-6,458:1,478:0,487:-60,1100:-60}
bed(393819,20,-19,BODY,hp=45,lp=900);bed(523824,0,-25,BODY,hp=120,lp=2200)                                # inside: low water, a body working
for k,f in enumerate(range(302,404,15)): pulse(f,-15.5+.5*k,k)                                             # blood pulse on every beat of the clock
# ------------------------------------------------ bees: level, pan and pitch follow the picture
MO=json.load(open('beesting/audio/v3/motion.json'));mf=np.array([d['f'] for d in MO])
def flat(i,a,d):
    y=safe(rd(P(i)))[int(a*SR):int((a+d)*SR),0].copy();y=flt(y,'high',170);y=y+1.6*flt(y,'high',700);y/=np.maximum(ste(y,int(.06*SR)),.15*ste(y,int(.06*SR)).max());q=int(.08*SR);w=np.linspace(0,1,q);y[:q]=y[:q]*np.sqrt(w)+y[-q:]*np.sqrt(1-w);return y[:-q]
WG=[flat(165486,10.75,3.1),flat(165486,29.7,3.2),flat(165486,14.7,3.0)];BR=[flat(588533,31.2,1.5),flat(588533,41.1,.8),flat(588533,2.5,.75)]
def flybee(k,f0,f1,g,rate=1.,extra=None,bright=1.05,dopp=1.,wob=.02,fi=2,fo=3,ref=18.):
    """bee k of the scene between two frames. 1/distance law (softened), air damping, pan from screen x, pitch from closing speed"""
    s,e=S(f0),S(f1);F=FR[s:e];J=lambda c:np.interp(F,mf,gaussian_filter1d(np.array([d['bees'][k][c] for d in MO]),1.2));D=np.maximum(J(2),6);x=np.clip(J(0)/1.6,-1,1)*.75;v=np.gradient(D,F);r=rate*(1-np.clip(v*.022*dopp,-.16,.16))*(1+wob*np.sin(F*.9+k)+wob*.6*np.sin(F*2.3+2*k))
    if extra: K=sorted(extra);r=r*np.interp(F,K,[extra[q][1] for q in K]);g=g+np.interp(F,K,[extra[q][0] for q in K])
    ph=np.cumsum(r);pick=lambda y,m_=1.:np.interp((ph*m_)%len(y),np.arange(len(y)),y);near=np.clip(1-(D-14)/90,.12,1);z=pick(WG[k])+bright*near*pick(BR[k],1.02);z*=db(g-15*np.log10(D/ref))*VR
    n=len(z);q=int(fi/30*SR);z[:q]*=np.linspace(0,1,q);q=int(fo/30*SR);z[-q:]*=np.linspace(1,0,q);put('bee',z[:,None]*np.c_[np.minimum(1,1-x),np.minimum(1,1+x)],s)
flybee(0,9,41,-7.5,1.02,{9:(-4,.94),14:(-2,1.),19:(1,1.08),23:(-2,1.),29:(2,1.14),33:(-1,1.05),38:(3,1.22),40.4:(3,1.26),41:(-20,1.2)},wob=.035,fo=1)      # she strains: pitch and level climb with every pull on the skin
flybee(0,42,66,-4.5,1.12,{42:(-3,1.05),46:(1,1.15),66:(0,1.)},fo=4);flybee(0,66,120,-7,1.05,{66:(-4,1),74:(0,1),120:(-8,.96)},fi=6,fo=14)
for k in range(3): flybee(k,527,634,(-3.5,-4.5,-4.)[k],(1.,1.07,.93)[k],{527:(-9,.97),546:(-4,1),552+k:(-3,.98),556+k:(2,1.16),561+k:(-1,1.02),572+2*k:(0,1.),580:(3,1.2),592:(0,1.08),606:(1,1.1),620:(3,1.22),634:(0,1.2)},fi=12,fo=6)
flybee(0,1066,1096,-5.5,1.,{1066:(-3,1.1),1075:(1,1.06),1086:(0,1.),1092:(-4,.92),1096:(-16,.8)},fi=3,fo=3,ref=16)
# ------------------------------------------------ S01 sting, strain, rip
whoosh('sword',3,-9,.8);cue(385966,5,-2.,lo=70,bus='hero');cue(635049,5,-5,45.66,.16,bus='hero',fo=.07);cue(264472,5,-13,71.17,.14,bus='hero');sub(5,-3.5,2,.9);cue(395373,5,-9,.15,.35,bus='hero')
for k,(f,g) in enumerate(((17,-12),(27,-10),(36,-7.5))): creak(f,g,k,(1.,1.08,1.18)[k],pan=(-.15,.15,0)[k])
cue(876909,12,-13,19.0,1.0,at='in',sp=1.0,fi=.15,fo=.03,env=[(0,-10),(.6,-4),(1,0)]);cue(110218,40.4,-12,2.35,.74,at='end',lo=250,fi=.3,fo=.02,bus='wh')
cue(530919,41,-3.5,0,.6,at='in',bus='hero',fo=.3);cue(30931,42,-4.5,bus='hero');cue(187354,41,-5,.55,.2,bus='hero');cue(180149,41,-7,9.5,.2,bus='hero',sp=.8);sub(41,-3,2,1.5);whoosh('h2',47,-9,1.15,pan=(.1,-.35))
for k,f in enumerate((47,53,59)): wet(f,-7-.5*k,(1,6,2)[k],1.15-.05*k)
# ------------------------------------------------ the clock, real seconds
for k in range(20):
    f=77+30*k;inside=290<f<482;tick(f,(-7.5 if k<10 else -7+.2*(k-9))+(1.2 if k>=15 else 0)-(1.5 if inside else 0),k%2,.9 if inside else 1.,close=0 if k<15 else .3*(k-15))
for k in range(5): tick(92+30*(15+k),-10.5+.5*k,1,1.04)
tick(677,-3.5,0,.62,2.);thud(677,-3,1.);sub(677,-2.5,3,1.9);cue(640204,677,-9,bus='hero',sp=.9);cue(578574,671,-8,.5,2.0,at='end',bus='hero',fi=.6,fo=.05,sp=TUNE)
# ------------------------------------------------ S02 pump on its own: sparse, the first time we hear the motif
whoosh('long',92,-17,1.2);
pulse(72,-13,5,.8);wet(72,-15,5,.8)
for k,f in enumerate((96,114)): pulse(f,-11.5+k,k,.8);wet(f,-13+k,5,.8)
for k,f in enumerate((132,142,152,162)): pulse(f,-9+.6*k,k+2,.8);wet(f,-10+.5*k,(0,2,7,2)[k],.85);sub(f,-13,1,.5,'fx');cue(444791,f+3,-20,(6.28,15.7,10.25,12.88)[k],.16,sp=.7,lo=300)
# ------------------------------------------------ S03 muscles, nerves
whoosh('h1',174,-10,.95,(.3,-.3));cue(30931,168,-13,sp=.9);cue(187354,169,-16,.55,.2)
for k,f in enumerate((208,215,222,229)): wet(f,-9.5-1.*k,(4,0,2,0)[k],.8+.05*k,pan=(-.25,.25)[k%2]);creak(f,-13-k,(4,5)[k%2],.75,pan=(-.25,.25)[k%2])
sub(208,-9,1,.7,'fx');cue(876909,206,-14,17.1,.8,at='in',sp=.8,fi=.06,fo=.25)
cue(398274,258,-10.5,0,1.0,at='in',lo=300,fo=.5);cue(531421,257,-23,.4,1.1,at='in',lo=500,hi=7000,fi=.12,fo=.5,env=[(0,0),(.4,-2),(1,-12)])
for k,(f,p) in enumerate(((257,-.5),(261,.15),(265,.45),(270,-.3),(276,.35))): cue(189630,f,(-12,-13,-14,-15,-17)[k],sp=(1,.85,1.1,.92,1.05)[k],lo=900,pan=p)
whoosh('deep',279,-12,1.2)
# ------------------------------------------------ S04 through the surface, then the saw
cue(680447,291,-9,59.56,.9,sp=.8,lo=90,fi=.08,fo=.3);cue(222363,296,-11,35.36,.3,sp=.7,lo=70);whoosh('low',292,-11,.9,hi=1200);whoosh('deep',313,-11,.95)
for k,f in enumerate(range(322,404,9)):
    dp=f>362;p=(-.28,.28)[k%2];saw(f,-7.5+(1.5 if dp else 0)+(2. if f>393 else 0),k,(.92,.84)[k%2]*(.88 if dp else 1),p);barb(f+4.5,-11.5+(1.5 if dp else 0)+(1.5 if f>393 else 0),k,(.95,.85)[k%2]*(.9 if dp else 1),p);wet(f+1,-17,5,.8,pan=p)
cue(635049,362,-5,53.64,.28,bus='hero',fo=.1);cue(395373,362,-8,.15,.35,bus='hero');cue(530919,363,-11,0,.4,at='in',fo=.2);sub(362,-4.5,2,1.2);barb(362,-8,6,.7)
# ------------------------------------------------ S05 ride the drop, hold your breath, burst
whoosh('h3',407,-11,1.15);cue(315915,415,-14,11.0,1.45,at='in',sp=1.1,lo=90,fi=.3,fo=.05,env=[(0,-6),(1,2)])
for k,f in enumerate((419,436,448)): pulse(f,-8.5+1.*k,k,.85);heart(f,-11+k,k);cue(444791,f,-15,(6.28,15.7,10.25)[k],.16,sp=.8,lo=250)
whoosh('air',437,-14,.7);cue(110218,455,-9,2.2,.9,at='end',lo=200,fi=.35,fo=.015,bus='wh')
cue(563315,458,-5,bus='hero',lo=90);cue(522159,458,-7,at='in',bus='hero');cue(103354,459,-10,1.86,.5,bus='hero',fo=.3);sub(458,-3.5,1,1.4);cue(638628,461,-15,16.0,1.0,at='in',fi=.15,fo=.5)
for k,f in enumerate((468,478)): pulse(f,-9.5-k,k+3,.85);heart(f,-11-k,k);cue(103354,f,-15,(3.14,3.9)[k],.3,sp=.9)
# ------------------------------------------------ S06 back into the sun, the smell, the joke
whoosh('h2',487,-7.5,1.);whoosh('air',491,-11,.85);cue(444791,490,-12,6.28,.2,sp=.9);cue(347943,494,-17,1.0,1.1,at='in',lo=400,fi=.25,fo=.6);whoosh('long',505,-18,1.5)
cue(392624,515,-6.5,bus='hero',sp=1.1);cue(253956,516,-9,bus='hero');cue(632344,516,-15,0,1.5,at='in',fo=.9);whoosh('trail',514,-15,1.4)
whoosh('h1',545,-8,1.25,(-.1,.1));cue(347943,541,-18,1.0,.6,at='in',lo=600,fi=.1,fo=.4)
# ------------------------------------------------ S07 they smell it, they turn, they come
sw=[(0,-14),(.18,-9),(.30,-5),(.48,-1),(.62,-4),(.85,2),(.96,3),(1,-12)];cue(788025,536,-11.5,28.2,3.25,at='in',lo=180,fi=.5,fo=.25,env=sw,bus='bee');cue(260787,560,-10,50,2.2,at='in',lo=350,fi=.5,fo=.3,bus='bee',env=[(0,-8),(.5,0),(1,1)]);cue(553728,545,-10,17.4,2.9,at='in',lo=200,fi=.6,fo=.3,env=sw,bus='bee')
thud(557,-4,1.,sat=1.);whoosh('air',577,-9,.75,(.5,-.4));whoosh('deep',583,-13,1.1)
for k,f in enumerate((595,598)): thud(f,-2.5+k,1.,sat=1.);cue(142593,f,-15,TK[2],.16,sp=.6,bus='clock')
cue(647661,621,-4,5.2,2.0,sp=1.4,lo=260,fi=.35,fo=.4,bus='hero',pan=(.1,-.6));whoosh('body',624,-8,1.1,(0,-.5));cue(110218,632,-10,2.3,.8,at='end',lo=250,fi=.4,fo=.03,bus='wh')
# ------------------------------------------------ S08 the card, zero, the fingers
whoosh('trail',646,-13,1.2,(-.3,.2));whoosh('air',658,-14,.8,(.6,.1));cue(151177,660,-6,14.85,.12,pan=.4)
for f,a,d,g,p in((664,2.95,.30,-10,.35),(671,3.45,.25,-9,.2),(684,1.8,.28,-10,.25),(690,3.0,.2,-10,0)): cue(150238,f,g,a,d,at='in',sp=1.05,fi=.02,fo=.08,pan=p)
cue(151177,685,-9,15.02,.14,pan=.2);cue(841390,692,-9,7.1,.15,lo=120);whoosh('sword',695,-9,.75,(0,-.6));whoosh('body',706,-13,1.15)
cue(110218,675,-11,2.3,.8,at='end',lo=300,fi=.4,fo=.015,bus='wh')
thud(711,-3,1.,sat=1.);
for k,f in enumerate((716,725)): cue(770121,f,-12,(4.0,2.6)[k],.4,lo=250,fi=.04,fo=.12)
whoosh('h2',738,-5.5,1.1,(.6,-.6));cue(151177,736,-8,16.7,.3,pan=(.5,-.5))
# ------------------------------------------------ S09 seventy stings: deadpan, dry, then silence
cue(813088,741,-9,9,.95,at='in',lo=160,bus='hero',fi=.06,fo=.2);cue(635049,749,-6,45.66,.16,bus='hero');cue(253956,750,-8,bus='hero');sub(749,-9,1,.5);whoosh('long',778,-14,1.3)
POP=[763+46*(k/69)**.85 for k in range(1,70)]
for k,f in enumerate(POP):
    cue((506546,401542,447910,221091)[k%4],f,-14-1.5*math.sin(k*2.1)+2.5*(k/69),sp=.74+.55*k/69+.05*((k*7)%5-2),pan=.55*math.sin(k*1.7),fo=.03)
    if k%2==0: cue(854140,f,-17.5+3*k/69,(11.95,12.39,11.33)[k%3],.09,sp=.9+.3*k/69,lo=900,bus='clock')
thud(811,0,1.,sat=1.2);cue(385011,811,-5,0,1.4,bus='hero',lo=120,fo=.8,tau=.4);sub(811,-2,2,1.1);cue(253956,811,-8,sp=.7,bus='hero');cue(62849,812,-11,CT[0],.25,sp=.8,lo=250,bus='clock')
# ------------------------------------------------ S10 the test: two dry little sounds, then nothing at all
whoosh('h1',834,-7.5,1.35);barb(839,-12,0,1.2,-.35);barb(840,-12,3,1.1,.35)
cue(151177,846,-9,15.02,.14,pan=-.35);cue(841390,847,-9,8.18,.14,lo=120,pan=-.35);cue(873218,848,-16,.03,.5,at='in',sp=1.9,lo=250,pan=(-.3,0),fo=.3);cue(649982,845,-13,pan=.35);cue(392624,851,-5.5,sp=1.15,pan=.35)
thud(853,-5,1.,sat=1.)
whoosh('quick',868,-11,.9);barb(873,-13,2,1.2,-.35);barb(874,-13,5,1.1,.35)
cue(649982,879,-14,pan=-.35);cue(392624,882,-7,sp=1.25,pan=-.3,bus='hero');whoosh('air',885,-13,1.1,(-.3,-.5));cue(632344,883,-20,0,.8,at='in',fo=.5,pan=-.3)
cue(596513,884,-10,11.0,1.1,at='in',sp=.75,lo=120,fi=.35,fo=.12,pan=.25,env=[(0,-8),(1,1)]);cue(876909,886,-11,17.1,.8,at='in',sp=.62,fi=.15,fo=.2,pan=.25);wet(894,-13,0,.7,pan=.25)
whoosh('h3',906,-6,1.35,(-.6,.6));cue(151177,905,-8,16.7,.3,pan=(-.5,.5))
# ------------------------------------------------ S11 forget the card. pull
cue(841390,929,-5,7.1,.15,lo=110,bus='hero');whoosh('sword',931,-9,.7,(.2,.7))
for k in range(5): whoosh('sword',934+4*k,-14-2.2*k,1.15-.04*k,.55+.07*k)
whoosh('body',939,-12,1.3);wet(944,-8,4,1.,bus='hero');cue(649982,944,-12)
cue(347353,962,-4.5,1.24,1.05,at=2.06,bus='hero',lo=70,fi=.05,fo=.15);cue(596513,946,-11,11.85,.52,at='in',sp=1.1,lo=200,fi=.15,fo=.015,env=[(0,-8),(1,1)]);creak(952,-11,2,1.05);creak(958,-9,3,1.2);cue(444750,948,-14,7.8,.45,at='in',fo=.03)
cue(187354,962,-3.5,.55,.2,bus='hero');cue(355041,962,-4,23.0,.6,bus='hero',fo=.3);cue(392624,962,-5,bus='hero',sp=.9);cue(873218,963,-11,.03,.9,at='in',sp=1.5,lo=130,bus='hero',fo=.5);sub(962,-2.5,3,1.2);thud(962,-6,1.);whoosh('h2',966,-9,1.2);cue(632344,965,-15,0,1.4,at='in',fo=.9)
# ------------------------------------------------ S12 or wait: the same clock at speed, the pump runs dry, she is back
cue(174363,981,-6,4.6,1.33,at='in',bus='hero',sp=1.2,lo=120,fi=.01,fo=.06);cue(539928,981,-9,6.0,.52,at='in',sp=1.05,lo=300,fi=.02,fo=.06,bus='hero');whoosh('h1',987,-10,1.3)
cue(635049,996,-8,45.66,.16,bus='hero');thud(996,-6.5,1.);sub(996,-6,2,1.)
for k in range(20): tick(981+2*k,-13+.25*k,k%6,1.+.015*k)
tick(1021,-4.5,0,.62,1.);thud(1021,-5.5,1.);sub(1021,-5.5,1,1.2);whoosh('long',1033,-15,1.3)
for k,f in enumerate(range(1003,1048,9)): pulse(f,-8.5-.9*k,k,.86-.05*k,2400-250*k);wet(f,-10.5-.6*k,(0,2,7)[k%3],.85-.04*k)         # each stroke weaker and lower
cue(315915,1036,-9.5,19.9,.8,at='in',sp=.95,lo=90,fi=.1,fo=.3);cue(817040,1044,-7,.72,.85,at='in',sp=.95,lo=200,fi=.02,fo=.2)          # an empty straw
cue(876909,1060,-11,17.1,.8,at='in',sp=.62,fi=.1,fo=.25);cue(596513,1062,-14,11.0,.6,at='in',sp=.7,lo=120,fi=.15,fo=.2);whoosh('by',1074,-10,1.05,(.7,-.1));whoosh('body',1078,-10,1.2)
whoosh('air',1098,-12,.9);whoosh('low',1097,-13,1.3,hi=900)
# ------------------------------------------------ space: a real forest impulse outside, a small dull room inside
def wetsend(x,i,g,lo,hi):
    h=safe(rd(P(i)));k=int(np.argmax(abs(h).sum(1)));h=h[k+int(.004*SR):k+int(1.2*SR)].copy();h*=np.linspace(1,0,len(h))[:,None]**2;y=np.stack([fftconvolve(x[:,c],h[:,c])[:NS] for c in(0,1)],1);y=flt(flt(y,'high',lo),'low',hi);return y*rms(x)/(rms(y)+1e-12)*db(g)
gate=lambda a,b:np.interp(FR,a,b)[:,None];dry=B['fx']+B['hero']+B['bee']*.5+B['clock']*.4;OUTS=gate([1,284,296,484,492,739,743,904,912,1100],[1,1,0,0,1,1,.25,.25,1,1]);INS=gate([284,296,484,492],[0,1,1,0])
sp_=wetsend(dry*OUTS,797840,-13,250,6500)+wetsend(dry*INS,465296,-9,120,1700)
# ------------------------------------------------ emotion ride on everything that is not voice or music
EMO=np.interp(FR,[1,12,30,41,66,90,128,163,205,250,286,320,362,400,450,456,458,482,495,515,545,574,600,622,640,668,676,677,700,735,749,764,811,816,830,836,846,852,854,866,878,905,930,946,962,972,980,981,996,1021,1046,1056,1070,1090,1100],
                  [2,0,.5,2,0,-1,.5,1.5,1,.5,0,-1,0,.5,-.5,-9,1.5,-2,0,.5,0,0,-1,1.5,-1,-.5,-12,2,-1.5,0,0,0,2,-8,-6,0,0,0,-14,-8,0,0,0,0,2,-2,-3,0,0,0,-.5,-1.5,0,-.5,1.5])
def carve(x,d,lo=900,hi=5000): b=flt(x,'band',[lo,hi]);return x-b*(1-db(-d*act))[:,None]
E=db(EMO)[:,None];K=dict(fx=float(os.environ.get('K_FX',-3)),wh=float(os.environ.get('K_WH',-1)),hero=float(os.environ.get('K_HERO',-1.5)),bee=float(os.environ.get('K_BEE',-4.5)),mu=float(os.environ.get('K_MU',0)),amb=float(os.environ.get('K_AMB',0)))
st=dict(fx=carve(B['fx'],10)*db(-1.5*act)[:,None]*E*db(K['fx']),whoosh=carve(B['wh'],4)*E*db(K['wh']),hero=carve(B['hero'],3)*E*db(K['hero']),bee=carve(B['bee'],7,500,4500)*E*db(K['bee']),clock=carve(B['clock'],2)*db(K['fx']),space=carve(sp_,9,400,5000)*E,amb=B['amb']*db(3-6*act)[:,None]*db(K['amb']),music=mu*db(K['mu']))
mix=vo+sum(st.values());side=(mix[:,0]-mix[:,1])/2;mid=mix.mean(1);side=flt(side,'high',150);mix=flt(np.c_[mid+side,mid-side],'high',32)
def lufs(x):
    o=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode().split('Summary')[-1];g=lambda k:float(o.split(k)[1].split()[0]);return g('I:'),g('LRA:'),g('Peak:')
def limit(x,c):
    u=np.max(abs(resample_poly(x,4,1,axis=0)),1).reshape(-1,4).max(1);g=np.minimum(1,c/(u+1e-12));n=int(.004*SR);g=uniform_filter1d(minimum_filter1d(g,2*n+1),n);return x*g[:,None],g
g=1.
for _ in range(7):
    y,gr=limit(mix*g,db(-2.6));I,L,Pk=lufs(y)
    if abs(I+14.6)<.06: break
    g*=db(-14.6-I)
wr=lambda p,z:subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_s24le',p],input=z.astype(np.float32).tobytes(),check=True)
wr(OUT,y)
if len(sys.argv)>2:
    os.makedirs(sys.argv[2],exist_ok=True);wr(sys.argv[2]+'/voice.wav',vo*g);[wr(f'{sys.argv[2]}/{k}.wav',v*g) for k,v in st.items()];json.dump(sorted(LOG),open(sys.argv[2]+'/cues.json','w'));json.dump(sorted(USED),open(sys.argv[2]+'/used.json','w'))
ph=lambda z:flt(z.mean(1),'band',[300,7000]);a=act>.9;vr=rms(ph(vo)[a]);print(f'LUFS {I:.1f} LRA {L:.1f} TP {Pk:.1f} | limiter max {20*math.log10(gr.min()):.1f} dB, active {100*(gr<.94).mean():.1f} % | {len(LOG)} cues, {len(USED)} recordings')
for n,z in st.items(): w=ph(z);q=ste(w);print(f'{n:7s} phone band re voice: speaking {20*np.log10(rms(w[a])/vr):6.1f}  gaps {20*np.log10(rms(w[act<.1])/vr):6.1f}  loudest {20*np.log10(q.max()/vr):6.1f} at f{int(q.argmax()/SR*30+1)}')
w=ph(st['fx']+st['whoosh']+st['hero']+st['bee']+st['clock']+st['space']);print(f'ALL SFX speaking {20*np.log10(rms(w[a])/vr):.1f}  gaps {20*np.log10(rms(w[act<.1])/vr):.1f}');mo=y.mean(1);print('mono loss dB f5 41 362 458 621 677 962:',[round(float(20*np.log10(rms(mo[S(f):S(f+8)])/rms(y[S(f):S(f+8)]))),1) for f in(5,41,362,458,621,677,962)])
