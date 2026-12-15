# mix2.py : rough preview sound, all synthesised (no downloaded recordings). Voice = the locked take, untouched. Writes splinter/audio/splinter_mix_preview_v2.wav
import numpy as np, soundfile as sf, subprocess, re, os
from scipy.signal import butter, sosfilt, sosfiltfilt, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
SR=48000; NF=1078; NS=int(round(NF/30*SR)); RT="D:/3d shorts/splinter/"; rg=np.random.default_rng(7); pi=np.pi
vo,s0=sf.read(RT+"splinter_vo_v2_LOCKED.wav"); assert s0==SR; vo=vo if vo.ndim==1 else vo[:,0]; vo=np.pad(vo,(0,max(0,NS-len(vo))))[:NS]
T=lambda f:(f-1)/30.; S=lambda f:int(round(T(f)*SR))
sfx=np.zeros((NS+SR*3,2)); mus=np.zeros((NS,2)); tt=np.arange(NS)/SR
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,min(hi,23000)],"band",fs=SR,output="sos"),x,axis=0)
def lp(x,h,o=2): return sosfilt(butter(o,h,"low",fs=SR,output="sos"),x,axis=0)
def hp(x,h,o=2): return sosfilt(butter(o,h,"high",fs=SR,output="sos"),x,axis=0)
noi=lambda d:rg.standard_normal(int(d*SR)); tm=lambda d:np.arange(int(d*SR))/SR
def nrm(x): return x/(np.abs(x).max()+1e-9)
def put(f,x,db,pan=0.):
    i=S(f); n=min(len(x),len(sfx)-i); g=10**(db/20); sfx[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*pi/4)*1.2; sfx[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*pi/4)*1.2
def env(d,a,r): t=tm(d); return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
def dec(d,k,a=.002): t=tm(d); return np.clip(t/a,0,1)*np.exp(-t*k)*np.clip((d-t)/.01,0,1)
def sweep(f0,f1,d,c=1.): t=tm(d)/d; return np.sin(2*pi*np.cumsum(f0+(f1-f0)*t**c)/SR)
def boom(f0=70,f1=34,d=1.,k=4.): return nrm(np.tanh(1.6*sweep(f0,f1,d,.4)*dec(d,k,.004))+.25*lp(noi(d),180)*dec(d,k*2))
def whoosh(d,lo,hi,pk=.6):
    t=tm(d)/d; n=noi(d); a=bp(n,lo,lo*2.5); b=bp(n,hi/2.5,hi); e=np.where(t<pk,(t/pk)**2,((1-t)/(1-pk))**1.5); return nrm((a*(1-e)+b*e)*e)
def crack(d=.12,fr=(900,2300,4100)): t=tm(d); x=sum(np.sin(2*pi*q*t+i)*np.exp(-t*(60+30*i)) for i,q in enumerate(fr)); return nrm(nrm(hp(noi(d),1500))*np.exp(-t*110)+.6*x)
def grains(d,n,lo,hi,k=180,shape=None):
    """many small clicks: wood fibres, fizz, crackle"""
    o=np.zeros(int(d*SR)+4000); u=rg.random(n) if shape is None else shape(rg.random(n))
    for q in u: L=int(SR*.02); i=int(q*d*SR); fr=rg.uniform(lo,hi); t=np.arange(L)/SR; o[i:i+L]+=rg.uniform(.2,1)*np.sin(2*pi*fr*t+rg.uniform(0,6))*np.exp(-t*k)
    return nrm(o)
def squelch(d=.35,f0=260,f1=700,n=7):
    """wet: short rising bubbles on soft low noise"""
    o=.35*nrm(bp(noi(d),150,900))*env(d,.02,d*.6)
    for _ in range(n): L=rg.uniform(.03,.09); i=int(rg.random()*(d-L)*SR*.9); b=sweep(rg.uniform(f0*.7,f0*1.3),rg.uniform(f1*.7,f1*1.3),L,1.6)*env(L,.004,L*.5); o[i:i+len(b)]+=b*rg.uniform(.3,.8)
    return nrm(lp(o,2600))
def plop(f0=300,f1=900,d=.09): return nrm(sweep(f0,f1,d,1.8)*dec(d,28))
def thump(): return nrm(sweep(78,42,.22,.5)*dec(.22,17,.006))
def stretch(d,f0,f1):
    """rubbery creak under tension"""
    t=tm(d)/d; f=f0+(f1-f0)*t**1.5; f=f*(1+.05*np.interp(t,np.linspace(0,1,40),rg.standard_normal(40))); ph=np.cumsum(f)/SR; saw=2*(ph%1)-1; gate=np.interp(t,np.linspace(0,1,60),rg.random(60)**1.5); return nrm(bp(saw,250,1900)*gate*env(d,.05,.08))
