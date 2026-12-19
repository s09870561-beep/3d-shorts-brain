# DNA reel sound v4 = v3 on EDIT edit_v6 (S07 red-cell sentence cut, music back in on the new join, swish on the whip->S08 join).
# DNA reel sound v3 = v2 on the v4 EDIT (scripts/edit_v4.py: VO pauses trimmed at shot changes, 30.0 s) + a swish on every new join.
# DNA reel sound v2 (2026-12-19, user: "sound design ... did not catch me at all"). Built on mix_dna.py (v1).
# v2 = the v3 EDIT (scripts/edit_v3.py: New Horizons sentence cut, 31.5 s) + a driving leberch pulse (sniper's recipe) that starts
# full on frame 1, lighter music ducking, a hit on frame 1 + a riser that wraps into it from the loop end, a heavy pass-by on every
# planet, louder counter ticks and a lock-in hit, a heartbeat that speeds up under the red cell, a snap on the cut into the reel-back.
# Real recordings only (CC0 Freesound + Mixkit). Locked VO is cut in the edit, never processed.
# MUSIC=suspense (leberch "Suspense Mystery" 375354, the sniper track) | darkness (leberch "Darkness Mystery" 355606)
import numpy as np,subprocess,re,os,json,sys
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import uniform_filter1d,maximum_filter1d
R="D:/3d shorts/";A=R+"assets/";S=A+"sniper/sfx/";O=R+"dna/audio/";os.makedirs(O,exist_ok=True)
sys.path.insert(0,R+"dna/scripts");import importlib;ED=importlib.import_module(os.environ.get("EDIT","edit_v6"))
MUSIC=os.environ.get("MUSIC","suspense")
VER=os.environ.get("VER","v4"+("a" if MUSIC=="suspense" else "b"));MUSG=float(os.environ.get("MUSG","0"));SFXG=float(os.environ.get("SFXG","0"))
SR=48000;N=1129;L=N*SR//30;X=L+10*SR
db=lambda v:10**(v/20);at=lambda f:int(round((f-1)/30*SR))
_c={}
def load(p):
    if p not in _c:_c[p]=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float)
    return _c[p].copy()
st=lambda x:np.stack([x,x],-1) if x.ndim==1 else x
def mono(x):x=st(x);c=np.corrcoef(x[:,0],x[:,1])[0,1] if x.std()>0 else 1;return st(x.mean(1) if c>.6 else x[:,0])
mk=lambda i:mono(load(S+f"mk_{i}.wav"))
def F(lib,i,keep=False):x=load(A+f"{lib}/sfx/fs_{i}.mp3");return x if keep else mono(x)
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
BUS={k:np.zeros((X,2)) for k in("hit","fx","foley","wh","mus","amb","body")}
def put(b,x,f,pan=0.,al=0):
    x=st(x)*[min(1,1-pan),min(1,1+pan)];i=at(f)-al
    if i<0:BUS[b][L+i:L]+=x[:-i];x=x[-i:];i=0
    n=min(len(x),X-i);BUS[b][i:i+n]+=x[:n]
fr=1+np.arange(L)/SR*30
def env(pts):k=sorted(pts);return np.interp(fr,k,[pts[q] for q in k])
def hp(x,f):return sosfiltfilt(butter(2,f,"high",fs=SR,output="sos"),x,axis=0)
def lp(x,f):return sosfiltfilt(butter(2,f,"low",fs=SR,output="sos"),x,axis=0)
# ---------------------------------------------------------------- shared instruments (sniper / free-fall / rip-current masters)
dr=mk(563);dr=dr[max(0,onset(dr,.4)-48):int(2.4*SR)]
def drum(g,low=False):x=filt(dr,180,"low") if low else dr;return lev(x*np.clip(np.linspace(6,0,len(x)),0,1)[:,None],g)
def big(g):x=mk(1686);x=cut(x[onset(x,.4):],0,2.0,.001,1.2);return mixl((lev(x,g-2),0),(drum(g),0))
def tick(f,g=-31,pan=.1):x=mk(2857);x=filt(cut(x,onset(x,.3)/SR-.002,.06,.001,.03),900,"high");put("fx",lev(x,g,.02),f,pan)
def whoosh(i,f,g,k=1.,pan=0.,mx=None,b="wh"):
    x=stretch(mk(i),k) if k!=1 else mk(i);p=peak(x)
    if mx:a=max(0,p-int(mx*SR));x=x[a:];p-=a;x=x*np.clip(np.arange(len(x))/(.02*SR),0,1)[:,None]
    put(b,lev(x,g),f,pan,p)
