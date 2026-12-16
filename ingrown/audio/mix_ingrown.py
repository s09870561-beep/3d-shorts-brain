"""Ingrown hair sound mix. Real CC0 recordings only, every cue locked to a frame of the animation. python ingrown/audio/mix_ingrown.py OUT.wav
Levels are dB re the voice's speech level; project taste (stitches v4/v5): effects sit well under the voice, hero hits about level with it."""
import sys,subprocess,numpy as np,json
from scipy.signal import butter,sosfiltfilt,resample_poly
from scipy.ndimage import uniform_filter1d,maximum_filter1d,minimum_filter1d
SR=48000;NF=925;NS=int(round(NF/30*SR));D='assets/skintag/sfx/';D2='assets/ingrown/sfx/';OUT=sys.argv[1]
S=lambda f:int(round((f-1)/30*SR));C={}
def rd(p,ch=2):
    if p not in C: C[p]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
    return C[p]
def flt(x,t,f): return sosfiltfilt(butter(2,f,t,fs=SR,output='sos'),x,axis=0)
rms=lambda x:np.sqrt(np.mean(np.square(x))+1e-15);db=lambda g:10**(g/20)
def ste(x,n=2400): return np.sqrt(uniform_filter1d(np.square(x).mean(1) if x.ndim>1 else np.square(x),n)+1e-15)
vo=rd('ingrown/ingrown_vo_LOCKED.wav')[:NS];vo=np.pad(vo,((0,NS-len(vo)),(0,0)));e=ste(vo,4800);act=e>e.max()*.06;VR=rms(vo[act]);act=uniform_filter1d(maximum_filter1d(act.astype(float),int(.12*SR)),int(.08*SR))
B={k:np.zeros((NS,2)) for k in('hero','fx','wh','amb')}
import os
P=lambda i:(D2 if os.path.exists(D2+str(i)+'.mp3') else D)+str(i)+'.mp3'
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
# ---- S01 the shave: blade scrapes in, slices the hair on "hair", hairs fly, razor leaves
cue(68081,1,-8,.74,.50,at='in',bus='hero',fi=.01,fo=.12);whoosh(9,-13,1.2,False,-.2)
cue(734350,15,-6,33.30,.25,bus='hero');cue(452570,15,-3.5,bus='hero');cue(107589,14,-11,.0,.8,at='in',bus='hero',sp=1.15,fo=.4);cue(754421,15,-7,0,1.2,at='in',hi=170,bus='hero',fo=.9)
cue(68081,19,-11,9.22,.46,at='in',fo=.2);whoosh(26,-8,1.1);whoosh(22,-17,1.6,False,.4);whoosh(31,-18,1.5,False,-.4)
# ---- S02 the spear, glint on the point
whoosh(54,-15,1.0);cue(632344,87,-15,0,2.2,at='in',fo=1.2)
# ---- S03 pull back, stubble pops up in a wave
whoosh(119,-11,1.1);cue(760512,133,-15,.60,1.3,at='in',fi=.02,fo=.4)
for k,f in enumerate((134,137,139,142,144,147,150)): cue(447910,f,-13-abs(k-3)*.8,sp=(.8,1.,.9,1.15,.85,1.25,1.05)[k],pan=(-.3,.3,-.1,.2,-.35,.35,0)[k])
# ---- S04 the curly hair bends over
cue(506665,176,-13,0,.8,at='in',sp=.9,fo=.2);cue(876909,186,-16,17.1,.9,at='in',sp=.95,fi=.1,fo=.2);cue(506665,198,-14,0,.7,at='in',sp=.75,fo=.2)
# ---- S05 the stab, then the skin opens
whoosh(221,-10,1.5,False);cue(385966,225,-2.5,bus='hero',lo=70);cue(395373,225,-10,.15,.35,bus='hero');cue(754421,225,-3,0,1.6,at='in',hi=170,bus='hero',fo=1.2);cue(649982,227,-9,bus='fx')
whoosh(251,-9,.9);cue(575333,244,-13,3.3,1.0,at='in',sp=.8,fi=.1,fo=.3)
# ---- S06 the body attacks
cue(250540,288,-14,12.3,1.9,at='in',lo=300,fi=.25,fo=.5)
for k,f in enumerate((296,299,301,304,306,309,311,314,318)): cue(447910,f,-12-.5*k,sp=(.55,.7,.6,.8,.65,.9,.7,.6,.75)[k],pan=(-.4,.4,-.2,.3,0,-.3,.4,.1,-.1)[k])
cue(575333,310,-14,21.0,.9,at='in',sp=.9,fi=.08,fo=.3)
# ---- S07 swells, turns red, closes over it
cue(876909,348,-11,17.1,.7,at='in',sp=.72,fi=.05,fo=.2);cue(754420,354,-10,0,1.2,at='in',hi=160,bus='hero',fo=.9)
beat(381,-9,0);beat(395,-10,1);cue(575333,401,-11,3.3,.7,at='in',sp=.7,fi=.05,fo=.2);cue(754422,412,-8,0,1.3,at='in',hi=170,bus='hero',fo=1.)
# ---- S08 the name
whoosh(444,-13,.9);cue(754421,459,-6,0,1.5,at='in',hi=170,bus='hero',fo=1.1);cue(632344,460,-18,0,1.4,at='in',fo=.8)
# ---- S09 tweezers, rip
whoosh(488,-11,1.2);cue(568984,497,-6,4.40,.6,sp=.8,bus='hero',fo=.25);cue(444750,498,-13,7.8,.25,at='in',fo=.04)
cue(530919,502,-4,0,.6,at='in',bus='hero',fo=.3);cue(30931,502,-6,bus='hero');cue(17184,502,-4.5,2.10,.3,bus='hero');cue(754421,502,-3.5,0,1.6,at='in',hi=170,bus='hero',fo=1.2);whoosh(509,-10,1.3)
cue(649982,512,-15);cue(575333,521,-16,21.0,.6,at='in',fi=.05,fo=.2)
cue(546279,541,-16,bus='fx')
# ---- S10 but if it snaps
whoosh(574,-8,1.0);cue(452570,582,-3,bus='hero',sp=.8);cue(574752,582,-4,4.55,.4,bus='hero');cue(754422,582,-3,0,2.0,at='in',hi=180,bus='hero',fo=1.6)
cue(634746,622,-15,24,1.5,at='in',lo=250,fi=.3,fo=.4)
for k,f in enumerate((629,633,637,641)): cue(447910,f,-13,sp=(.6,.75,.65,.8)[k],pan=(-.3,.3,-.1,.2)[k])
for k,(f,g) in enumerate(((647,-9),(658,-8),(670,-6.5))): beat(f,g,k);cue(876909,f-2,g-5,17.1,.3,at='in',sp=.72,fi=.03,fo=.1)
# ---- S11 hair wipe, needle, tip springs free
whoosh(694,-6,1.0);cue(107589,716,-10,0,.8,at='in',sp=1.3,fo=.4);whoosh(722,-14,1.4,False,.3)
cue(876909,742,-13,19.4,.85,at='in',sp=.95,fi=.08,fo=.05,env=[(0,-9),(1,0)]);cue(506665,752,-16,0,.5,at='in',sp=1.1)
cue(355041,769,-5,23.0,.5,bus='hero',fo=.3);cue(873218,769,-6,.03,1.0,at='in',sp=1.5,lo=110,bus='hero',fo=.6);cue(447910,769,-8,bus='hero');whoosh(771,-13,1.6,False)
# ---- S12 razor is put down, the hair grows out
whoosh(796,-15,1.3,False,.3);whoosh(808,-11,1.1);cue(537752,813,-7,1.60,.55,bus='hero',fo=.3);cue(640204,813,-7,bus='hero')
cue(632344,836,-21,0,2.0,at='in',fo=1.2);cue(760512,846,-13,4.0,1.1,at='in',fi=.04,fo=.4);cue(506665,852,-15,0,.8,at='in',sp=1.15,fo=.3)
# ---- S13 until you shave again: the razor lifts and runs straight into frame 1
cue(107589,892,-13,0,.8,at='in',sp=1.1,fo=.4);whoosh(900,-11,1.1);whoosh(912,-9,1.2)
cue(68081,914,-9,.74,.40,at='in',bus='hero',fi=.15,fo=.02,env=[(0,-9),(1,0)])
# room tone, looped
r=rd(D+'744447.mp3')[10*SR:10*SR+NS+SR].copy();q=np.linspace(0,1,SR)[:,None];r[:SR]=r[:SR]*q+r[NS:NS+SR]*(1-q);B['amb']=r[:NS]*VR*db(-30)/rms(r[:NS])
# music: 11 bars (44 beats) fitted to exactly the film, so the end runs into the start
exec(open('ingrown/audio/music_fit.txt').read());sp=BPM/BPM_T
m=subprocess.run(['ffmpeg','-v','error','-ss',f'{T0:.4f}','-t','34','-i',P('865215'),'-af',f'atempo={1/sp:.6f}','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout;m=np.frombuffer(m,np.float32).reshape(-1,2).astype(float);X=int(.35*SR);q=np.linspace(0,1,X)[:,None];mu=m[:NS].copy();t=m[NS:NS+X];mu[:len(t)]=mu[:len(t)]*np.sqrt(q[:len(t)])+t*np.sqrt(1-q[:len(t)])
mu=flt(mu,'high',40);lowp=flt(mu,'low',320);F=np.arange(NS)/SR*30+1
ride=np.interp(F,[1,212,221,224,232,290,480,496,500,512,536,560,570,579,581,594,612,670,690,700,762,767,769,778,925],[0,0,-6,-30,-2,0,-1,-6,-36,-6,1.5,1.5,-4,-24,-36,-14,-5,-2,0,0,-3,-14,-14,0,0]);ins=np.clip(np.interp(F,[578,584,618,632],[0,1,1,0]),0,1)[:,None];mu=mu*(1-ins)+lowp*ins*1.1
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