# ---- effects, frame numbers from the shot table
put(8,nrm(bp(noi(.62),700,3800)*(.5+.5*np.interp(tm(.62),np.linspace(0,.62,40),rg.random(40)))*env(.62,.12,.06)),-25)            # finger drags along the plank
put(23,nrm(lp(noi(.08),500)*dec(.08,50)),-19); put(24,grains(.42,30,900,3000,200,lambda u:u**.6),-25); put(34,nrm(squelch(.2,200,420,3)),-18); put(34,boom(95,50,.3,12),-15)
put(41,crack(),-9); put(41,boom(110,48,.5,9),-11); put(43,grains(.25,14,1500,4500,220),-24)
put(60,whoosh(.7,120,1400,.45),-22); put(86,whoosh(.55,200,2400,.5),-27)
for f,d in((105,-19),(107,-16),(117,-17)): t=tm(.35); put(f,nrm(sum(np.sin(2*pi*q*t)*np.exp(-t*k) for q,k in((2310,16),(3870,22),(6120,34)))*np.clip(t/.001,0,1)),d,.25)     # tweezers
put(117,nrm(lp(noi(.05),900)*dec(.05,60)),-22)
for f in(136,143,156,163,174,181): put(f,thump(),-11 if f in(136,156,174) else -15)
put(176,boom(60,30,1.1,3.2),-11); put(178,whoosh(.62,90,1800,.85),-14); put(186,nrm(lp(noi(.9),420)*env(.9,.1,.5)),-18)
put(204,squelch(.3,260,620,6),-15); put(208,plop(220,760,.12),-11); put(217,squelch(.2,180,400,3),-19)
for i in range(46): f=219+rg.random()**.8*44; put(f,plop(rg.uniform(160,420),rg.uniform(350,900),rg.uniform(.04,.08)),rg.uniform(-30,-22),rg.uniform(-.9,.9))
put(214,whoosh(1.3,110,900,.6),-21); put(249,squelch(.4,180,460,8),-13); put(252,boom(90,44,.5,8),-11); put(254,nrm(bp(noi(.16),500,2500)*dec(.16,22)),-24)
put(272,whoosh(1.5,70,700,.65),-18); put(297,boom(52,27,2.6,1.5),-10); put(319,boom(64,30,1.5,2.6),-11)
d=1.07; t=tm(d); put(367,nrm((sweep(180,760,d,1.7)+.5*sweep(271,1143,d,1.7))*(t/d)**1.6*(.7+.3*np.sin(2*pi*(6+16*t/d)*t))*env(d,.05,.012)),-20); put(367,grains(d,120,1800,6000,260,lambda u:u**.5),-27)
put(411,boom(120,36,.9,5),-8); put(411,nrm(hp(noi(.7),1200)*dec(.7,6,.004)),-17); put(412,squelch(.4,300,900,9),-16)
put(418,nrm(hp(noi(1.1),3000)*env(1.1,.1,.8)),-31)                                                                              # fizz fades on the wood: nothing happens
for f in(428,441,449,458,466): put(f,plop(rg.uniform(500,800),rg.uniform(1100,1700),.06),-22,rg.uniform(-.3,.3))
put(493,plop(360,1200,.1),-13); d=1.35; put(493,nrm(hp(noi(d),2600)*(.4+.6*np.interp(tm(d),np.linspace(0,d,90),rg.random(90)))*env(d,.06,.35)),-25); put(495,grains(1.2,170,1500,5200,320),-27)
put(500,stretch(.62,190,90),-22); put(519,nrm(squelch(.3,420,160,5)),-12); put(519,boom(90,45,.4,9),-13); put(527,squelch(.3,300,140,5),-18,.5)
put(550,nrm(sweep(620,70,.42,.5)*env(.42,.01,.2)),-17); put(552,boom(58,30,1.2,3.),-11)
for i in range(58): f=570+rg.random()*68; put(f,nrm(lp(noi(.12),rg.uniform(160,420))*dec(.12,28)),rg.uniform(-25,-17),rg.uniform(-.8,.8))
put(643,boom(85,40,.6,7),-11); put(643,squelch(.18,200,360,3),-17)
put(677,squelch(.5,130,420,13),-8); put(677,boom(72,36,.6,6),-9); put(684,squelch(.6,150,380,9),-17); put(697,squelch(.5,120,300,7),-20)
for f in(712,724,738,748): put(f,squelch(.4,110,260,6),-22)
put(738,stretch(.85,70,130),-23); put(755,boom(60,40,.8,5),-13)
put(778,stretch(1.,90,200),-21); put(797,thump(),-13); put(806,stretch(.95,140,330),-18); put(823,thump(),-11); put(833,thump(),-13)
put(854,nrm(bp(noi(.14),500,4200)*dec(.14,24)),-14); put(854,stretch(.14,420,180),-18); put(859,plop(150,620,.14),-6); put(859,boom(105,42,.6,7),-9); put(860,squelch(.55,160,520,12),-11)
put(876,squelch(.7,140,340,9),-19); put(896,squelch(.7,170,420,12),-14); put(900,nrm(bp(noi(.5),300,1500)*env(.5,.1,.2)),-25); put(914,plop(200,700,.1),-14); put(922,nrm(lp(noi(.12),700)*dec(.12,30)),-11); put(922,squelch(.25,150,300,4),-15)
put(936,whoosh(.5,120,900,.8),-21); put(947,squelch(.3,140,460,6),-12); put(950,nrm(lp(noi(.9),350)*env(.9,.08,.6)),-17)
put(960,whoosh(.9,80,500,.6),-24); put(984,boom(50,29,1.9,2.),-11)
for i in range(10): f=1004+i*4.1+3; t=tm(.16); k=2**(i*1.5/12); put(f,nrm((np.sin(2*pi*420*k*t)+.4*np.sin(2*pi*1170*k*t))*np.exp(-t*34)*np.clip(t/.001,0,1)+.3*nrm(hp(noi(.16),1800))*np.exp(-t*160)),-19+i*.5)
put(1045,boom(62,32,1.,3.6),-11); put(1047,whoosh(.55,150,2200,.8),-19); put(1063,nrm(bp(noi(.5),700,3800)*env(.5,.12,.1)),-27)
sfx=sfx[:NS]
# short wet room
ir=noi(.9)*np.exp(-tm(.9)*7.); ir2=noi(.9)*np.exp(-tm(.9)*7.); from scipy.signal import fftconvolve
rv=np.stack([fftconvolve(hp(sfx[:,0],180),lp(ir,3200))[:NS],fftconvolve(hp(sfx[:,1],180),lp(ir2,3200))[:NS]],1); sfx=sfx+rv*(.10*np.abs(sfx).max()/np.abs(rv).max()*2.2)
# ---- music: low drone, slow pulse, a few held notes; sections follow the story
def note(h,a,b,db,kind="pad",at=.4,rl=.6,pan=0.):
    i,j=S(a),min(NS,S(b)); n=j-i; t=np.arange(n)/SR; e=np.clip(t/at,0,1)*np.clip((n/SR-t)/rl,0,1); e=e*e*(3-2*e); q=440*2**((h-69)/12); x=np.zeros((n,2))
    for dt,p in((-.004,-.6),(.0,0),(.005,.6)):
        f=q*(1+dt); ph=2*pi*f*t+rg.uniform(0,6); w=sum(np.sin(k*ph)/k**(1.5 if kind=="pad" else 1.05) for k in range(1,9 if kind=="pad" else 16)); x[:,0]+=w*(1-p*.5); x[:,1]+=w*(1+p*.5)
    x=lp(x,700 if kind=="pad" else 420); mus[i:j]+=x*(e*10**(db/20))[:,None]/3
