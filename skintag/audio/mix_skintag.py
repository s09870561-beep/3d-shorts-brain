"""Skin tag sound mix. Real CC0 recordings only, every cue locked to a frame of the animation. python skintag/audio/mix_skintag.py OUT.wav
Levels are dB re the voice's speech level; project taste (stitches v4/v5): effects sit well under the voice, hero hits about level with it."""
import sys,subprocess,numpy as np,json
from scipy.signal import butter,sosfiltfilt,resample_poly
from scipy.ndimage import uniform_filter1d,maximum_filter1d,minimum_filter1d
SR=48000;NF=931;NS=int(round(NF/30*SR));D='assets/skintag/sfx/';OUT=sys.argv[1]
S=lambda f:int(round((f-1)/30*SR));C={}
def rd(p,ch=2):
    if p not in C: C[p]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    return C[p]
def flt(x,t,f): return sosfiltfilt(butter(2,f,t,fs=SR,output='sos'),x,axis=0)
rms=lambda x:np.sqrt(np.mean(np.square(x))+1e-15);db=lambda g:10**(g/20)
def ste(x,n=2400): return np.sqrt(uniform_filter1d(np.square(x).mean(1) if x.ndim>1 else np.square(x),n)+1e-15)
vo=rd('skintag/skintag_vo_LOCKED.wav')[:NS];vo=np.pad(vo,((0,NS-len(vo)),(0,0)));e=ste(vo,4800);act=e>e.max()*.06;VR=rms(vo[act]);act=uniform_filter1d(maximum_filter1d(act.astype(float),int(.12*SR)),int(.08*SR))
B={k:np.zeros((NS,2)) for k in('hero','fx','wh','amb')}
def cue(i,f,g,a=0.,d=None,at='pk',bus='fx',sp=1.,lo=None,hi=None,fi=.004,fo=.08,pan=0.,sat=0.,env=None,wrap=False):
    """i=file id, f=frame, g=dB re voice, a/d=source window in s, at='pk' puts the loudest 10 ms on the frame, 'in' starts there"""
    x=rd(D+str(i)+'.mp3');x=x[int(a*SR):int((a+d)*SR) if d else None].copy()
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
# ---- S01-S02 rip 1
whoosh(3,-13,1.3,False);cue(568984,6,-9,4.40,.6,sp=1.0,bus='hero',fo=.2);cue(876909,10,-15,17.1,1.0,at='in',sp=1.15,fi=.1,fo=.1,env=[(0,-8),(1,0)]);cue(444750,22,-17,7.7,.7,at='in',fi=.05)
cue(530919,34,-3.5,0,.7,at='in',bus='hero',fo=.3);cue(30931,35,-5,bus='hero');cue(388020,34,-6,bus='hero');cue(754421,34,-4,0,1.6,at='in',hi=170,bus='hero',fo=1.2);cue(649982,42,-15)
cue(546279,74,-19,bus='fx');cue(533146,83,-13,bus='fx')
whoosh(110,-8,1.0);cue(523978,114,-8,bus='wh',fo=.5)
# ---- S03-S04 giant world: hairs sliding past, quick push
whoosh(146,-17,1.4,False,-.4);whoosh(170,-16,1.3,False,.4);whoosh(200,-12,1.5,False,.2);whoosh(209,-9,1.15);cue(685253,233,-21,.6,1.4,at='in',lo=500,fi=.1,fo=.5)
# ---- S05-S06 cut face, pulse, nerves
whoosh(268,-11,.9);cue(575333,266,-13,3.3,1.0,at='in',sp=.8,fi=.12,fo=.3);cue(649982,279,-14)
for k,f in enumerate(range(295,445,21)): beat(f,-10 if f<399 else -14,k)
whoosh(356,-12,.85);cue(398274,372,-13,0,.9,at='in',lo=300,fo=.6);cue(341617,374,-25,4,1.4,at='in',lo=200,fi=.2,fo=.7)
# ---- S07 giant tweezers, struggle, snap
whoosh(402,-9,1.1);cue(568984,406,-6,4.40,.8,sp=.55,bus='hero',fo=.3);cue(754420,406,-9,0,1.2,at='in',hi=160,bus='hero',fo=.9)
cue(876909,411,-11,17.1,.9,at='in',sp=.72,fi=.06,fo=.25,env=[(0,-8),(.6,0),(1,-6)]);cue(444750,419,-15,7.8,.7,at='in',sp=.8)
cue(876909,441,-13,19.6,.8,at='in',sp=.8,fi=.08,fo=.08,env=[(0,-9),(1,0)]);cue(351373,453,-8,bus='hero');cue(568984,461,-11,4.45,.5,sp=.6,bus='fx')
cue(876909,462,-8,19.4,1.0,at='in',sp=.70,fi=.1,fo=.02,env=[(0,-12),(1,0)]);cue(530919,470,-12,.3,.6,at='in',sp=.7,fi=.1,fo=.1)
cue(355041,482,-2.5,23.0,.6,bus='hero',fo=.3);cue(574752,482,-3,4.55,.4,bus='hero');cue(414296,484,-7,1.2,1.0,hi=3500,bus='hero',fo=.6);cue(754422,482,-2,0,2.2,at='in',hi=180,bus='hero',fo=1.8)
whoosh(487,-11,1.5,False);cue(649982,493,-12,sp=.8)
# ---- S08 blood wells up in three pulses
for k,(f,g) in enumerate(((515,-8),(536,-10),(557,-13))): beat(f,g,k);cue(315915,f-2,g-3,[11.2,16.0,19.9][k],.8,at='in',sp=1.1,lo=90,fi=.05,fo=.3)
cue(522159,517,-13,at='in');cue(638628,522,-21,16.0,2.6,at='in',fi=.4,fo=.8)
# ---- S09 bacteria: many small legs, growing
cue(634746,602,-15,24,2.7,at='in',lo=250,fi=.8,fo=.5,env=[(0,-8),(.6,0),(1,-2)]);cue(250540,612,-16,12.3,2.2,at='in',lo=300,fi=.3,fo=.5);cue(575333,645,-17,21.0,1.2,at='in',sp=.85,fi=.1,fo=.4)
# ---- S10-S11 spin out, doctor, freeze
whoosh(684,-7,.95);cue(523978,688,-9,bus='wh',fo=.5);whoosh(701,-14,1.4,False,.4)
cue(516815,721,-9,.72,1.7,at='in',lo=180,fi=.02,fo=.7,env=[(0,0),(.35,-3),(1,-8)]);cue(347943,727,-15,1.0,1.4,at='in',lo=200,fi=.2,fo=.5)
cue(452645,737,-12,2.8,1.5,at='in',lo=250,fi=.05,fo=.5);cue(685253,751,-10,bus='fx',fo=.8);whoosh(774,-12,.8)
# ---- S12 inside: one weak beat, then nothing
beat(786,-8,0,700);cue(735401,799,-9,23.0,.7,lo=90,bus='hero',fo=.4);cue(754420,800,-10,0,1.6,at='in',hi=140,bus='hero',fo=1.3)
# ---- S13-S14 dark, weeks, falls, back to the start
whoosh(828,-10,1.0);cue(754420,848,-12,0,1.4,at='in',hi=150,bus='hero',fo=1.1);cue(452645,852,-21,4.7,1.2,at='in',sp=.8,lo=300,fi=.2,fo=.5)
whoosh(882,-15,1.1,False,-.3);whoosh(893,-15,1.2,False,.3);cue(388020,905,-10,bus='hero');cue(388020,909,-12,sp=.5,hi=900);cue(388020,913,-18,sp=.6,hi=900)
whoosh(920,-13,1.2,False);cue(568984,928,-17,4.45,.4)
# room tone, looped
r=rd(D+'744447.mp3')[10*SR:10*SR+NS+SR].copy();q=np.linspace(0,1,SR)[:,None];r[:SR]=r[:SR]*q+r[NS:NS+SR]*(1-q);B['amb']=r[:NS]*VR*db(-30)/rms(r[:NS])
# music: 16 bars at 120 bpm squeezed to exactly the film, so the end runs into the start
sp=32/(NF/30);m=subprocess.run(['ffmpeg','-v','error','-ss','16','-t','33.2','-i',D+'868504.mp3','-af',f'atempo={sp:.6f}','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;m=np.frombuffer(m,np.float32).reshape(-1,2).astype(float);X=int(.6*SR);q=np.linspace(0,1,X)[:,None];mu=m[:NS].copy();t=m[NS:NS+X];mu[:len(t)]=mu[:len(t)]*q[:len(t)]+t*(1-q[:len(t)])
mu=flt(mu,'high',40);lowp=flt(mu,'low',320);F=np.arange(NS)/SR*30+1
ride=np.interp(F,[1,28,33.5,34,40,100,262,290,398,462,470,498,512,566,590,676,690,721,778,784,826,830,896,904,905,910,931],[0,0,-30,-30,-2,0,-1,0,0,-3,-40,-40,-5,-3,-1,0,1,0,0,-3,-3,0,0,-6,-12,-1,0]);ins=np.clip(np.interp(F,[780,786,822,830],[0,1,1,0]),0,1)[:,None];mu=mu*(1-ins)+lowp*ins*1.1
mu*=VR*db(-10.5)/rms(mu);hi_=flt(mu,'high',280);mu=(mu-hi_)*db(-2.5*act)[:,None]+hi_*db(-7*act)[:,None];mu*=db(ride)[:,None]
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
mo=y.mean(1);print('mono fold-down loss dB at f34, f482:',[round(20*np.log10(rms(mo[S(f):S(f+8)])/rms(y[S(f):S(f+8)])),1) for f in(34,482)])