def rise(f0,f1,g,p=2.,src=1714,k=1.6):
    x=stretch(mk(src),k)[::-1];n=at(f1)-at(f0);q=peak(x);x=x[max(0,q-n):q];x=x*np.linspace(0,1,len(x))[:,None]**p;put("wh",lev(x,g),f1,al=len(x))
pop=mono(load(A+"derinkuyu/audio/sfx/mixkit-explainer-video-pops-whoosh-light-pop-3005.wav"))
def label(f,g=-25,pan=0.):put("fx",lev(pop,g),f,pan,al=onset(pop,.3))
def hit_at(src,t0,t1,d=.35,g=-18,f=1,pan=0.,b="foley"):
    "the loudest transient of src between t0 and t1 s, landed on frame f"
    a=np.abs(src[int(t0*SR):int(t1*SR)]).max(1);p=int(t0*SR)+int(a.argmax());x=src[max(0,p-int(.008*SR)):p+int(d*SR)];x=x*np.clip(np.linspace(d/.1,0,len(x)),0,1)[:,None];put(b,lev(x,g,.03),f,pan,al=min(p,int(.008*SR)))
HB=[mono(load(A+f"veins/sfx/kit/hb_{i:02d}.wav")) for i in range(10)]
def heart(f,g,i=0):h=HB[i%10];s=filt(sat(filt(h,200,"low"),5),[90,420],"band");put("body",mixl((lev(h,g),0),(lev(s,g-4),0)),f)
def loopbed(x,a,d,xf=.5):
    "seamless loop of x[a:a+d] covering the whole reel (circular), unit RMS"
    x=st(x)[int(a*SR):int((a+d)*SR)];e=np.sqrt(uniform_filter1d((x**2).mean(1),SR//2));x=x/(e[:,None]+1e-4);n=int(xf*SR);r=np.linspace(0,1,n)[:,None];y=x
    while len(y)<L+n:y=np.concatenate([y[:-n],y[-n:]*(1-r)**.5+x[:n]*r**.5,x[n:]])
    y=y[:L+n];y[:n]=y[:n]*r**.5+y[L:L+n]*(1-r)**.5;y=y[:L];return y/np.sqrt((y**2).mean())
# ---------------------------------------------------------------- beds (frame -> amplitude, circular: f1129 meets f1)
park=loopbed(F("dna",128942,True),5,60)          # a real park: soft wind, birds, far road hum
birds=loopbed(F("dna",548383,True),0,60)
uw=loopbed(F("ripcurrent",482116,True),1,40)      # inside the body: muffled water
river=loopbed(st(F("ripcurrent",523022)),0,11.5,.3) # blood flow = a rushing river, low-passed
sky=loopbed(F("freefall",169913,True),1,20)       # real air rush of a skydive
wind=loopbed(F("cactus",697217,True),2,50)        # open-plain wind, low-passed into a space rumble
tone=loopbed(F("veins",744447,True),1,30)         # soft room tone (lab sets)
B_PARK=env({1:.8,116:.8,120:0,210:0,212:.8,316:.75,319:0,492:0,494:.7,541:.7,556:.15,566:0,1062:0,1068:.6,1100:.8,1129:.8})
B_INS=env({1:0,119:0,122:.8,209:.8,211:0,318:0,320:.6,478:.6,492:.3,494:0,1129:0})
B_RIV=env({1:0,318:0,320:.9,370:.9,390:.55,478:.55,488:.2,494:0,1129:0})
B_TONE=env({1:0,121:0,122:.6,210:.6,211:0,318:0,320:.5,492:.5,494:0,1129:0})
B_SKY=env({1:0,540:0,544:.5,556:1.,566:1.1,575:.35,700:.2,790:0,1030:0,1036:.3,1046:.8,1058:1.2,1063:1.3,1066:.4,1072:0,1129:0})
B_SPACE=env({1:0,570:0,580:.8,786:.8,800:.55,1029:.55,1040:.3,1060:0,1129:0})
for x,e,g,b in((park,B_PARK,-27,"amb"),(birds,B_PARK,-33,"amb"),(lp(uw,700),B_INS,-25,"body"),(lp(river,900),B_RIV,-25,"body"),(lp(tone,3000),B_TONE,-34,"amb"),
               (hp(sky,120),B_SKY,-24,"amb"),(lp(wind,320),B_SPACE,-24,"amb")):
    BUS[b][:L]+=x*e[:,None]*db(g)
# ---------------------------------------------------------------- cue sources
ropew=F("dna",473583);snatch=F("dna",802697);tight=F("dna",337668);lasso=F("dna",719638);stretchx=F("dna",676987);leather=F("dna",559079)
bub=F("dna",842794);bub1=F("dna",683587);rocket=F("dna",494827);fire=F("dna",698209)
ting=F("cactus",170237);chime=F("cactus",398496);squel=F("splinter",649982);splat=F("splinter",719131);slap=F("ripcurrent",860091);clasp=F("ripcurrent",851645)
deep=F("splinter",877977);deep2=F("splinter",523978);rev=F("freefall",446010)
# --- S01-S03 hook (1-103): thread whips out of the fingertip, chases up, coils taller than you
put("hit",big(-11),2);put("hit",drum(-14,True),2);label(2,-24)     # v2: a real impact on frame 1 (was one drum at -15)
rise(-26,2,-18,2.2,1714,1.4)                                          # v2: riser over "Right now." that wraps into the f1 hit (loop pull)
put("foley",lev(cut(ropew,0,.45,.002,.2),-15),9,al=0);whoosh(1469,11,-15,.9,.2,.08);put("hit",drum(-17,True),11)
put("foley",lev(cut(lasso,0,1.6,.01,.5),-21),14,.25)
whoosh(2604,38,-14,1.1,0,.3);hit_at(snatch,0,1.5,.4,-20,49,.1)
rise(52,64,-20,1.8);put("hit",big(-13),64);whoosh(2605,64,-16,1.2,0,.25)
put("foley",lev(cut(tight,0,2.2,.02,.8),-24),76,-.1)
# --- S04 dive into the cell (104-210): skin whoosh f120, glide, "2 M" f136, super-coil 166-184, speck f187
rise(100,120,-17,2.2,1714,1.4);whoosh(2607,118,-13,1.1,0,.3);put("hit",drum(-17,True),121)
whoosh(1474,124,-21,1.3,-.2);label(136,-22);put("hit",drum(-18),136)
put("foley",lev(cut(leather,1.0,1.9,.05,.6),-23),164,.1);put("foley",lev(cut(stretchx,0,1.4,.02,.5),-22),174,-.1);rise(176,187,-21,2.2,1490,1.2)
put("hit",mixl((drum(-16,True),0),(drum(-18),0)),187);put("fx",lev(cut(ting,0,2.0,.001,1.4),-20),187,al=onset(ting,.3));put("fx",lev(cut(chime,0,2.4,.001,1.6),-28),189,.2,al=onset(chime,.3))
# --- S05 burst (211-305): back on the lawn, threads burst from every cell f229, braid, tie f260, knot f275
whoosh(2604,209,-14,1.2,0,.4)                                          # v3: on the new join (206 is cut)
rise(216,229,-19,2.,1714,1.4);put("hit",big(-12),229)
rng=np.random.default_rng(5)
for k in range(9):whoosh([1469,1468,1471][k%3],229+k*1.7,-24-k*.6,.8+.1*(k%3),rng.uniform(-.6,.6),.06)
put("foley",lev(cut(lasso,0,2.3,.01,.6),-19),238,-.2);put("foley",lev(cut(lasso,0,2.3,.01,.6),-22),250,.25)
hit_at(snatch,0,1.5,.4,-17,260,0);put("hit",drum(-17),260)
put("foley",lev(cut(tight,0,2.0,.01,.6),-19),270,al=0);put("hit",drum(-14),275);whoosh(1469,275,-20,.9,0,.06)
hit_at(snatch,1.5,4.2,.4,-22,286,.1)
# --- S06 STOP (306-389): "Except," music cut + freeze, rope flickers, red cover f318, inside the vessel, "NO DNA" f363
put("hit",lev(dec(cut(mk(1686),0,1.4,.001,.8),.5),-17),306);put("fx",lev(hp(cut(uw,5,.45,.02,.3),2000),-30),306)
for f in(309,312,315):tick(f,-29,0)
whoosh(2607,316,-14,1.1,0,.25);put("hit",drum(-18,True),319)
for i,f in enumerate((325,346,370)):heart(f,-21,i)                       # v3: 322 is cut
label(363,-21);put("hit",drum(-16,True),363)
# --- S07 red cell spits out its nucleus (390-479): squeeze 403-409, throw f411, oxygen bubbles 447-465
whoosh(1474,390,-21,1.2,.2)
for i,f in enumerate((398,420,440,457,479)):heart(f,-20+i*.6,4+i)       # v2: the heartbeat speeds up into "three trillion"
put("foley",lev(cut(leather,3.0,.9,.03,.3),-22),402)
hit_at(squel,0,3,.5,-15,411,0,"hit");put("hit",big(-17),411);whoosh(1469,411,-17,.9,-.2,.06);label(411,-24,-.2);put("hit",drum(-17),411)
for k in range(10):
    f=447+k*1.8;t=rng.uniform(.5,30.);hit_at(bub,t,t+1.5,.12,-24-rng.uniform(0,5),f,rng.uniform(-.5,.5),"fx")
hit_at(bub1,0,.4,.2,-21,453,0,"fx");put("foley",lev(cut(splat,0,.55,.002,.3),-27),460)
# --- S08 three trillion, rope launches (480-555)
whoosh(2604,480,-14,1.25,0,.5);rise(486,492,-21,2.)
label(503,-21);put("hit",big(-13),503)
put("foley",lev(cut(tight,0,2.4,.02,.6),-20),518);put("foley",lev(cut(stretchx,0,1.4,.02,.5),-21),530,.1);rise(528,542,-16,2.2,1714,1.3)
put("hit",big(-10),542);put("fx",lev(dec(cut(rocket,0,2.6,.005,1.2),1.1),-17),542);whoosh(2607,542,-13,1.0,0,.15);put("foley",lev(cut(ropew,0,.45,.002,.2),-16),541)
# --- S09 the ride (556-709): Moon f583, Sun f608 (fire), Jupiter f631, Saturn f656, Neptune f681; km counter ticks
whoosh(2605,553,-15,1.3,0,.4);whoosh(1471,566,-17,1.2,0,.3)
for f,w,p in((583,579,-.4),(608,604,.4),(631,628,-.4),(656,653,.4),(681,678,-.4)):   # v2: every planet is a heavy pass-by (was a -18 drum)
    whoosh(2604,w,-13,1.0,p,.35);put("hit",big(-16),w);label(f,-25,p)                    # lands just BEFORE the name so the word stays clear
put("fx",lev(lp(cut(fire,30,2.8,.2,1.4),2500),-18),600,.3)
kmf=[574+i*(1-i/80)**.5*2.2 for i in range(0,60)]
for f in kmf:
    if f<786:tick(f,-27)                                                 # v2: the counter ticks are heard (-33 -> -27)
# --- S10 slow down, runs out by Pluto (710-845)
whoosh(1474,710,-18,1.4,0,.5)
put("hit",big(-12),786);label(786,-20)                                   # v2: the counter LOCKS with a hit
whoosh(2605,800,-17,1.3,.2,.4);put("hit",big(-15),823)
# --- (v3 edit: S11 New Horizons, old 846-1028, is cut) S12 the rope reels back (old 1029-1077), loop
rise(1029,1040,-13,1.6,2604,1.6)                                         # reversed whoosh starts right at the cut
put("hit",drum(-14),1030);hit_at(snatch,0,1.5,.4,-15,1030,0)             # a snap on the cut: the rope yanks back
put("foley",lev(cut(stretchx,0,1.4,.02,.5)[::-1],-20),1031)
for f in(1046,1052,1057):whoosh(2607,f,-19,.9,0,.12)        # v2: under "all of it is folded": -4 dB
whoosh(2604,1061,-16,1.1,0,.2);rise(1066,1077,-15,2.2,1714,1.2)
hit_at(slap,0,1.5,.3,-13,1077,0,"hit");put("hit",big(-12),1077)
heart(1105,-22,2)
for f,g in((102,-19),(304,-20),(484,-17)):whoosh(1469,f,g,.85,0,.05)   # v3: a swish sells each trimmed join
# ---------------------------------------------------------------- v3 edit: cut every bus (old timeline -> new), exact lengths
XF=int(.012*SR);_r=np.linspace(0,1,XF)[:,None]
SEG=ED.segs_samples(at);SEG[-1]=(SEG[-1][0],None)          # last kept range runs on into the tail (wrap region)
def ecut(b):
    out=[]
    for k,(i,j) in enumerate(SEG):
        y=b[i:j].copy()
        if k>0:y[:XF]*=np.sin(_r*np.pi/2)
        if k<len(SEG)-1:y[-XF:]*=np.cos(_r*np.pi/2)
        out.append(y)
    return np.concatenate(out)
for k in BUS:BUS[k]=ecut(BUS[k])
N2=ED.N;L2=N2*SR//30;X2=len(BUS["hit"])
fr2=1+np.arange(L2)/SR*30
def env2(pts):k=sorted(pts);return np.interp(fr2,k,[pts[q] for q in k])
# ---------------------------------------------------------------- music on the NEW timeline: a leberch pulse, full from frame 1
import librosa
MFILE={"suspense":"leberch-suspense-mystery-375354.mp3","darkness":"leberch-darkness-mystery-355606.mp3"}[MUSIC]
MU=load(A+"derinkuyu/audio/"+MFILE)
_y=MU.mean(1)[::2].astype(np.float32);_t,_bf=librosa.beat.beat_track(y=_y,sr=SR//2,start_bpm=120);BT=librosa.frames_to_time(_bf,sr=SR//2)
def norm(m):lv=np.sqrt(uniform_filter1d((m**2).mean(1),3*SR))[:,None]+1e-4;m=m/lv**.5;return m/np.sqrt((m[SR*20:SR*90]**2).mean())
MU=norm(MU);bn=lambda t:float(BT[np.argmin(np.abs(BT-t))])
fm=int(.012*SR)
def mseg(pos,a,b,fi=fm,fo=fm,g=1.):
    i,j=at(a),at(b);k=int(pos*SR);y=MU[k:k+j-i].copy();n1,n2=max(fi,1),max(fo,1)
    y[:n1]*=np.sin(np.linspace(0,1,n1)*np.pi/2)[:,None];y[-n2:]*=np.cos(np.linspace(0,1,n2)*np.pi/2)[:,None];BUS["mus"][i:i+len(y)]+=y*g
n_=lambda f:ED.new(f)                             # landmarks are OLD frames; the music runs continuously on the new timeline
EXC,RED,LAU,RB,SLAP=n_(306),n_(479),n_(542),n_(1029),n_(1077)
P1=bn(6.0)-1/30                                   # the frame-1 hit (f2) sits on a beat
mseg(P1,1,EXC,fm,int(.03*SR))                     # hard cut on "Except,"
b542=bn(P1+60.);P2=b542-(LAU-RED)/30              # fresh bars; a beat lands on the launch
mseg(P2,RED,RB,int(.35*SR),int(.03*SR))           # back under the red cell (quiet), drop on the launch, through Pluto
te=P2+(RB-RED)/30;rw=MU[int((te-2.2)*SR):int(te*SR)][::-1];rw=stretch(rw,.66)[:at(SLAP)-at(RB)]
rw=rw*np.linspace(.3,1,len(rw))[:,None]**1.5;BUS["mus"][at(RB):at(RB)+len(rw)]+=lp(rw,3000)*.75   # rewind under the reel-back
mseg(P1-(N2+1-(SLAP+1))/30,SLAP+1,N2+1,int(.2*SR),1)   # pre-roll of the bars that open f1: seamless loop
MV0={1:1.0,91:1.0,120:.85,186:.85,187:1.05,229:1.15,275:1.1,295:1.05,306:0,381:0,390:.5,470:.65,480:.7,541:1.0,542:1.3,556:1.2,700:1.05,786:1.0,800:.85,845:.85,1029:.85,1076:1.0}
MV={n_(k):v for k,v in MV0.items() if n_(k) is not None and n_(k)!=RED};MV.update({EXC-1:1.05,EXC:0,RED-1:0,RED:.5,SLAP:0,SLAP+1:.7,N2:1.0})
BUS["mus"][:L2]*=env2(MV)[:,None]*db(-18+MUSG)
# ---------------------------------------------------------------- hierarchy, wrap, duck, sum (new frames)
TRIM=dict(hit=-4.5+SFXG,fx=1.+SFXG,foley=-2.+SFXG,wh=-5.+SFXG,amb=0.,body=0.,mus=0.)
HERO={ED.new(k):v for k,v in {2:3,11:3,64:3,121:2,187:5,229:5.5,275:2.5,306:2,363:2.5,411:5.5,503:2.5,542:4.5,579:2,604:2.5,628:2,653:2,678:2,786:3,823:2,1030:3,1077:4}.items() if ED.new(k) is not None}
gain=np.zeros(X2)
for f_,g_ in HERO.items():i_=at(f_)-int(.02*SR);j_=at(f_)+int(.4*SR);gain[i_:j_]=np.maximum(gain[i_:j_],g_)
gain=uniform_filter1d(gain,int(.03*SR));hook=np.interp(1+np.arange(X2)/SR*30,[1,100,110,1e5],[2.5,2.5,0,0])
for k_,v_ in TRIM.items():BUS[k_]*=db(v_+np.zeros(X2)+(hook if k_!="mus" else 0)+(gain if k_=="hit" else gain*.4 if k_ in("fx","wh") else 0))[:,None]
for k in BUS:b=BUS[k];e=b[L2:2*L2];b[:len(e)]+=e;BUS[k]=b[:L2]
v=subprocess.run(["ffmpeg","-v","error","-i",R+"dna/dna_vo_LOCKED.wav","-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE,check=True).stdout;vo=np.frombuffer(v,np.float32).reshape(-1,2).astype(float);vo=np.pad(vo,((0,max(0,X-len(vo))),(0,0)))[:X]
vo=ecut(vo)[:L2]
ve=np.sqrt(uniform_filter1d((vo**2).mean(1),int(.03*SR)));ve=maximum_filter1d(ve,int(.16*SR));ve=uniform_filter1d(ve,int(.07*SR));act=np.clip(ve/db(-24),0,1)
SOSL=butter(2,280,"low",fs=SR,output="sos")
def duck(x,lo,hi,a=act):l=sosfiltfilt(SOSL,x,axis=0);return l*db(-lo*a)[:,None]+(x-l)*db(-hi*a)[:,None]
for k_,c_ in(("hit",db(-5.5)),("wh",db(-10)),("foley",db(-12)),("fx",db(-14))):BUS[k_]=np.tanh(BUS[k_]/c_)*c_
h=np.abs(BUS["hit"]).max(1);hs=uniform_filter1d(h,int(.004*SR));tr=hs>2.2*np.roll(uniform_filter1d(h,int(.12*SR)),int(.07*SR))+db(-26);gate=maximum_filter1d(tr.astype(float),int(.06*SR));gate=uniform_filter1d(gate,int(.012*SR));acth=act*(1-.75*gate)
B=dict(hit=duck(BUS["hit"],1.5,10,acth),fx=duck(BUS["fx"],2,9),foley=duck(BUS["foley"],1.5,8),wh=duck(BUS["wh"],1,4),mus=duck(BUS["mus"],2,6),amb=duck(BUS["amb"],2,8),body=duck(BUS["body"],2,7))
bed=sum(B.values());mono_low=lambda x:np.stack([(x[:,0]+x[:,1])/2+hp((x[:,0]-x[:,1])/2,150),(x[:,0]+x[:,1])/2-hp((x[:,0]-x[:,1])/2,150)],-1)
bed=mono_low(bed);mix=vo+bed
def save(x,p):subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",p],input=x.astype(np.float32).tobytes(),check=True)
def meas(p):
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],stderr=subprocess.PIPE,text=True,encoding="utf8",errors="ignore").stderr[-900:];return [float(re.search(k+r":\s+(-?[\d.]+)",e).group(1)) for k in(" I","LRA","Peak")]
def lim(x,c):
    pk=np.abs(x).max(1);w=int(.005*SR);g=np.minimum(1,c/np.maximum(maximum_filter1d(pk,2*w+1,mode="wrap"),1e-9));a=np.exp(-1/(.06*SR));y=np.empty_like(g);s=1.
    for i in range(len(g)):s=g[i] if g[i]<s else 1-(1-s)*a if 1-(1-s)*a<g[i] else g[i];y[i]=s
    return x*uniform_filter1d(y,w,mode="wrap")[:,None],y
g=1.;OUT=O+f"dna_mix_{VER}.wav"
for q in range(8):
    y,gr=lim(mix*g,db(-3.0));save(y,OUT);I,lra,tp=meas(OUT);print("I",I,"LRA",lra,"TP",tp,"maxGR",round(-20*np.log10(gr.min()),1))
    if abs(I+14.5)<.12:break
    g*=db(-14.5-I)
os.makedirs(O+"stems",exist_ok=True)
for k,b in B.items():save(b*g,O+f"stems/{VER}_{k}.wav")
# ---------------------------------------------------------------- report
bp=lambda x:sosfilt(butter(2,[600,5000],"band",fs=SR,output="sos"),x,axis=0);ph=lambda x:sosfilt(butter(4,[300,7000],"band",fs=SR,output="sos"),x,axis=0);rms=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
W=[dict(w,start=ED.t_new(w["start"]),end=ED.t_new(w["end"])) for w in json.load(open(R+"dna/dna_timestamps.json",encoding="utf-8"))["words"]];W=[w for w in W if w["start"] is not None and w["end"] is not None]
V,Bd=bp(vo),bp(bed);mg=[(rms(V[int(w["start"]*SR):int(w["end"]*SR)])-rms(Bd[int(w["start"]*SR):int(w["end"]*SR)]),w["word"],round(w["start"]*30)+1) for w in W]
print("speech margin 600-5k: median %.1f dB"%np.median([x[0] for x in mg]),"| worst",[(w,f,round(x,1)) for x,w,f in sorted(mg)[:10]])
P=ph(y.mean(1))
for f in sorted(HERO):a=at(f);print(f"{f:5d} full {rms(y[a:a+9600]):6.1f} phoneMono {rms(P[a:a+9600]):6.1f}")
print("seam step",np.abs(y[0]-y[-1]).max().round(4),"typ",np.abs(np.diff(y[:4800],axis=0)).max().round(4))
mm=(y[:,0]+y[:,1])/2;print("mono fold-down vs stereo (dB):",round(rms(mm)-rms(y),2))