A1,D2,F2,A2,C3,D3,E3,F3,A3,C4,D4,E4,F4=33,38,41,45,48,50,52,53,57,60,62,64,65
for h,a,b,db in((D2,1,200,-15),(A2,1,200,-21),(D2-12+12,190,352,-14),(F3,194,352,-25),(A3,270,352,-25),(D4,297,352,-27),(E4,319,352,-28),(D2,346,411,-14),(A3+1,352,399,-25),(34+12,411,540,-14),(F3,411,540,-25),(C4+1,470,540,-29),(D2,532,690,-13),(C3,540,664,-22),(F3-1,570,664,-25),(D2,690,865,-15),(A2+1,706,842,-22),(E3,772,842,-25),(F3,797,842,-25),(A3-1,814,842,-26),(F2+12-7,859,950,-15),(F3,859,950,-24),(A3,880,950,-25),(C4,900,950,-28),(D2,946,1078,-14),(A2,960,1078,-21),(F3,984,1078,-27),(D4,1004,1060,-30)): note(h,a,b,db)
def pulse(a,b,step,db0,db1,h):
    f=a
    while f<b: u=(f-a)/(b-a); q=440*2**((h-69)/12); t=tm(.26); x=lp(np.tanh(2*np.sin(2*pi*q*t))*dec(.26,13,.004),300+500*u); i=S(f); n=min(len(x),NS-i); mus[i:i+n]+=(x[:n]*10**((db0+(db1-db0)*u)/20))[:,None]; f+=step
