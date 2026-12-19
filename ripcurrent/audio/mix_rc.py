# Rip current reel: full sound. Real recordings only (CC0 Freesound + Mixkit), music leberch "Suspense Mystery" + The Mountain "Discovery World" (Pixabay).
# Built on freefall/audio/mix_ff.py. The locked voice-over is only added, never processed. -> ripcurrent/audio/ripcurrent_mix_v1.wav + stems
import numpy as np,subprocess,re,os,json,sys
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import uniform_filter1d,maximum_filter1d
R="D:/3d shorts/";S=R+"assets/sniper/sfx/";RC=R+"assets/ripcurrent/sfx/";MU=R+"assets/derinkuyu/audio/";O=R+"ripcurrent/audio/";os.makedirs(O,exist_ok=True)
VER=os.environ.get("VER","v1");MUSG=float(os.environ.get("MUSG","0"));SFXG=float(os.environ.get("SFXG","0"))
SR=48000;N=1117;L=N*SR//30;X=L+10*SR
db=lambda v:10**(v/20);at=lambda f:int(round((f-1)/30*SR))
_c={}
def load(p):
    if p not in _c:_c[p]=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float)
    return _c[p].copy()
mk=lambda i:load(S+f"mk_{i}.wav");sn=lambda i:load(S+f"fs_{i}.mp3")
st=lambda x:np.stack([x,x],-1) if x.ndim==1 else x
def mono(x):x=st(x);c=np.corrcoef(x[:,0],x[:,1])[0,1] if x.std()>0 else 1;return st(x.mean(1) if c>.6 else x[:,0])
fs=lambda i:mono(load(RC+f"fs_{i}.mp3"))
fss=lambda i:load(RC+f"fs_{i}.mp3")                   # keep stereo (ambience only)
def filt(x,fc,k,o=2):return sosfilt(butter(o,fc,k,fs=SR,output="sos"),x,axis=0)
def cut(x,a,d,fi=.004,fo=.08):
    y=st(x)[int(a*SR):int((a+d)*SR)].copy();n=len(y);t=np.arange(n)/SR;return y*(np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1)**1.5)[:,None]
def lev(x,target,w=.1):x=st(x);e=uniform_filter1d((x**2).mean(1),max(1,min(int(w*SR),len(x))));return x*db(target)/np.sqrt(e.max()+1e-12)
def onset(x,th=.25):a=np.abs(st(x)).max(1);return int(np.argmax(a>th*a.max()))
def peak(x):a=uniform_filter1d(np.abs(st(x)).max(1),int(.02*SR));return int(a.argmax())
def dec(x,tau):x=st(x);return x*np.exp(-np.arange(len(x))/SR/tau)[:,None]
def stretch(x,k):n=int(len(x)*k);i=np.linspace(0,len(x)-1,n);return np.stack([np.interp(i,np.arange(len(x)),st(x)[:,c]) for c in(0,1)],-1)
def sat(x,g):return np.tanh(x/(np.abs(x).max()+1e-9)*g)/np.tanh(g)
def mixl(*p):
    n=max(len(x)+o for x,o in p);y=np.zeros((n,2))
    for x,o in p:y[o:o+len(x)]+=x
    return y
BUS={k:np.zeros((X,2)) for k in("hit","fx","foley","wh","mus","amb","wat")}
def put(b,x,f,pan=0.,al=0):
    x=st(x)*[min(1,1-pan),min(1,1+pan)];i=at(f)-al
    if i<0:BUS[b][L+i:L]+=x[:-i];x=x[-i:];i=0
    n=min(len(x),X-i);BUS[b][i:i+n]+=x[:n]
