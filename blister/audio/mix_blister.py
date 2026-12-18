"""Blister reel sound design v1. Real CC0 recordings only. python blister/audio/mix_blister.py OUT.wav [stems]     (project root)
Idea: three places (sunny outside / muffled inside the skin / a hall with 83 people). One motif: a low throb that is only heard when bare skin or a swollen blister hurts.
The calm, covered blister is always quiet. Every cue is timed from the animation code. Levels: dB re the voice's speech level."""
import math,sys,os,subprocess,json,numpy as np
from scipy.signal import butter,sosfiltfilt,resample_poly,fftconvolve
from scipy.ndimage import uniform_filter1d,maximum_filter1d,minimum_filter1d,gaussian_filter1d
SR=48000;NF=1098;NS=int(round(NF/30*SR));OUT=sys.argv[1];DS=['assets/blister/sfx/','assets/beesting/sfx/','assets/ingrown/sfx/','assets/skintag/sfx/'];C={};USED=set()
S=lambda f:int(round((f-1)/30*SR));db=lambda g:10**(np.asarray(g)/20);rms=lambda x:np.sqrt(np.mean(np.square(x))+1e-15);FR=np.arange(NS)/SR*30+1
def rd(p):
    if p not in C: C[p]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    return C[p]
def P(i): USED.add(str(i));return next(d for d in DS if os.path.exists(f'{d}{i}.mp3'))+f'{i}.mp3'
def flt(x,t,f,o=2): return sosfiltfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
def ste(x,n=2400): return np.sqrt(uniform_filter1d(np.square(x).mean(1) if x.ndim>1 else np.square(x),n)+1e-15)
def safe(x): return x if np.corrcoef(x[:,0],x[:,1])[0,1]>=.6 else np.c_[x[:,0],x[:,0]]       # phones are mono
vo=rd('blister/blister_vo_v2_LOCKED.wav')[:NS];vo=np.pad(vo,((0,NS-len(vo)),(0,0)));e_=ste(vo,4800);act=e_>e_.max()*.06;VR=rms(vo[act]);act=uniform_filter1d(maximum_filter1d(act.astype(float),int(.12*SR)),int(.08*SR))
B={k:np.zeros((NS,2)) for k in('hero','fx','wh','amb')};LOG=[]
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
# ------------------------------------------------ music: 20 bars fitted to exactly the film, so the end runs into the start
BT=1098/80;bar=lambda n:1+n*4*BT
def fit(i,bars,bpm):
    x=rd(P(i))[:,0];x=x[:int(bars*240/bpm*SR)];n=int(round(bars*4*BT/30*SR));return np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x)
mel=fit(170591,8,130);q_=int(.01*SR);mel[:q_]*=np.linspace(0,1,q_);mel[-q_:]*=np.linspace(1,0,q_);m=np.tile(mel,3)[:NS];m=np.c_[m,m]
_l=flt(m[:int(12*SR),0],'band',[50,200]);_s=abs(np.fft.rfft(_l*np.hanning(len(_l)),2**20));_q=np.fft.rfftfreq(2**20,1/SR);MF=_q[_s.argmax()];_t=safe(rd(P(369394)))[:,0][:int(1.5*SR)];_s=abs(np.fft.rfft(_t*np.hanning(len(_t)),2**20));TF=_q[np.where((_q>50)&(_q<200),_s,0).argmax()];TUNE=MF/TF
while TUNE>1.35: TUNE/=2
while TUNE<.7: TUNE*=2
print(f'music root {MF:.1f} Hz, timpani {TF:.1f} Hz, tune x{TUNE:.3f}')
dl=fit(843467,24,120);dl=dl/rms(dl);DR=np.zeros(NS)
def drums(b0,b1,src,g):
    a,b=S(bar(b0)),S(bar(b1));s=int(src*4*BT/30*SR);y=dl[s:s+b-a]*db(g);k=int(.01*SR);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);DR[a:a+len(y)]+=y