pulse(130,264,10,-17,-12,D2); pulse(352,399,7.5,-17,-11,D2); pulse(411,532,10,-14,-16,D2-4); pulse(706,840,10,-19,-11,D2); pulse(859,944,10,-14,-17,D2+3); pulse(1004,1045,8.2,-17,-12,D2)
mus+=np.stack([lp(noi(NF/30+.01)[:NS],260),lp(noi(NF/30+.01)[:NS],260)],1)*.09        # air, so nothing is digitally silent
def dip(a,b,g,ra=.05,rb=.12):
    x=np.ones(NS); x[S(a):S(b)]=g; w=int(ra*SR); return uniform_filter1d(x,w)
mus*=(dip(400,410,.2)*dip(664,676,.3)*dip(842,853,.2)*dip(41,44,.5))[:,None]
# ---- balance: duck under the voice, then loudness
rms=lambda x:np.sqrt(np.mean(x**2)); ve=np.sqrt(uniform_filter1d(vo**2,int(.03*SR))); act=uniform_filter1d(maximum_filter1d((ve>.02*ve.max()*2).astype(float),int(.12*SR)),int(.10*SR))
vr=rms(vo[act>.9]); mus*=vr*10**(-9/20)/rms(mus); mus*=(10**(-5*act/20))[:,None]; sfx*=(vr/.10)*.8; lo_=sosfiltfilt(butter(2,160,'low',fs=SR,output='sos'),sfx,axis=0); sfx=sfx-lo_*(1-10**(-5/20)); mid=sosfiltfilt(butter(2,[900,4500],"band",fs=SR,output="sos"),sfx,axis=0); sfx=sfx-mid*(1-10**(-5/20))*act[:,None]
os.makedirs(RT+"audio",exist_ok=True); tmp="D:/3d shorts/_temp/splinter/mix_raw.wav"; out=RT+"audio/splinter_mix_preview_v2.wav"
def limit(x,c):
    g=np.minimum(1,c/np.maximum(np.abs(resample_poly(x,4,1,axis=0)).reshape(-1,4,2).max((1,2)),1e-9)); w=int(.004*SR); from scipy.ndimage import minimum_filter1d; g=uniform_filter1d(minimum_filter1d(g,2*w+1),w); return x*g[:,None]
def meas(p): s=subprocess.run(["ffmpeg","-hide_banner","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr.split("Summary:")[-1]; return [float(re.search(k+r":\s+(-?[\d.]+)",s).group(1)) for k in("I","LRA","Peak")]
m=vo[:,None]+mus+sfx; fi=np.ones(NS); k=int(.006*SR); fi[:k]=np.linspace(0,1,k); fi[-k:]=np.linspace(1,0,k); m*=fi[:,None]; g=1.
for _ in range(4):
    y=limit(m*g,10**(-1.8/20)); sf.write(tmp,y,SR,subtype="PCM_24"); I,L,P_=meas(tmp); g*=10**((-15.5-I)/20)
    if abs(I+15.5)<.1: break
sf.write(out,y,SR,subtype="PCM_24"); print("LUFS",I,"LRA",L,"TP",P_,"samples",len(y),NS,"| voice",20*np.log10(vr),"mus",20*np.log10(rms(mus)),"sfx",20*np.log10(rms(sfx)))
w=lambda x:20*np.log10(rms(x)+1e-9)
for a,b,n in((1,81,"hook"),(194,263,"rush"),(270,351,"sky"),(400,410,"stop"),(411,424,"fire"),(493,529,"melt"),(664,676,"hold"),(677,692,"pus"),(842,853,"hold2"),(854,868,"opens"),(1004,1045,"rings")): i,j=S(a),S(b); print(f"{n:6s} vo {w(vo[i:j]*g):6.1f} mus {w(mus[i:j]*g):6.1f} sfx {w(sfx[i:j]*g):6.1f}")