def auto(pts,f0,f1):i,j=at(f0),at(f1);k=sorted(pts);return np.interp(1+np.arange(i,j)/SR*30,k,[pts[q] for q in k])
fr=1+np.arange(L)/SR*30
def env(pts):k=sorted(pts);return np.interp(fr,k,[pts[q] for q in k])
# ---------------------------------------------------------------- shared instruments (as in the sniper / free-fall masters)
dr=mk(563);dr=dr[max(0,onset(dr,.4)-48):int(2.4*SR)]
def drum(g,low=False):x=filt(dr,180,"low") if low else dr;return lev(x*np.clip(np.linspace(6,0,len(x)),0,1)[:,None],g)
def big(g):x=mk(1686);x=cut(x[onset(x,.4):],0,2.0,.001,1.2);return mixl((lev(x,g-2),0),(drum(g),0))
def tick(f,g=-31):x=mk(2857);x=filt(cut(x,onset(x,.3)/SR-.002,.06,.001,.03),900,"high");put("fx",lev(x,g,.02),f,.1)
def slam(f,g=-15.5):
    put("hit",drum(g),f);m=mk(2858);put("fx",lev(m,-27,.05),f,al=onset(m,.5));w=mk(1468);w=w[:peak(w)];w=w[-int(.28*SR):];put("fx",lev(w,-27)*np.linspace(0,1,len(w))[:,None]**2,f,al=len(w))
def whoosh(i,f,g,k=1.,pan=0.,mx=None,b="wh"):
    x=stretch(mk(i),k) if k!=1 else mk(i);p=peak(x)
    if mx:a=max(0,p-int(mx*SR));x=x[a:];p-=a;x=x*np.clip(np.arange(len(x))/(.02*SR),0,1)[:,None]
    put(b,lev(x,g),f,pan,p)
def rise(f0,f1,g,p=2.,src=1714,k=1.6):
    x=stretch(mk(src),k)[::-1];n=at(f1)-at(f0);q=peak(x);x=x[max(0,q-n):q];x=x*np.linspace(0,1,len(x))[:,None]**p;put("wh",lev(x,g),f1,al=len(x))
