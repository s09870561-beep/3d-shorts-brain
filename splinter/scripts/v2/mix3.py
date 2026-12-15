# mix3.py : final sound. Recordings for everything you can touch, synthesised music and low booms. Voice = the locked take, untouched. Writes splinter/audio/splinter_mix_v3.wav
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
# ---- effects: real CC0 recordings (assets/splinter/sfx, see CREDITS.md), low booms and the bleach charge stay synthesised. Frame numbers from the shot table
from sndlib import load
def rec(i,t0,d,sp=1.,lo=None,hi=None,fi=.002,fo=.06):
    """piece of a recording; sp<1 plays it slower and deeper"""
    x=load(i)[int(max(0,t0-.008)*SR):int((t0+d)*SR)].copy(); n=len(x)
    if sp!=1.: x=np.interp(np.arange(int(n/sp))*sp,np.arange(n),x)
    if lo: x=hp(x,lo)
    if hi: x=lp(x,hi)
    k,m=max(1,int(fi*SR)),max(1,min(len(x)//2,int(fo*SR))); x[:k]*=np.linspace(0,1,k); x[-m:]*=np.linspace(1,0,m)**1.5; return nrm(x)
LG=[]
def R_(f,db,i,t0,d,sp=1.,pan=0.,**k): LG.append((f,i)); put(f,rec(i,t0,d,sp,**k),db,pan)
# the splinter
R_(6,-24,"477717",.55,1.1,.85,fi=.12,fo=.10,hi=5200); R_(22,-17,"667386",.0,.2,.45,hi=900); R_(25,-27,"501015",.42,.55,1.1,hi=4000); R_(34,-17,"649982",.27,.35,.75,hi=5000); put(34,boom(95,50,.3,12),-15)
R_(41,-4,"476830",2.045,.28); R_(41,-8,"567053",.055,.5,.9); R_(42,-19,"683793",.96,.5); put(41,boom(110,48,.5,9),-11)
R_(59,-25,"523978",.1,1.1,1.25); R_(84,-27,"877977",.3,1.0,1.2)
for f,i,t0,db in((104,"568984",5.765,-17),(107,"568984",4.60,-15),(117,"568984",6.855,-15),(124,"568984",23.375,-23)): R_(f,db,i,t0,.30,1.,.2,lo=500)
R_(106,-24,"667386",.0,.2,.5,hi=900)
for f,g_ in((136,-9),(143,-14),(156,-9),(163,-14),(174,-7),(181,-12)): R_(f,g_,"323714",.055 if g_>-11 else .415,.16,.8,hi=700); put(f,thump(),g_-5)
put(176,boom(60,30,1.1,3.2),-11); R_(174,-13,"523978",.05,1.5); R_(187,-17,"760849",12.965,.8,.5,hi=1400)
# inside
R_(200,-14,"412919",1.82,.7,.9); R_(208,-9,"253956",.045,.15,.5); R_(208,-12,"762781",.145,.18,.65); R_(217,-16,"515620",.0,.3,.65,hi=3500)
PL=[("842164",.43,.2),("667386",.02,.2),("444380",.66,.2),("444380",2.93,.25),("546086",27.62,.2),("734835",.07,.25),("575333",8.30,.2)]
for _ in range(54): f=219+rg.random()**.8*44; i,t0,d=PL[rg.integers(len(PL))]; R_(f,rg.uniform(-29,-21),i,t0,d,rg.uniform(.5,.95),rg.uniform(-.9,.9),hi=3200)
R_(212,-20,"877977",.1,1.3,.8); R_(249,-11,"734835",.07,.45,.75); R_(251,-13,"575333",1.18,.6,.85); put(252,boom(90,44,.5,8),-11); R_(262,-20,"876909",7.06,.35,.7,hi=3500)
R_(268,-16,"877977",.2,1.6,.6); put(297,boom(52,27,2.6,1.5),-10); put(319,boom(64,30,1.5,2.6),-11)
# bleach
d=1.07; t=tm(d); put(367,nrm((sweep(180,760,d,1.7)+.5*sweep(271,1143,d,1.7))*(t/d)**1.6*(.7+.3*np.sin(2*pi*(6+16*t/d)*t))*env(d,.05,.012)),-22); R_(368,-19,"202094",.19,1.15,1.15,fo=.012)
put(411,boom(120,36,.9,5),-8); R_(411,-9,"719131",.05,.55,.85); R_(411,-12,"445109",.03,.3,.7); R_(412,-13,"833469",47.17,.5,.8); R_(413,-29,"382313",28.07,1.5,1.,fi=.02,fo=.9,hi=9000)
for f,i,t0,sp in((428,"842164",.43,.9),(441,"667386",.02,.8),(449,"842164",.43,1.1),(458,"546279",.08,.8),(466,"842164",.43,.75)): R_(f,-18,i,t0,.22,sp,rg.uniform(-.3,.3))
# flesh
R_(493,-11,"842164",.43,.27,.6); R_(493,-17,"444380",1.27,.3,.7); R_(493,-21,"382313",94.05,1.5,.9,fi=.03,fo=.5,hi=9000); R_(499,-21,"876909",3.35,.5,.6,hi=3500); R_(517,-10,"412919",8.02,.5,.65); put(519,boom(90,45,.4,9),-13); R_(527,-18,"575333",17.34,.4,.6,.4)
put(550,nrm(sweep(620,70,.42,.5)*env(.42,.01,.2)),-19); put(552,boom(58,30,1.2,3.),-11)
for i in range(64): f=570+rg.random()*68; R_(f,rg.uniform(-26,-17),*(("445109",.03,.25),("515620",.0,.3),("546086",28.12,.25))[rg.integers(3)],rg.uniform(.35,.6),rg.uniform(-.8,.8),hi=700)
put(643,boom(85,40,.6,7),-11); R_(643,-13,"515620",.0,.35,.5,hi=2200)
# pus
R_(677,-6,"833469",76.66,.5,.7); R_(677,-10,"412919",5.95,.7,.6); put(677,boom(72,36,.6,6),-9); R_(683,-15,"546086",27.2,1.15,.7); R_(692,-14,"575333",19.07,.7,.6); R_(700,-19,"523978",.2,1.0,1.2)
for f,t0 in((712,1.18),(726,5.6),(740,8.3),(750,17.34)): R_(f,-21,"575333",t0,.5,.5,hi=1800)
R_(738,-21,"876909",17.21,.8,.5,hi=3000); put(755,boom(60,40,.8,5),-13); R_(755,-18,"546086",27.2,.35,.5,hi=1500)
R_(780,-18,"501015",.44,.95,.8,hi=4500); put(797,thump(),-13); R_(806,-15,"876909",21.0,.5,.45); R_(812,-17,"501015",.44,.95,1.05,hi=5000); put(823,thump(),-11); R_(826,-21,"792463",.05,.6,.8); put(833,thump(),-13)
R_(854,-10,"412919",3.56,.2,.9); R_(854,-13,"792463",1.11,.12,.8); R_(859,-3,"762781",.145,.2,.5); R_(859,-8,"253956",.045,.17,.45); put(859,boom(105,42,.6,7),-9); R_(859,-7,"833469",26.46,.55,.75); R_(862,-17,"546086",28.12,.5,.8)
R_(878,-19,"575333",1.18,.7,.6,hi=2500); R_(896,-11,"412919",1.82,.7,.7); R_(904,-15,"575333",20.1,.5,.7); R_(914,-13,"444380",.66,.25,.6); R_(921,-9,"445109",.03,.3,.65); R_(922,-13,"515620",.0,.4,.75); R_(933,-22,"575333",8.3,.4,.6,hi=2500)
R_(943,-16,"523978",.1,1.2,1.1); R_(951,-10,"412919",5.95,.5,.6,hi=3500); R_(955,-15,"760849",18.02,.9,.5,hi=1200)
# deep, then time passing
R_(960,-24,"877977",.2,1.3,.6); put(984,boom(50,29,1.9,2.),-11)
for i in range(10): R_(1004+i*4.1+3,-15+i*.5,"882366",.0,.12,.62*2**(i*1.5/12),rg.uniform(-.15,.15))
put(1045,boom(62,32,1.,3.6),-11); R_(1038,-17,"523978",.05,1.4); R_(1062,-25,"477717",.6,.5,.85,fi=.1,fo=.02,hi=5200)
# quiet wet room tone while we are inside the body
def bed(a,b,i,t0,db,hi_):
    n=S(b)-S(a); x=load(i)[int(t0*SR):int(t0*SR)+n+1]; x=lp(x,hi_); x=x[:n]/np.sqrt(np.mean(x**2)); e=np.clip(np.arange(n)/SR/.25,0,1)*np.clip((n-np.arange(n))/SR/.25,0,1); sfx[S(a):S(a)+n]+=(x*e*10**(db/20))[:,None]
bed(190,663,"504641",4.,-36,900); bed(690,703,"504641",22.,-36,900); bed(954,1062,"504641",30.,-35,700)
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
os.makedirs(RT+"audio",exist_ok=True); tmp="D:/3d shorts/_temp/splinter/mix_raw3.wav"; out=RT+"audio/splinter_mix_v3.wav"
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

import json; json.dump(sorted({i for _,i in LG}|{"504641"}),open(RT+"audio/used_sounds.json","w")); print(len(LG),"cues from",len({i for _,i in LG}),"recordings")