for a in((1,2,0,-7),(2,4,8,-6),(4,6.75,4,-5),(8,9,12,-5),(9,10,13,-4),(12,14,16,-3),(16,17,4,-6),(19,20,12,-5)): drums(*a)
mu=m/rms(m)+np.c_[DR,DR];mu=flt(mu,'high',40);lowp=flt(mu,'low',330)
ride=np.interp(FR,[1,24,32,36,120,168,176,192,196,200,262,300,366,371,376,382,425,480,505,540,600,632,660,699,716,720,760,777,832,850,890,925,933,937,970,985,992,997,1003,1040,1064,1067,1090,1098],
                  [1,0,-8,1,-.5,0,-7,-9,-2,0,-1,0,1,-26,-26,-5,-3,0,0,-2.5,-1.5,-1,0,1.5,1,1.5,0,-4,-4,-1,-1,-4,-26,-3,-1,-3,-28,-28,-3,-1,0,1.5,0,1])
ins=np.interp(FR,[256,268,424,440,545,556,604,618],[0,.8,.8,0,0,.35,.35,0]);mu=mu*(1-ins)[:,None]+lowp*(ins*1.15)[:,None]          # inside the skin the music is heard through a wall
mu*=VR*db(-9.5);h_=flt(mu,'high',280);mu=(mu-h_)*db(-2.5*act)[:,None]+h_*db(-5.5*act)[:,None];mu*=db(ride)[:,None]
# ------------------------------------------------ the three places
def bed(i,a,g,keys,x=1.2,hp=60,lp=None,sp=1.):
    """looping ambience with a level curve keys={frame:dB}; crossfaded with itself so the reel loops"""
    y=safe(rd(P(i))) if i!=815552 else rd(P(i));y=y[int(a*SR):int(a*SR)+int((NS+x*SR)*sp)+SR]
    if sp!=1: y=resample_poly(y,200,int(200*sp),axis=0)
    while len(y)<NS+int(x*SR): y=np.concatenate([y,y])
    q=int(x*SR);r=y[:NS+q].copy();w=np.sqrt(np.linspace(0,1,q))[:,None];r[:q]=r[:q]*w+r[NS:NS+q]*w[::-1];r=flt(r[:NS],'high',hp);r=flt(r,'low',lp) if lp else r;K=sorted(keys)
    ev=gaussian_filter1d(ste(r,9600)[::480],20).repeat(480)[:NS,None];r=r/np.maximum(ev,.8*np.median(ev));B['amb'][:]+=r*VR*db(g)*db(np.interp(FR,K,[keys[k] for k in K]))[:,None]