pop=load(MU+"sfx/mixkit-explainer-video-pops-whoosh-light-pop-3005.wav")
def label(f,g=-25,pan=0.):put("fx",lev(pop,g),f,pan,al=onset(pop,.3))
slp=filt(mk(2236),180,"high");sl2=filt(mk(1909),180,"high")
def breath(f,g,which=0,k=1.):put("foley",lev(stretch([cut(slp,.12,1.0,.08,.5),cut(slp,2.5,1.15,.1,.5),cut(sl2,2.0,1.35,.1,.6),cut(sl2,4.0,1.35,.1,.6)][which],k),g),f)
hb=mk(490)
def heart(f,g):h=cut(hb,0,.75,.001,.2);s=filt(sat(filt(h,200,"low"),5),[90,420],"band");put("hit",mixl((lev(h,g),0),(lev(s,g-3),0)),f)
# ---------------------------------------------------------------- water and beach library
def seg(i,a,d,fi=.004,fo=.15):return cut(fs(i),a,d,fi,fo)
def loopbed(x,a,d,xf=.5):
    "seamless loop of x[a:a+d] covering the whole reel (circular), unit RMS"
    x=st(x)[int(a*SR):int((a+d)*SR)];e=np.sqrt(uniform_filter1d((x**2).mean(1),SR//2));x=x/(e[:,None]+1e-4);n=int(xf*SR);r=np.linspace(0,1,n)[:,None];y=x
    while len(y)<L+n:y=np.concatenate([y[:-n],y[-n:]*(1-r)**.5+x[:n]*r**.5,x[n:]])
    y=y[:L+n];y[:n]=y[:n]*r**.5+y[L:L+n]*(1-r)**.5;y=y[:L];return y/np.sqrt((y**2).mean())
def hp(x,f):return sosfiltfilt(butter(2,f,"high",fs=SR,output="sos"),x,axis=0)
def lp(x,f):return sosfiltfilt(butter(2,f,"low",fs=SR,output="sos"),x,axis=0)
day=loopbed(fss(442641),0,60)                   # waves + people, a real day at the beach
eve=loopbed(fss(548205),10,60)                  # soft waves, a few voices far off
surf=loopbed(fss(510984),20,60)                 # close wash on the sand
gull=loopbed(fss(331685),0,20)
dawn=loopbed(fss(518670),2,60)                  # birds and a distant sea
fizz=loopbed(fss(610325),0,60)                  # gentle waves fizzing
lap=loopbed(st(fs(352356)),3,60)                # small waves lapping close
uw=loopbed(fss(567347),2,38)                    # under the surface
uw2=loopbed(fss(482116),1,40)
riv=loopbed(st(fs(523022)),0,11.5,.3)           # the hidden river: a real rushing river, low and dark
flow=loopbed(st(fs(530168)),0,15.5,.3)          # water racing back past the shins
gul_mask=env({1:1,42:1,43:.3,139:.3,208:.8,265:.6,433:.6,434:.4,726:.4,727:0,1035:0,1036:0,1117:1})
# beds: frame -> amplitude (circular: f1117 meets f1)
B_DAY=env({1:.55,40:.6,43:.15,62:.0,82:.2,96:.55,111:.6,112:.0,138:.0,139:.55,172:.6,173:.35,207:.45,208:.95,264:.9,265:.35,307:.4,308:.15,395:.2,396:.75,433:.8,434:.55,498:.5,499:.15,533:.1,534:0,604:0,605:.05,631:.1,632:.45,669:.45,670:.55,726:.6,727:0,1036:0,1100:.2,1117:.55})
B_SURF=env({1:.25,42:.3,43:.9,61:1.,62:.5,81:.4,82:.25,138:.3,139:.85,172:.8,173:1.,207:.9,208:.45,264:.4,265:.7,307:.6,308:.2,395:.3,396:.35,433:.4,434:.6,498:.7,499:.85,533:.4,534:0,1035:0,1036:.35,1099:.45,1100:.3,1117:.25})
B_EVE=env({1:0,726:0,727:.9,786:.9,787:.7,849:.6,850:.7,870:.35,899:.12,900:.8,933:.8,934:.6,958:.6,959:.9,1000:.8,1001:.35,1035:.25,1036:0,1117:0})
B_DAWN=env({1:0,1035:0,1036:.9,1099:.9,1100:.4,1110:0,1117:0})
B_FIZZ=env({1:0,1035:0,1036:.7,1099:.75,1100:.3,1117:0})
B_LAP=env({1:0,533:0,534:1.,561:1.,562:.8,604:.8,605:.9,631:.9,632:.4,669:.3,670:0,1000:0,1001:.7,1035:.6,1036:0,1117:0})
B_UW=env({1:0,498:0,499:.05,520:.35,533:.6,534:.05,561:.1,562:.7,598:.7,604:.35,605:0,1117:0})
B_RIV=env({1:0,307:0,308:.45,318:.5,364:.75,371:1.1,395:1.0,396:.25,433:.2,434:0,1117:0})
B_FLOW=env({1:0,42:0,43:.7,58:.9,61:1.1,62:1.4,81:1.1,82:.3,100:0,1117:0})
for x,e,g,b in((day,B_DAY,-25,"amb"),(surf,B_SURF,-25,"wat"),(gull*gul_mask[:,None],B_DAY,-36,"amb"),(eve,B_EVE,-27,"amb"),(dawn,B_DAWN,-26,"amb"),(fizz,B_FIZZ,-28,"wat"),(lap,B_LAP,-26,"wat"),(lp(uw,900),B_UW,-24,"wat"),(lp(uw2,700),B_UW,-30,"wat"),(lp(riv,1400),B_RIV,-27,"wat"),(hp(flow,250),B_FLOW,-26,"wat")):
    BUS[b][:L]+=x*e[:,None]*db(g)
# ---------------------------------------------------------------- cues
spl=fs(585744);splash=lambda a,d:cut(spl,a,d,.002,d*.6)
wfs=fs(861369);wet=fs(583756);swim=fs(438845);strug=fs(406672);roar=fs(575314);drip=fs(637948)
crash=fs(695875);crash2=fs(659001);sand1=fs(655366);sand2=fs(543714);skin=fs(860091);grab=fs(288925);shake=fs(275216)
def hit_at(src,t0,t1,d=.35,g=-18,f=1,pan=0.,b="foley"):
    "the loudest transient of src between t0 and t1 s, landed on frame f"
    a=np.abs(src[int(t0*SR):int(t1*SR)]).max(1);p=int(t0*SR)+int(a.argmax());x=src[max(0,p-int(.008*SR)):p+int(d*SR)];x=x*np.clip(np.linspace(d/.1,0,len(x)),0,1)[:,None];put(b,lev(x,g,.03),f,pan,al=min(p,int(.008*SR)))
# --- S01 dive (1-42): wind of the fall, rings slam on LEFT f2, MIDDLE f9, RIGHT f18, pulse
whoosh(2607,1,-15,1.3,0,.2);for_=None
for f,p in((2,-.45),(9,0.),(18,.45)):put("hit",drum(-17),f);label(f,-24,p);whoosh(1469,f,-24,.9,p,.05)
rise(20,42,-20,1.8,1714,1.4)
# --- S02 shallows (43-61): water racing back past the legs, sand pouring away
for f,t in((44,.25),(52,4.4),(57,2.2)):hit_at(wfs,t-.2,t+.6,.45,-25,f,.1)
put("foley",lev(hp(cut(sn(627070),11.4,.6,.05,.4),400),-30),48,-.1)
# suck-out before the yank
rise(52,61.6,-19,2.2,1490,1.2)
# --- S03 the yank (62-81)
put("hit",mixl((big(-11),0),(lev(splash(0,1.6),-12.5,.05),0)),62);put("fx",lev(dec(cut(roar,.5,1.8,.002,.8),.9),-17),62)
put("foley",lev(cut(strug,.3,1.4,.02,.6),-19),64,.15);hit_at(spl,6,8,.6,-17,70,-.2);hit_at(spl,10,12,.6,-18,76,.2);whoosh(1714,64,-15,1.1,0,.25)
# --- S04 rush out to sea, clock slams 1:00 at f96, freeze f112-124, rewind f125-138
whoosh(2604,82,-13,1.2,0,.4);put("wat",lev(dec(cut(crash2,26.0,2.5,.05,1.5),1.2),-21),84,.3)
slam(96,-13);label(96,-23)
put("hit",lev(dec(cut(mk(1686),0,1.4,.001,.8),.5),-18),112)   # the freeze: one dull stop, then ring
fz=hp(cut(uw2,5,.45,.02,.3),2000);put("fx",lev(fz,-30),112)
rv=stretch(mk(2604),1.3)[::-1];put("wh",lev(rv,-15),138,al=len(rv)-int(.02*SR))
for q in np.linspace(125,137,9):tick(q,-30)
# --- S05 into flat clear water (139-172): steps, waves break left and right, none in front
slam(139,-17);label(139,-27)
for f,t in((141,.55),(150,9.1),(159,13.3),(166,21.6)):hit_at(wet,t-.3,t+.5,.4,-27,f,-.05)
put("wat",lev(cut(crash,4,3.2,.2,1.6),-24),142,-.75);put("wat",lev(cut(crash,15,3.2,.2,1.6),-24),156,.75)
# --- S06 the heel: sand collapses f185 "trap", clock stops at 0:58
put("hit",mixl((drum(-16,True),0),(lev(hp(cut(sn(627070),11.4,.9,.01,.6),300),-20),0)),185);put("wat",lev(cut(flow,.0,1.2,.05,.8)*np.linspace(1,0,int(1.2*SR))[:,None],-24),185,.1)
whoosh(1490,183,-24,1.2,0,.15);label(185,-27)
# --- S07 five people (208-264): "4 IN 5", four walk to the gap, one stays
put("hit",drum(-16),208);label(208,-23)
for i in range(4):
    for s in range(5):hit_at(sand2,3.5+s*2.1+i,5.5+s*2.1+i,.3,-33,215+i*3+s*11,(-.3+.2*i))
# --- S08 the wave breaks f273, arrows climb f286
whoosh(1471,266,-17,1.1);put("wat",mixl((lev(cut(crash,8.5,3.2,.02,1.8),-16.5,.08),0),(drum(-20,True),0)),271,-.2)
for i in range(5):whoosh(1469,286+i*2,-29+i*.5,.8,-.2+.1*i,.05)
# --- S09 the sea cut open (308-395): the hidden river; arrows pile up f319, turn f365, pour out f371
put("hit",mixl((big(-17.5),0),),306);whoosh(2605,306,-15,1.1,0,.3)
put("hit",drum(-19,True),319);put("fx",lev(hp(cut(spl,0,.6,.002,.4),500),-28),322)
whoosh(1489,365,-17,1.2,0,.2);rise(355,371,-18,1.8);put("hit",drum(-16),371);whoosh(2607,371,-16,1.2,0,.4)
# --- S10 the reveal: pull back, outline f412 "exit" (hero)
whoosh(2604,396,-15,1.25,0,.5);rise(402,412,-20,2.);put("hit",mixl((big(-11.5),0),),412);label(412,-22)
# --- S11 snap: 0:30, 50 YARDS OUT
whoosh(2607,434,-12.5,.95,0,.12);put("hit",drum(-15),434)
for q in np.linspace(434,442,10):tick(q,-28)
slam(443,-13.5);label(443,-23)
# --- S12 swim for shore: strokes, breath
for i,f in enumerate(range(468,498,9)):hit_at(swim,1+i*2.3,3+i*2.3,.5,-22,f,(-.2 if i%2 else .2))
breath(470,-25,0);breath(488,-26,1)
# --- S13 the buoy, 5 FT/S, sound turns muffled, you slide backwards
for i,f in enumerate(range(501,532,8)):hit_at(swim,12+i*2.1,14+i*2.1,.5,-24-i,f,.3)
label(503,-24);whoosh(1474,503,-21,1.3,-.3);heart(512,-22);heart(525,-23)
# --- S14 "So stop." music out f538, water only
breath(531,-22,2);breath(546,-24,3,1.15)
# --- S15 split view (562-604): above and below, every arrow level
whoosh(1489,561,-19,1.3,0,.4);put("fx",lev(lp(cut(roar,2,2.,.4,1.4),500),-26),562)
for f in(577,590):whoosh(1469,f,-27,1.0,.2,.05)
# --- S16 float (605-631): arms open
put("foley",lev(cut(drip,0,2.6,.05,1.4),-27),606);breath(612,-28,3,1.3)
# --- S17 the turn f641, swim sideways
whoosh(2607,641,-14.5,.9,.3,.12);label(641,-26,.2)
for i,f in enumerate(range(646,669,8)):hit_at(swim,20+i*2.3,22+i*2.3,.5,-23,f,.3 if i%2 else -.1)
# --- S18 rise up: 80 FT f692, cross the edge f706, a wave takes you in
whoosh(2604,670,-15,1.3,0,.5);rise(684,692,-18,2.);put("hit",drum(-15),692);label(692,-23);slam(706,-13.5);put("wat",lev(cut(crash2,27.5,3.,.05,1.8),-17),707,.1);whoosh(1714,708,-17,1.1,0,.3)
# --- S19 Florida (727-786): 2017, 2
put("hit",drum(-17,True),729);label(729,-24);put("hit",drum(-16),750);label(750,-24)
# --- S20 seven go in (787-849): +1..+7, a splash each
for n in range(7):
    f=787+n*6;label(f,-26+n*.4,(-.3+.1*n));hit_at(spl,0+(n%3)*5,2+(n%3)*5,.4,-31,f+2,(-.4+.13*n))
# --- S21 the beach goes silent: 9 f857, music thins f877
put("hit",mixl((drum(-14,True),0),),857);label(857,-24)
# --- S22 80 strangers walk (900-933): many feet past the lens
put("hit",big(-14),909);label(909,-22)
rng=np.random.default_rng(3)
for k in range(30):
    f=900+rng.uniform(0,33);src=sand1 if k%2 else sand2;t=rng.uniform(.5,8.);hit_at(src,t,t+1.2,.25,-27-rng.uniform(0,6),f,rng.uniform(-.6,.6))
whoosh(1471,912,-21,1.2,-.4);whoosh(1469,925,-22,1.1,.4)
# --- S23 hands lock (934, 943), glide along the arms
hit_at(skin,0,1.5,.3,-15,934,-.1,"hit");hit_at(skin,15,17,.3,-16,943,.15,"hit");whoosh(2605,947,-16,1.2,0,.3)
# --- S24 lift off the arms, the last link closes f979
whoosh(2604,959,-14,1.35,0,.6);hit_at(skin,20,21.5,.3,-17,979,0,"hit");put("hit",drum(-14),979)
# --- S25 a big hand closes round a small one f1014
put("foley",lev(cut(drip,.3,2.5,.05,1.4),-25),1003);hit_at(skin,22.5,24,.3,-14,1014,0,"hit");put("hit",drum(-18,True),1014)
# --- S26 the same beach next morning: birds only
whoosh(1474,1036,-22,1.4,0,.5)
# --- S27 whip up into the dive: wind rushes in under "So..."
rise(1098,1117.9,-13,1.6,1714,1.5);whoosh(2607,1112,-16,1.3,0,.3)
# clock: a tick on every change of the shown second (mux_preview CK)
CK=[(139,60),(184,58),(433,58),(443,30),(533,27),(604,27),(632,22),(706,10),(726,10)]
def ckv(f):
    k=[c[0] for c in CK];return int(np.ceil(np.interp(f,k,[c[1] for c in CK])-1e-6))
for f in range(140,727):
    if ckv(f)!=ckv(f-1) and not 434<=f<=443:tick(f,-33 if 538<=f<=604 else -30)
# ---------------------------------------------------------------- music
SM=load(MU+"leberch-suspense-mystery-375354.mp3");DM=load(MU+"the_mountain-discovery-world-158068.mp3")
def norm(m):lv=np.sqrt(uniform_filter1d((m**2).mean(1),3*SR))[:,None]+1e-4;m=m/lv**.5;return m/np.sqrt((m[SR*20:SR*90]**2).mean())
SM=norm(SM);DM=norm(DM)
dbs=lambda k:36.49+2.1240*k                       # the suspense track's downbeats (measured for the free-fall mix)
P1=dbs(0)-61/30                                   # music position at f1, so a downbeat lands on the yank (f62)
fm=int(.012*SR)
def mseg(m,a,b,pos,fi=fm,fo=fm):
    "music from position pos (s) at frame a, until frame b"
    i,j=at(a),at(b);k=int(pos*SR);y=m[k:k+j-i].copy();n1,n2=max(fi,1),max(fo,1)
    y[:n1]*=np.sin(np.linspace(0,1,n1)*np.pi/2)[:,None];y[-n2:]*=np.cos(np.linspace(0,1,n2)*np.pi/2)[:,None];BUS["mus"][i:i+len(y)]+=y
mseg(SM,1,112,P1,fm,int(.06*SR))

rw=SM[int((P1+111/30-1.5)*SR):int((P1+111/30)*SR)][::-1];rw=stretch(rw,.35*0+.47);rw=rw[:at(139)-at(125)];rw*=np.linspace(.2,1,len(rw))[:,None]**1.5;BUS["mus"][at(125):at(125)+len(rw)]+=lp(rw,2500)*.6
mseg(SM,139,425,dbs(8),fm,int(.08*SR))
mseg(SM,434,538,dbs(15),fm,int(.03*SR))
note=lp(SM[int(dbs(3)*SR):int((dbs(3)+1.2)*SR)],700);note=dec(note,.55);i=at(605);BUS["mus"][i:i+len(note)]+=note*1.2
mseg(SM,632,722,dbs(10),int(.08*SR),int(.5*SR))
mseg(SM,727,878,dbs(-3)+.0,int(.3*SR),int(.02*SR))
one=lp(SM[int(dbs(-3)*SR+at(878)-at(727)):][:int(1.4*SR)],600);one=dec(one,.5);i=at(878);BUS["mus"][i:i+len(one)]+=one
P_ENTRY=38.25;mseg(DM,906,1046,P_ENTRY-(979-906)/30,int(.5*SR),int(.6*SR))
mseg(SM,1100,1118,P1-18/30,int(.4*SR),1)        # pre-roll of the same bars that open f1: the loop is seamless
MV={1:.95,40:1.,61.5:.15,62:1.2,81:1.,96:1.1,111:1.,112:0,124:0,125:.6,138:.9,139:.95,172:.8,185:.85,208:.8,264:.75,265:.85,307:.9,308:1.1,371:1.15,395:1.,396:1.05,412:1.2,424:.9,425:0,433:0,434:1.25,498:1.05,520:.8,533:.6,537.9:.5,538:0,604:0,605:1.,631:.8,632:.9,669:.9,706:1.05,726:.3,727:.55,786:.6,787:.75,849:.8,850:.5,877:.4,878:.5,906:.25,930:.55,958:.7,978:.75,979:1.0,990:1.0,993:1.3,1000:1.2,1001:1.1,1035:.6,1046:0,1099:0,1100:.6,1117:.95}
BUS["mus"][:L]*=env(MV)[:,None]*db(-22+MUSG)
# ---------------------------------------------------------------- muffle under water (S13 slide, S15 split view)
MF=env({1:0,498:0,505:.15,533:.85,534:.0,561:0,562:.75,600:.75,605:0,1117:0})
for k_ in("wat","amb","foley","fx"):
    b=BUS[k_][:L];BUS[k_][:L]=b*(1-MF)[:,None]+lp(b,450)*MF[:,None]
# ---------------------------------------------------------------- hierarchy, wrap, duck, sum
TRIM=dict(hit=-4.5+SFXG,fx=1.+SFXG,foley=-3.+SFXG,wh=-6.+SFXG,amb=0.,wat=0.,mus=0.)
HERO={62:4,96:2,185:2,273:3,308:2,412:4,434:3,443:2,706:2.5,909:3,934:2,979:3.5,1014:3}
gain=np.zeros(X)
for f_,g_ in HERO.items():i_=at(f_)-int(.02*SR);j_=at(f_)+int(.4*SR);gain[i_:j_]=np.maximum(gain[i_:j_],g_)
gain=uniform_filter1d(gain,int(.03*SR));hook=np.interp(1+np.arange(X)/SR*30,[1,130,140,1e5],[1.5,1.5,0,0])
for k_,v_ in TRIM.items():BUS[k_]*=db(v_+np.zeros(X)+(hook if k_!="mus" else 0)+(gain if k_=="hit" else gain*.4 if k_ in("fx","wh") else 0))[:,None]
for k in BUS:b=BUS[k];e=b[L:2*L];b[:len(e)]+=e;BUS[k]=b[:L]
v=subprocess.run(["ffmpeg","-v","error","-i",R+"ripcurrent/ripcurrent_vo_LOCKED.wav","-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE,check=True).stdout;vo=np.frombuffer(v,np.float32).reshape(-1,2).astype(float);vo=np.pad(vo,((0,max(0,L-len(vo))),(0,0)))[:L]
ve=np.sqrt(uniform_filter1d((vo**2).mean(1),int(.03*SR)));ve=maximum_filter1d(ve,int(.16*SR));ve=uniform_filter1d(ve,int(.07*SR));act=np.clip(ve/db(-24),0,1)
SOSL=butter(2,280,"low",fs=SR,output="sos")
def duck(x,lo,hi,a=act):l=sosfiltfilt(SOSL,x,axis=0);return l*db(-lo*a)[:,None]+(x-l)*db(-hi*a)[:,None]
for k_,c_ in(("hit",db(-5.5)),("wh",db(-10)),("foley",db(-12)),("fx",db(-14))):BUS[k_]=np.tanh(BUS[k_]/c_)*c_
h=np.abs(BUS["hit"]).max(1);hs=uniform_filter1d(h,int(.004*SR));tr=hs>2.2*np.roll(uniform_filter1d(h,int(.12*SR)),int(.07*SR))+db(-26);gate=maximum_filter1d(tr.astype(float),int(.06*SR));gate=uniform_filter1d(gate,int(.012*SR));acth=act*(1-.75*gate)
B=dict(hit=duck(BUS["hit"],1.5,10,acth),fx=duck(BUS["fx"],2,9),foley=duck(BUS["foley"],1.5,8),wh=duck(BUS["wh"],1,4),mus=duck(BUS["mus"],3,11),amb=duck(BUS["amb"],2,8),wat=duck(BUS["wat"],2,7))
bed=sum(B.values());mono_low=lambda x:np.stack([(x[:,0]+x[:,1])/2+hp((x[:,0]-x[:,1])/2,150),(x[:,0]+x[:,1])/2-hp((x[:,0]-x[:,1])/2,150)],-1)
bed=mono_low(bed);mix=vo+bed
def save(x,p):subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",p],input=x.astype(np.float32).tobytes(),check=True)
def meas(p):
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],stderr=subprocess.PIPE,text=True,encoding="utf8",errors="ignore").stderr[-900:];return [float(re.search(k+r":\s+(-?[\d.]+)",e).group(1)) for k in(" I","LRA","Peak")]
def lim(x,c):
    pk=np.abs(x).max(1);w=int(.005*SR);g=np.minimum(1,c/np.maximum(maximum_filter1d(pk,2*w+1,mode="wrap"),1e-9));a=np.exp(-1/(.06*SR));y=np.empty_like(g);s=1.
    for i in range(len(g)):s=g[i] if g[i]<s else 1-(1-s)*a if 1-(1-s)*a<g[i] else g[i];y[i]=s
    return x*uniform_filter1d(y,w,mode="wrap")[:,None],y
g=1.;OUT=O+f"ripcurrent_mix_{VER}.wav"
for q in range(8):
    y,gr=lim(mix*g,db(-3.0));save(y,OUT);I,lra,tp=meas(OUT);print("I",I,"LRA",lra,"TP",tp,"maxGR",round(-20*np.log10(gr.min()),1))
    if abs(I+14.5)<.12:break
    g*=db(-14.5-I)
os.makedirs(O+"stems",exist_ok=True)
for k,b in B.items():save(b*g,O+f"stems/{VER}_{k}.wav")
# ---------------------------------------------------------------- report
bp=lambda x:sosfilt(butter(2,[600,5000],"band",fs=SR,output="sos"),x,axis=0);ph=lambda x:sosfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x,axis=0);rms=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
W=json.load(open(R+"ripcurrent/ripcurrent_timestamps.json"))["words"];V,Bd=bp(vo),bp(bed);mg=[(rms(V[int(w["start"]*SR):int(w["end"]*SR)])-rms(Bd[int(w["start"]*SR):int(w["end"]*SR)]),w["word"],w["frame_start"]) for w in W]
print("speech margin 600-5k: median %.1f dB"%np.median([x[0] for x in mg]),"| worst",[(w,f,round(x,1)) for x,w,f in sorted(mg)[:10]])
P=ph(y.mean(1));Pv=ph((vo*g).mean(1));pv=rms(Pv[np.abs(Pv)>0])
for n,f in(("rings",2),("yank",62),("1:00",96),("trap",185),("wave",273),("cut",308),("exit",412),("0:30",434),("stop",538),("float",605),("80FT",692),("edge",706),("9",857),("80",909),("grip",934),("link",979),("lived",1014),("So",1100)):
    a=at(f);print(f"{n:6s} {f:5d} full {rms(y[a:a+9600]):6.1f} phoneMono {rms(P[a:a+9600]):6.1f}")
print("seam step",np.abs(y[0]-y[-1]).max().round(4),"typ",np.abs(np.diff(y[:4800],axis=0)).max().round(4))