bed(815552,26,-23,{1:0,252:0,262:-20,412:-20,426:-4,545:-4,556:-16,604:-16,618:-3,640:0,690:-8,765:-8,780:-3,840:0,1098:0},hp=300)            # a summer garden
bed(393819,20,-19,{1:-60,250:-60,264:0,408:0,424:-60,545:-60,556:-4,606:-4,616:-60,1098:-60},hp=45,lp=900);bed(523824,0,-26,{1:-60,250:-60,264:0,408:0,424:-60,548:-60,556:0,606:0,616:-60,1098:-60},hp=120,lp=2200)
bed(653920,4,-22,{1:-60,650:-60,684:-6,720:0,757:-1,774:-12,832:-18,842:-60,1098:-60},hp=200,lp=5000)                                   # the hall
throb=lambda f,g,k=0: (pulse(f,g,k,.8),heart(f,g-2,k),sub(f,g-4,1,.5,'fx'))
drip=lambda f,g,k=0,sp=1.,pan=0.: cue((447910,221091,506546,401542)[k%4],f,g,sp=sp,pan=pan,fo=.04)
snap=lambda f,g,k=0,sp=1.,pan=0.,**q: cue((187354,180149)[k%2],f,g,(.55,9.5)[k%2],.2,sp=sp,pan=pan,fo=.06,**q)
tink=lambda f,g,sp=1.,pan=0.,**q: cue(568984,f,g,4.6,.5,sp=sp,lo=600,pan=pan,fo=.3,**q)
# ------------------------------------------------ S01 pop, rip, germs walk in (v2 hook)
import random;rg=random.Random(9)
creak(3,-10,2,1.25);cue(392624,5,-1.5,bus='hero',sp=1.12);cue(253956,5,-4,bus='hero',sp=.85);cue(103354,6,-6,1.86,.5,bus='hero',fo=.25,pan=-.2);cue(563315,7,-9,lo=120);sub(5,-3,2,.9);whoosh('sword',12,-12,1.15,(0,-.5))
whoosh('quick',17,-10,1.,(-.6,-.1));tink(21,-8,.9,-.1);wet(22,-11,1,1.1);creak(25,-9,0,1.1);creak(29,-8,3,1.25)
cue(876909,30,-11,19.0,.4,at='end',fi=.1,fo=.02);cue(383856,36,-4,14.95,.62,at=15.25,bus='hero',lo=120,fi=.02,fo=.12);cue(30931,36,-5,bus='hero');cue(530919,33,-4.5,0,.6,at='in',bus='hero',fo=.3);snap(42,-5,0,.9,bus='hero');sub(42,-3.5,2,1.2);whoosh('h2',47,-9,1.2,(0,-.5))
for k,f in enumerate((64,86,104,121)): throb(f,(-9.5,-8,-7,-6)[k],k)
SQ=(12.72,24.75,38.89,58.67,97.01,104.75,107.18,117.81,122.50,127.61,131.71)                 # real slime squishes, small and quick: many wet feet
f_=57.
for k in range(30): cue(680447,f_,-17+6.5*min(1,(f_-57)/50)+rg.uniform(-1.5,1.),SQ[k%11]-.07,.17,sp=rg.uniform(1.25,1.75),lo=220,fi=.01,fo=.07,pan=rg.uniform(-.7,.7));f_+=3.1*.975**k+rg.uniform(-.4,.4)
wet(98,-11,0,.9);wet(109,-10,6,.85);wet(118,-9,2,.9);cue(110218,130,-11,2.2,1.6,at='end',lo=220,fi=.7,fo=.02,bus='wh');whoosh('h1',127,-11,1.2,(.1,-.4))
# ------------------------------------------------ S02 the shoe takes the blame
whoosh('h3',139,-9,1.5);cue(320876,145,-9,13.1,.5,lo=120,bus='hero');cue(459964,147,-4.5,14.95,.4,bus='hero',lo=60,sp=.8);cue(531013,147,-7,5.7,.3,bus='hero',sp=.7);sub(147,-5,1,.9)
for k,f in enumerate((157,163,169)): cue(525267,f,-6.5,(7.80,8.66,9.47)[k],.26,sp=.95,lo=160,fi=.02,fo=.07,pan=.25);cue(187343,f,-15+k,sp=(.8,.9,.75)[k],pan=.25)
whoosh('h2',177,-9.5,1.1,(0,-.2));cue(320876,174,-12,13.1,.4,lo=150)
# ------------------------------------------------ S03 it was the bone
cue(632344,180,-13,0,1.5,at='in',fo=.8,sp=.9);whoosh('deep',186,-12,1.);cue(110218,195,-12,2.2,.9,at='end',lo=250,fi=.4,fo=.02,bus='wh');thud(196,-3,1.,sat=1.);sub(196,-4,3,1.5);cue(531013,196,-9,5.7,.3,sp=.62,bus='hero')
creak(214,-12,4,.8);whoosh('body',222,-12,1.3);cue(459964,227,0.,0,.35,at='in',bus='hero',lo=55,sp=.75);cue(640204,227,-4.5,bus='hero',sp=.9);sub(227,-4,2,1.1);cue(531013,229,-13,9.6,.2,sp=.7)
cue(554561,238,-9.5,6.3,.75,lo=180,fi=.1,fo=.2,sp=1.05);whoosh('h3',253,-7.5,1.2);whoosh('low',258,-11,.9,hi=1400)
# ------------------------------------------------ S04 threads bite, bone slides: each stroke a heavy drag, panned with the arrow
for k,f in enumerate((264,268,272,277)): cue((267713,119862)[k%2],f,-10.5-1.2*k,(1.50,.95)[k%2],.2,sp=(.9,1.,1.1,.95)[k],lo=200,fi=.01,fo=.06,pan=(-.4,.3,-.1,.4)[k])
wet(265,-13,0,.8)
ST=((300,316,1),(316,329,-1),(329,341,1),(341,353,-1),(353,366,1))
for k,(a,b,d) in enumerate(ST):
    f=(a+b)/2;cue(844329,f,-9.5+.9*k,(5.45,7.55,5.75,8.0,5.5)[k],.44,sp=(.80,.86,.84,.90,.95)[k],lo=55,hi=2600,fi=.12,fo=.14,pan=(-.45*d,.45*d));creak(f+1,-11.5+.9*k,k,.72+.05*k,pan=.2*d);wet(f,-15+.5*k,5,.75);sub(b,-12+k,1,.5,'fx')
# ------------------------------------------------ S05 stretch, hush, tear from the inside
cue(876909,371,-8.5,17.1,.75,at='end',sp=.8,fi=.2,fo=.02,bus='hero',env=[(0,-9),(.7,-2),(1,1)]);cue(596513,371,-11,11.6,.6,at='end',sp=.95,lo=150,fi=.2,fo=.02)
import random;rs=random.Random(4)
for k in range(9): snap(367.5+.8*k,-15+.8*k,k,1.25-.03*k,pan=rs.uniform(-.5,.5))
cue(530919,376,-2.5,0,.6,at='in',bus='hero',fo=.3);cue(30931,377,-4,bus='hero',sp=.85);cue(262583,376,-7,5.1,.5,bus='hero',sp=.85,lo=120,fo=.2);sub(376,-2.5,3,1.6);snap(375.5,-5,0,.8,bus='hero')
for k in range(10): snap(377+1.1*k,-12-.8*k,k,.85+.06*(k%4),pan=rs.uniform(-.6,.6))
cue(222363,387,-12,35.36,.3,sp=.7,lo=70);whoosh('deep',396,-13,.9,hi=1500)
for k,f in enumerate((393,407)): throb(f,-10-1.5*k,k)
whoosh('h1',418,-9,1.2);cue(554561,416,-13,22.3,.5,lo=250,sp=1.1)
# ------------------------------------------------ S06 fluid, cushion
for k in range(9): drip(431+2.6*k+rs.uniform(-.6,.6),-13.5+rs.uniform(-1.5,1.5),k,.75+.05*(k%5),rs.uniform(-.5,.5))
cue(434144,470,-9.5,1.55,2.1,at='end',lo=120,fi=.5,fo=.35,sp=.92,env=[(0,-8),(.6,0),(1,1)],bus='hero');cue(638628,456,-14,16.0,1.6,at='in',fi=.3,fo=.5);cue(876909,478,-13,17.1,.7,sp=.75,fi=.2,fo=.2);cue(355041,485,-13,23.0,.6,sp=.8,fo=.3)
whoosh('body',500,-9.5,1.1);cue(554561,503,-12,6.5,.4,lo=200);cue(876909,511,-8,17.3,.55,sp=.68,fi=.12,fo=.12,bus='hero');wet(509,-10,0,.75,bus='hero');sub(510,-7,1,.8);cue(355041,518,-6.5,23.0,.6,bus='hero',fo=.3,sp=1.1);whoosh('h2',522,-11,1.3)
# ------------------------------------------------ S07 new cells: tiny soft pops that climb
whoosh('low',549,-11,1.,hi=1500);cue(865358,556,-14,.5,1.6,at='in',sp=.8,lo=120,fo=.3)
CB_=[557+4.2*k*.97**k for k in range(16)]
for k,f in enumerate(CB_): drip(f,-14.5+rs.uniform(-1.5,1.),(2,3,0,2)[k%4],.62+.045*k,rs.uniform(-.5,.5))
cue(632344,562,-18,0,1.5,at='in',fo=.9);whoosh('trail',608,-13,1.1)
# ------------------------------------------------ S08 eighty-three people
whoosh('h3',634,-9.5,1.3);whoosh('long',668,-13,1.15);whoosh('h4',680,-10,1.)
for k in range(16): cue(854140,683+k,-15+.3*k,(11.95,12.39,11.33)[k%3],.09,sp=.9+.025*k,lo=700,fo=.03,pan=.1*(-1)**k)
thud(699,-2.5,1.,sat=1.);sub(699,-5,2,1.2);cue(439258,721,-9,12.75,1.2,at='in',lo=200,fi=.02,fo=.4,bus='hero')
for k in range(26): drip(718+1.05*k+rs.uniform(-.4,.4),-12.5-.12*k+rs.uniform(-1.5,1.5),(2,3,1,2)[k%4],.8+.35*rs.random(),rs.uniform(-.7,.7))
cue(253956,718.5,-7,sp=.9,bus='hero')
for k,f in enumerate((746,751.5,757)): cue(187343,f,-13.5-k,sp=(1.3,1.45,1.25)[k])
whoosh('h1',769,-7,1.2)
# ------------------------------------------------ S09 covered is quiet, bare hurts
cue(531013,778,-11,5.7,.3,sp=.75);wet(780,-14,1,1.,pan=-.4);cue(444791,786,-16,6.28,.2,sp=.9,pan=-.4)
cue(398274,799,-11.5,0,.8,at='in',lo=300,fo=.4,pan=.45)
for k,f in enumerate((799,812,825)): throb(f,(-6.5,-7,-8)[k],k)
whoosh('h2',838,-8.5,1.1,(.3,-.1))
# ------------------------------------------------ S10 swollen, then one tiny hole
cue(876909,846,-9,17.1,.8,sp=.62,fi=.2,fo=.25);wet(851,-11,0,.7)
for k,f in enumerate((870,884,898)): throb(f,(-7,-8,-9.5)[k],k)
whoosh('sword',900,-12,.8,(.5,.1));tink(927,-9.5,1.45,.1,bus='hero');cue(632344,926,-16,0,1.,at='in',fo=.6)
cue(401542,936,-4,bus='hero',sp=1.1);cue(103354,938,-12,3.14,.3,sp=1.1,fo=.2);cue(638628,942,-13,16.0,1.0,at='in',fi=.1,fo=.4);drip(950,-13,0,.8);drip(960,-15,1,.75);whoosh('sword',954,-14,1.,(0,.5))
# ------------------------------------------------ S11 don't
whoosh('quick',972,-11,.85,(.6,.1));tink(981,-9,.9,.15);creak(987,-9,1,1.1,bus='hero');creak(991,-9,3,1.2);cue(770121,996,-6,4.0,.4,lo=120,bus='hero',fi=.01,fo=.12);sub(996,-7,1,.7);whoosh('h2',999,-7,1.35,(.1,.8));tink(1003,-13,1.1,.5);wet(1001,-13,2,.9)
# ------------------------------------------------ S12 it's the bandage
cue(434144,1034,-14,1.6,1.2,sp=.85,lo=120,fi=.3,fo=.4);cue(876909,1040,-14,17.1,.6,sp=.7,fi=.15,fo=.2);whoosh('long',1044,-15,1.3)
cue(383856,1067,-8,2.0,.5,at='end',lo=250,fi=.04,fo=.03,bus='hero');thud(1067,-3,1.,sat=1.);sub(1067,-4,2,1.2);cue(320876,1073,-10,13.1,.4,lo=150);cue(770121,1080,-7,2.6,.4,lo=140,fi=.01,fo=.12,bus='hero')
whoosh('sword',1090,-11,.85,(-.6,-.1));cue(383856,1096,-11,3.2,.45,at='end',lo=250,sp=1.1,fi=.05,fo=.05);cue(876909,1099,-13,19.0,.5,at='end',fi=.2,fo=.02)
# ------------------------------------------------ space
# ------------------------------------------------ v3: a whoosh on EVERY camera move (user 2026-12-19 "whoosh on each camera movement")
# peaks measured from the camera key tables (cam_keys.py -> speed %/frame); these moves had none. Level by speed, slower = airier.
CAMWH=((36,'h2',-10.5,1.3,(-.3,.2)),(62,'air',-12.5,.9,(.3,-.2)),(108,'trail',-13,1.,(-.2,.3)),(311,'air',-14,.8,(0,0)),(363,'body',-10.5,1.2,(.2,-.2)),
       (572,'by',-13.5,1.,(-.3,.2)),(650,'h3',-7,1.15,(-.2,.3)),(852,'quick',-11,1.,(.3,-.2)),(1029,'trail',-12.5,.9,(.2,-.3)))
for f,n,g,sp,pn in CAMWH: whoosh(n,f,g,sp,pn)
whoosh('deep',652,-12,1.)                                                        # weight under the biggest move without one (pull-out to the 83 crowd)
def wetsend(x,i,g,lo,hi):
    h=safe(rd(P(i)));k=int(np.argmax(abs(h).sum(1)));h=h[k+int(.004*SR):k+int(1.2*SR)].copy();h*=np.linspace(1,0,len(h))[:,None]**2;y=np.stack([fftconvolve(x[:,c],h[:,c])[:NS] for c in(0,1)],1);y=flt(flt(y,'high',lo),'low',hi);return y*rms(x)/(rms(y)+1e-12)*db(g)
gate=lambda a,b:np.interp(FR,a,b)[:,None];dry=B['fx']+B['hero'];OUTS=gate([1,252,264,412,426,548,556,606,616,1098],[1,1,0,0,1,1,0,0,1,1]);INS=1-OUTS
sp_=wetsend(dry*OUTS,797840,-14,250,6500)+wetsend(dry*INS,465296,-9,120,1700)
def carve(x,d,lo=900,hi=5000): b=flt(x,'band',[lo,hi]);return x-b*(1-db(-d*act))[:,None]
EMO=np.interp(FR,[1,13,28,37,52,122,147,196,227,262,300,366,371,374,376,390,424,470,510,540,600,640,699,722,760,799,832,870,925,931,936,950,987,992,996,1010,1050,1067,1085,1098],[2,0,.5,2,-.5,1,.5,.5,.5,0,0,.5,-3,-3,1.5,-1,-1,0,.5,-1,-1,-1,1,.5,-1,.5,-1,0,-2,-6,1,-1.5,0,-1,1,-1.5,-1,1.5,-1,1])
E=db(EMO)[:,None];K=dict(fx=float(os.environ.get('K_FX',-4.5)),wh=float(os.environ.get('K_WH',-3.5)),hero=float(os.environ.get('K_HERO',-3.5)),mu=float(os.environ.get('K_MU',0)),amb=float(os.environ.get('K_AMB',0)))
st=dict(fx=carve(B['fx'],10)*db(-1.5*act)[:,None]*E*db(K['fx']),whoosh=carve(B['wh'],4)*E*db(K['wh']),hero=carve(B['hero'],3)*E*db(K['hero']),space=carve(sp_,9,400,5000)*E,amb=B['amb']*db(3-6*act)[:,None]*db(K['amb']),music=mu*db(K['mu']))
# v3: every camera move's whoosh is set against the rest of the mix (they sat 15-29 dB under it in v2 = inaudible).
# Target whoosh-vs-rest in a -0.3..+0.2 s window at each move's speed peak: -8 dB for slow drifts up to -2.5 dB for whips.
import json as _j
from scipy.signal import find_peaks as _fp
_k=np.array(_j.load(open('_temp/bl_wh/keys.json')));_pk,_pr=_fp(_k,height=.75,prominence=.35,distance=8);WHG=[]
_rest=sum(v for n,v in st.items() if n!='whoosh')+vo
for _p,_h in zip(_pk,_pr['peak_heights']):
    _c=int(_p/30*SR);_a,_b=max(0,_c-int(.3*SR)),_c+int(.2*SR);_r=lambda x:np.sqrt(np.mean(x[_a:_b]**2))+1e-9
    _t=-8.+5.5*float(np.clip((_h-.8)/8.,0,1));_g=float(np.clip(_t-20*np.log10(_r(st['whoosh'])/_r(_rest)),0,22))
    _c0,_c1=max(0,_c-int(.6*SR)),_c+int(.6*SR);_ph=flt(st['whoosh'][_c0:_c1].mean(1),'band',[300,7000]);_pk_=20*np.log10(ste(_ph,2400).max()/VR);_sp=act[_c0:_c1].max()>.5
    _g=min(_g,(-2. if _sp else 1.)-_pk_);WHG.append((_p+1,_h,max(0.,_g)))      # never above voice-2 dB (phone band) while someone talks
_fx=[1]+[f for f,_,_ in WHG]+[NF];_gx=[WHG[0][2]]+[g for _,_,g in WHG]+[WHG[-1][2]]
_env=db(np.interp(FR,_fx,_gx,))[:,None];st['whoosh']=st['whoosh']*_env
_w=carve(B['wh'],4)*E*db(K['wh'])*_env;st['whoosh']=carve(_w,3,900,4500)       # extra 3 dB carve under the voice keeps words clear
print('WHOOSH gains',' '.join(f'f{f}:{g:+.0f}' for f,_,g in WHG))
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
w=ph(st['fx']+st['whoosh']+st['hero']+st['space']);print(f'ALL SFX speaking {20*np.log10(rms(w[a])/vr):.1f}  gaps {20*np.log10(rms(w[act<.1])/vr):.1f}')
