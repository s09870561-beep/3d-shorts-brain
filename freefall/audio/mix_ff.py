# FINAL sound, free-fall reel. Real recordings only (CC0 Freesound / Mixkit), built on the sniper release template.
# -> freefall/audio/freefall_mix_v1.wav + stems. The locked voice-over is only added, never processed.
MUSG=0.
import numpy as np,subprocess,re,os,json
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
R="D:/3d shorts/"; S=R+"assets/sniper/sfx/"; FF=R+"assets/freefall/sfx/"; D=R+"assets/derinkuyu/audio/"; O=R+"freefall/audio/"; os.makedirs(O,exist_ok=True)
SR=48000; N=1097; L=N*SR//30; X=L+8*SR; rng=np.random.default_rng(7)
db=lambda v:10**(v/20); at=lambda f:int(round((f-1)/30*SR)); T=lambda s:np.arange(int(s*SR))/SR
_c={}
def load(p):
    if p not in _c: _c[p]=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float)
    return _c[p].copy()
fs=lambda i:load(S+f"fs_{i}.mp3"); mk=lambda i:load(S+f"mk_{i}.wav")
def filt(x,fc,k,o=2): return sosfilt(butter(o,fc,k,fs=SR,output="sos"),x,axis=0)
st=lambda x:np.stack([x,x],-1) if x.ndim==1 else x
def cut(x,a,d,fi=.004,fo=.08):                       # slice with fades (seconds)
    y=st(x)[int(a*SR):int((a+d)*SR)].copy(); n=len(y); t=np.arange(n)/SR; return y*(np.clip(t/fi,0,1)*np.clip((n/SR-t)/fo,0,1)**1.5)[:,None]
def lev(x,target,w=.1):                              # loudest 100 ms window -> target dBFS RMS
    x=st(x); e=uniform_filter1d((x**2).mean(1),max(1,min(int(w*SR),len(x)))); return x*db(target)/np.sqrt(e.max()+1e-12)
def onset(x,th=.25): a=np.abs(st(x)).max(1); return int(np.argmax(a>th*a.max()))
def peak(x): a=uniform_filter1d(np.abs(st(x)).max(1),int(.02*SR)); return int(a.argmax())
BUS={k:np.zeros((X,2)) for k in ("hit","fx","foley","air","wh","mus","amb")}
def put(b,x,f,pan=0.,al=0):                          # al = sample inside x that must land on frame f; everything past L wraps to the start
    x=st(x)*[min(1,1-pan),min(1,1+pan)]; i=at(f)-al
    if i<0: BUS[b][L+i:L]+=x[:-i]; x=x[-i:]; i=0     # circular
    n=min(len(x),X-i); BUS[b][i:i+n]+=x[:n]
def stretch(x,k): n=int(len(x)*k); i=np.linspace(0,len(x)-1,n); return np.stack([np.interp(i,np.arange(len(x)),st(x)[:,c]) for c in (0,1)],-1)  # tape speed: k>1 = slower and lower
def mixl(*p):
    n=max(len(x)+o for x,o in p); y=np.zeros((n,2))
    for x,o in p: y[o:o+len(x)]+=x
    return y
def auto(pts,f0,f1): i,j=at(f0),at(f1); k=sorted(pts); return np.interp(1+np.arange(i,j)/SR*30,k,[pts[q] for q in k])
# ---------------------------------------------------------------- instruments, all built on recordings
bar=fs(169170); b1=cut(bar,14.15,1.6,.002,.5); b2=cut(bar,25.15,1.4,.002,.5); tailr=fs(876002)
def sat(x,g): return np.tanh(x/np.abs(x).max()*g)/np.tanh(g)
def rifle(src=b1,tail=-16):                          # real .50 Barrett 6 m away + real open-field echo + drum weight
    o=onset(src,.3); s=sat(src[max(0,o-96):],2.6); low=filt(mk(563)[onset(mk(563),.4):],110,"low"); t=cut(tailr,.12,6.0,.06,2.5)
    return mixl((lev(s,-9.5,.05),0),(lev(low[:int(1.5*SR)],-15),60),(lev(t,tail),int(.05*SR)))
def far():                                           # the same shot heard from 3.5 km: no crack, only the rolling thump
    a=fs(876006); a=filt(a[onset(a,.3):],1500,"low"); b=fs(541164); b=filt(b[onset(b,.1):],1100,"low"); c=filt(b2[onset(b2,.3):],420,"low"); return mixl((lev(cut(a,0,4.6,.002,2),-14.5),0),(lev(cut(b,.0,3.2,.01,1),-20),int(.22*SR)),(lev(c,-16.5),0))
dr=mk(563); dr=dr[max(0,onset(dr,.4)-48):int(2.4*SR)]
def drum(g,low=False): x=filt(dr,180,"low") if low else dr; return lev(x*np.clip(np.linspace(6,0,len(x)),0,1)[:,None],g)
def big(g): x=mk(1686); x=cut(x[onset(x,.4):],0,2.0,.001,1.2); return mixl((lev(x,g-2),0),(drum(g),0))
def slam(f,g=-15.5):                                 # clock slams: drum + metal lock, pulled in by a short reversed breath of air
    put("hit",drum(g),f); m=mk(2858); put("fx",lev(m,-27,.05),f,al=onset(m,.5)); w=mk(1468); w=w[:peak(w)]; put("fx",lev(w[-int(.28*SR):],-27)*np.linspace(0,1,len(w[-int(.28*SR):]))[:,None]**2,f,al=len(w[-int(.28*SR):]))
def whoosh(i,f,g,k=1.,pan=0.,b="fx",mx=None):
    x=stretch(mk(i),k) if k!=1 else mk(i); p=peak(x)
    if mx: a=max(0,p-int(mx*SR)); x=x[a:]; p-=a; x=x*np.clip(np.arange(len(x))/(.02*SR),0,1)[:,None]
    put(b,lev(x,g),f,pan,p)
def passby(f,g,pan,k=1.):                            # recorded bullet pass: starts at the crack, pitch falls away
    x=fs(505238); x=x[int(.585*SR):]; x=stretch(x,k); p0,p1=(pan*.2,pan); w=np.linspace(0,1,len(x))**.4; pn=p0+(p1-p0)*w; x=x*np.stack([np.minimum(1,1-pn),np.minimum(1,1+pn)],-1); put("hit",lev(x,g,.05),f)
hb=mk(490)
def heart(f,g):                                      # recorded heart; a saturated copy keeps it audible on a phone
    h=cut(hb,0,.75,.001,.2); s=filt(sat(filt(h,200,"low"),5),[90,420],"band"); put("hit",mixl((lev(h,g),0),(lev(s,g-3),0)),f)
sand=filt(fs(627070),500,"high")
def grit(f,g,d,t0=11.4,pan=0.,hp=0): x=cut(sand,t0,d,.03,d*.6); put("foley",lev(x,g),f,pan)
slp=filt(mk(2236),180,"high"); sl2=filt(mk(1909),180,"high")
def breath(f,g,which=0,k=1.): put("foley",lev(stretch([cut(slp,.12,1.0,.08,.5),cut(slp,2.5,1.15,.1,.5),cut(sl2,2.0,1.35,.1,.6),cut(sl2,4.0,1.35,.1,.6)][which],k),g),f)
cl=fs(556711); fl=fs(701647)
def tick(f,g=-33): x=mk(2857); x=filt(cut(x,onset(x,.3)/SR-.002,.06,.001,.03),900,"high"); put("fx",lev(x,g,.02),f,.1)
def click(f,g,i=1664): x=mk(i); put("foley",lev(cut(x,max(0,onset(x,.3)/SR-.003),.16,.001,.08),g,.02),f)
def air(f0,f1,lo,hi,e,g,pan=None,seed=1):            # bullet air: turbulent noise riding on a recorded rush
    n=at(f1)-at(f0); x=filt(np.random.default_rng(seed).standard_normal((n,2)),[lo,hi],"band"); r=mk(1474)[int(.7*SR):int(1.5*SR)]; r=np.tile(np.concatenate([r,r[::-1]]),(n//(2*len(r))+1,1))[:n]; r=filt(r,[lo,hi],"band"); x=x/x.std()+1.2*r/r.std(); x=x*auto(e,f0,f1)[:,None]*db(g)/x.std()
    if pan: p=auto(pan,f0,f1); x=x*np.stack([np.minimum(1,1-p),np.minimum(1,1+p)],-1)
    put("air",x,f0)
def tone(f0,f1,hz,e,g,pan=0.):
    h=auto(hz,f0,f1); t=np.cumsum(h)/SR; x=(np.sin(2*np.pi*t)+.35*np.sin(4.01*np.pi*t)+.12*np.sin(6.02*np.pi*t))*auto(e,f0,f1)*db(g); put("fx",x,f0,pan)
pop=load(D+"sfx/mixkit-explainer-video-pops-whoosh-light-pop-3005.wav")
def label(f,g=-25): put("fx",lev(pop,g),f,al=onset(pop,.3))

# ================================================================ FREE FALL cues
ff=lambda i:load(FF+f"fs_{i}.mp3")
def mono(x): x=st(x); c=np.corrcoef(x[:,0],x[:,1])[0,1] if x.std()>0 else 1; return st(x.mean(1) if c>.6 else x[:,0])
def seg(i,a,d,fi=.003,fo=.15): return cut(mono(ff(i)),a,d,fi,fo)
def dec(x,tau): x=st(x); return x*np.exp(-np.arange(len(x))/SR/tau)[:,None]
def wh(i,f,g,k=1.,pan=0.,mx=None): whoosh(i,f,g,k,pan,"wh",mx)
def rise(f0,f1,g,p=2.,src=1714,k=1.6):               # reversed, slowed real whoosh that swells into f1 and stops dead
    x=stretch(mk(src),k)[::-1]; n=at(f1)-at(f0); q=peak(x); x=x[max(0,q-n):q]; x=x*np.linspace(0,1,len(x))[:,None]**p; put("wh",lev(x,g),f1,al=len(x))
# ---- wind: two real skydive recordings, one seamless bed; a = body, b = hiss. Automation is circular (f1097 -> f1)
def bed_loop(x,a,d):
    x=mono(x)[int(a*SR):int((a+d)*SR)]; e=np.sqrt(uniform_filter1d((x**2).mean(1),SR//2)); x=x/(e[:,None]+1e-4); xf=SR//2; r=np.linspace(0,1,xf)[:,None]; y=x
    while len(y)<L+xf: y=np.concatenate([y[:-xf],y[-xf:]*(1-r)**.5+x[:xf]*r**.5,x[xf:]])
    y=y[:L+xf]; y[:xf]=y[:xf]*r**.5+y[L:L+xf]*(1-r)**.5; return y[:L]/np.sqrt((y[:L]**2).mean())
w1=bed_loop(ff(811077),21,30); w2=bed_loop(ff(169913),.2,9.6); sk=np.roll(w2,int(.011*SR),axis=0)
def band(x,lo,hi): y=sosfiltfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x,axis=0); return y/np.sqrt((y**2).mean())
lowb=band(w1,70,480); midb=band(w2,350,1700); hib=band(w1,1500,7500); wide=np.stack([midb[:,0],.5*midb[:,0]+.5*band(sk,350,1700)[:,0]],-1)
#      frame: (body, mid, hiss) amplitude
WA={1:(.95,.85,.55),14:(1.2,1.15,.85),26:(1.6,1.6,1.3),27.6:(1.7,1.7,1.4),28.6:(.25,.2,.2),38:(.4,.45,.35),44:(.55,.55,.32),70:(.5,.5,.3),74:(.6,.6,.4),92:(1.2,1.2,1.),99:(1.6,1.6,1.4),101.6:(1.7,1.7,1.5),102.4:(0,0,0),126:(0,0,0),128:(.5,.5,.4),140:(.7,.6,.35),170:(.6,.55,.3),174:(.4,.38,.16),208:(.36,.36,.15),238:(.42,.42,.2),241:(.8,.8,.5),288:(1.,1.,.65),290:(1.1,1.1,.75),334:(1.3,1.3,.9),337:(.7,.3,.08),398:(.62,.27,.07),401:(1.05,1.,.6),430:(.6,.6,.3),434:(.5,.5,.25),455:(.85,.9,.4),478:(.9,.95,.45),482:(1.,1.05,.5),485:(1.3,1.25,.7),500:(.7,.7,.35),534:(.5,.5,.22),538:(.6,.6,.3),582:(.5,.5,.22),586:(.55,.55,.25),617:(.5,.5,.22),620:(.45,.45,.2),645:(.8,.8,.5),662:(1.3,1.3,1.),664.4:(1.3,1.3,1.),665:(0,0,0),690:(.05,.05,.02),696:(.5,.5,.3),735:(.6,.6,.35),741.5:(.7,.7,.4),743:(.06,.06,.03),760:(.1,.1,.05),764:(.3,.1,.015),799:(.28,.1,.015),802:(.5,.5,.22),838:(.5,.5,.22),892:(.75,.75,.4),894:(.1,.05,0),912:(.2,.08,0),913:(0,0,0),950:(0,0,0),962:(.05,.05,.01),1020:(.1,.1,.03),1044:(.22,.22,.09),1066:(.42,.42,.2),1071:(.2,.2,.1),1073:(.4,.4,.2),1083:(.55,.5,.3),1097:(.93,.83,.53),1098:(.95,.85,.55)}
k=sorted(WA); fr=1+np.arange(L)/SR*30
for j,(b,g) in enumerate(((lowb,-21),(wide,-22.5),(hib,-27))): BUS["air"][:L]+=b*np.interp(fr,k,[WA[q][j] for q in k])[:,None]*db(g)
fl1=mono(load(S+"fs_701647.mp3")); flg=mono(ff(154794))
def flap(f0,f1,e,g,t0=1.,hp=350): x=filt(flg,hp,"high")[int(t0*SR):int(t0*SR)+at(f1)-at(f0)]; x=x/np.sqrt((x**2).mean()+1e-12)*auto(e,f0,f1)[:,None]*db(g); put("foley",x,f0)
def tickrun(f0,f1,n,g,p=1.):
    for q in np.linspace(0,1,n)**p*(f1-f0)+f0: tick(q,g)
# ---- S01  the ground (the rush already started at f1072)
put("hit",mixl((drum(-14.5),0),(lev(cut(mk(2498),0,1.2,.002,.6),-19),0)),4); tick(1,-25); tick(14,-23); put("hit",drum(-14),14); put("hit",big(-13),22); rise(6,27.6,-12.5,1.6)
# S01B  yanked back up four miles
x=mk(1686); wh(2607,28,-12.5,1.1,mx=.12); wh(1714,32,-11.5,1.15,mx=.4); rv=dec(mk(1489),1.)[::-1]; tickrun(28.5,40,11,-25,.8); slam(40,-12.5); label(40,-24)
flap(41,72,{41:.6,56:1,72:.8},-33,4); wh(2605,67,-17,1.)
# S01C  dive at the glass
for q in (80,86,90.5,94,96.5,98.5,100): tick(q,-25)
rise(76,101.8,-12,1.5); wh(1471,90,-17,1.1,-.2); tg=cut(filt(mono(ff(475443)),2500,"high"),13.0,.5,.002,.3); put("fx",lev(tg,-31,.04),79,.2)
# S02  boots on the glass: thud, crack, then almost nothing
th=seg(376607,.085,1.1,.002,.5); hg=seg(418194,0,.2,.001,.1); cr=lambda t,d:seg(677718,t,d,.002,d*.6)
put("hit",mixl((lev(th,-10.5,.06),0),(lev(hg,-17,.03),0),(drum(-13),0),(lev(cr(10.3,1.0),-19),int(.03*SR))),103)
put("hit",mixl((lev(cr(5.13,.7),-15,.05),0),(drum(-22,True),0)),111); put("hit",mixl((lev(cr(7.85,.9),-12.5,.05),0),(lev(seg(329744,5.0,.35),-19,.04),int(.05*SR)),(drum(-18),0)),119)
cs=filt(mono(ff(349905))[int(.3*SR):int(2.*SR)],1800,"high"); cs=stretch(cs,1.35); cs=cs[:at(127)-at(104)]; put("fx",lev(cs,-33)*np.linspace(1,.25,len(cs))[:,None],104)
# S03  what you fell from
wh(2607,128.5,-13,1.,0,mx=.15); rise(119.5,128,-17,2); wh(1714,134,-14,.95,mx=.6)
pl=mono(ff(213099)); p0=int(20.3*SR); pl=pl[p0-int(.75*SR):p0+int(3.*SR)]; n=len(pl); pl=sat(filt(pl,90,"high"),1.8); pl=pl*np.interp(np.arange(n)/SR*30+137-9,[128,134,142,157,172,181,n/SR*30+128],[0,.7,1,.85,.5,.06,0])[:,None]; put("foley",lev(pl,-14.5),142,al=int(.75*SR))
en=mono(ff(614743))[int(3.*SR):int(5.*SR)]; en=en*np.interp(np.arange(len(en))/SR*30,[0,5,18,38,56,60],[0,1,.8,.4,.08,0])[:,None]; put("foley",lev(filt(en,200,"high"),-20),134,.15)
fi=mono(ff(196619))[int(15*SR):int(16.6*SR)]; fi=fi*np.interp(np.arange(len(fi))/SR*30,[0,6,20,42,48],[0,1,.8,.2,0])[:,None]; put("foley",lev(filt(fi,300,"high"),-24),136,-.15); put("hit",drum(-15),157)
# S04  alone; the pack goes past
put("hit",drum(-16.5),173); label(173,-23); flap(174,239,{174:.2,210:.25,239:.4},-36,9)
pk=seg(620310,.3,1.2,.004,.5); sn=seg(596522,.43,.22,.002,.12); put("wh",lev(pk,-13.5),216,-.1,al=int(.12*SR)); put("foley",lev(filt(fl1[int(9.5*SR):int(10.6*SR)],250,"high")*np.linspace(1,0,int(10.6*SR)-int(9.5*SR))[:,None],-19),217,.35); put("hit",lev(sn,-18,.03),217)
# S05 S06  speed
slam(240,-14); flap(241,337,{241:.5,288:.9,334:1.2},-30,16); wh(1471,262,-17,1.15,.3); wh(1469,278,-18,1.1,-.3); rise(276,289,-17,1.8)
put("hit",big(-12.5),289); label(289,-22); wh(1468,290,-15); put("hit",drum(-17),294); rise(312,336,-14.5,1.5); wh(2607,335.5,-12,1.,-.3,mx=.3)
# S07  inside the mask
gm=mono(ff(435825)); br=lambda a,d,f,g:put("foley",lev(cut(filt(gm,120,"high"),a,d,.06,d*.5),g),f)
br(1.35,1.1,338,-21); br(2.95,1.5,364,-20.5); br(6.,1.1,384,-25); put("hit",drum(-17,True),362); tone(352,399,{352:196,362:196,368:165,399:165},{352:0,361:.8,366:1,390:.5,399:0},-35)
# S08 S09  slower, thicker
wh(2604,402,-14.5,1.35,mx=.5); put("hit",drum(-17),400); tone(400,431,{400:220,431:110},{400:0,405:1,420:.7,431:0},-33); flap(401,480,{401:1,430:.4,455:.6,478:.9},-33,28)
wh(1474,440,-19,1.2); wh(1489,455,-13.5,1.35); put("hit",drum(-18,True),455)
# S10  arms open
rise(472,482.6,-16,1.6); put("hit",mixl((lev(sn,-11.5,.03),0),(drum(-13),0),(lev(pk[int(.1*SR):],-15),int(.02*SR))),483); label(485,-22); put("foley",lev(filt(fl1[int(4.*SR):int(5.2*SR)],250,"high"),-20),486); flap(484,583,{484:1.3,500:.7,535:.45,583:.4},-31,38); tickrun(484,494,6,-30)
# S11  impact halves
wh(2604,540,-16,1.2,.2,mx=.6); wh(1490,557,-18,1.,0); put("hit",drum(-14.5),559); m=mk(2858); put("fx",lev(m,-22,.05),559,al=onset(m,.5)); label(560,-23)
# S12 S13  not the water
wh(2605,585,-14.5,1.); click(594,-21,2858); wh(1469,611,-19,1.1,-.2)
wh(2607,619.5,-19,.8,-.2,mx=.05); wh(2607,622,-16,.75,.2,mx=.08); put("hit",drum(-13.5),620); wh(1471,641,-18,1.2)
rise(640,664.4,-13,1.5)
sp=seg(637823,.585,3.2,.001,1.8); s2=seg(434978,.0,2.6,.001,1.6); put("hit",mixl((lev(dec(sp,.9),-10.5,.06),0),(lev(dec(s2,.7),-14,.06),int(.015*SR)),(big(-12),0),(lev(hg,-21,.03),0)),665)
# S14 S15  branches, snow
wh(2604,697,-17,.9,mx=.4)
pk9=mono(ff(369986)); pine=mono(ff(538890)); bc=mono(ff(660471))
def snap(f,g,src,t0,t1,d=.6,dr=None,pan=0.):         # the loudest snap between t0 and t1
    a=np.abs(src[int(t0*SR):int(t1*SR)]).max(1); p=int(t0*SR)+int(a.argmax()); x=src[max(0,p-int(.006*SR)):p+int(d*SR)]; x=x*np.clip(np.linspace(d/.12,0,len(x)),0,1)[:,None]; y=[(lev(x,g,.04),0)]
    if dr: y.append((drum(dr),int(.004*SR)))
    put("hit",mixl(*y),f,pan)
snap(708,-17.5,pk9,0,2,.6,None,.25); snap(721,-11,pine,22.5,24,.8,-14.5); put("foley",lev(cut(bc,2.0,1.1,.01,.6),-21),721.5,-.15); snap(727,-13.5,pine,0,2,.6,-19,-.2); snap(734,-12,bc,2.8,3.5,.7,-17,.2); snap(738,-18,pk9,12.5,13.5,.4)
for q,g in ((709,-19),(722,-17),(728,-18),(735,-17)): wh(1468,q,g,1.1)
sb=mono(ff(675895)); sb=sb[int(16.55*SR):int(17.9*SR)]; sh=seg(167076,0,1.3,.002,.8); put("hit",mixl((lev(sb,-11.5,.08),0),(lev(sh,-16,.05),int(.05*SR)),(drum(-13,True),int(.1*SR))),742,al=int(.12*SR))
wh(2604,756,-20,1.3,mx=.5); put("fx",lev(tg,-30,.04),758,.1)
# S16  ten seconds: heart, breath, clock. No music.
for q,g in ((764.5,-14.5),(781,-16.5),(796,-17.5)): heart(q,g)
br(2.95,1.5,770,-25); br(1.35,1.1,790,-28)
for q in (764,777,792): tick(q,-27)
# S17 S18  1943
wh(1714,800,-17,1.1,mx=.5); put("hit",big(-13.5),802); label(802,-24); flap(803,893,{803:.6,838:.6,893:1.1},-31,44); wh(1471,824,-20,1.3,-.3); put("hit",drum(-15),839); label(839,-24); wh(1469,866,-19,1.2,.3); rise(874,893,-17,1.6)
# S19  under the roof: room, then the shadow
tr_=load(D+"sfx/216605__martian__heavy-metal-trolley-rolling-rumbling.wav"); tr_=filt(filt(mono(tr_)[int(4*SR):int(4.8*SR)],70,"high"),420,"low"); tr_=tr_[:at(913)-at(894)]; put("fx",lev(tr_,-17)*np.linspace(.1,1,len(tr_))[:,None]**1.6,894); rise(896,912.6,-14,1.8); put("hit",drum(-18),894)
# S20  THE ROOF
g1=seg(336425,0,3.6,.0005,1.2); g2=seg(448004,.535,2.4,.0005,1.2); g3=seg(452670,.11,2.2,.0005,1.); me=mono(load(S+"mk_2858.wav"))
put("hit",mixl((lev(g1,-7.5,.06),0),(lev(dec(g2,.8),-11,.06),0),(lev(th,-11,.06),0),(drum(-10.5),0),(big(-11.5),0)),917)
sl=stretch(dec(g2,1.2),1.5); put("fx",lev(filt(sl,600,"high"),-19),919); put("fx",lev(stretch(filt(mono(ff(349905))[int(.1*SR):int(2.6*SR)],900,"high"),1.1),-25),921)
put("hit",mixl((lev(g3,-15,.06),0),(drum(-18),0)),936); put("hit",mixl((lev(cut(mk(2498),0,1.,.002,.5),-17),0),(drum(-18,True),0)),945)
# S21  shards settle, one finger
sd=mono(ff(336425)); ot=mono(ff(475443))
for q,t,g,p in ((951,2.2,-25,.3),(955,2.52,-29,-.3),(964,2.71,-27,.2),(973,3.08,-30,-.2)): put("fx",lev(cut(sd,t,.35,.004,.2),g,.04),q,p)
put("foley",lev(cut(cl,1.95,.5,.04,.25),-24),956); grit(957,-25,.5,11.5); put("foley",lev(cut(cl,1.4,.5,.04,.25),-27),966); heart(957,-19)
# S22 S23  he never saw it
breath(984,-31,2); put("hit",drum(-18.5),990); wh(2604,1022,-19,1.6); put("hit",drum(-18.5),1043); wh(1489,1052,-16.5,1.4); rise(1058,1071.6,-15,1.8)
# S24  you will
slam(1072,-12.5); label(1072,-23); wh(2607,1084,-13,.95,0,mx=.3); wh(1714,1087,-13,1.,mx=.5); tickrun(1080,1093,9,-26,.8); flap(1073,1098,{1073:.5,1098:1},-31,52); put("hit",drum(-15),1078)
for q in list(range(240,337,30))+list(range(436,480,30))+list(range(590,640,15)): tick(q,-33)
# ---------------------------------------------------------------- music: every re-entry is one of the track's own downbeats
m=load(D+"leberch-suspense-mystery-375354.mp3"); lv=np.sqrt(uniform_filter1d((m**2).mean(1),3*SR))[:,None]+1e-4; m=m/lv**.5; m/=np.sqrt((m[SR*20:SR*100]**2).mean()); db_=lambda k:36.49+2.1240*k
E1=db_(-5)
SEG=[(1,28,E1+26/30),(40,102.6,db_(0)),(157,240,db_(2)),(240,400,db_(7)),(400,483,db_(10)),(483,619,db_(15)),(619,665,db_(23)),(695,754,db_(12)),(802,894,db_(2)),(894,913,db_(23)),(980,1072,db_(10)),(1072,1098,E1)]
M={1:.85,24:1.,27.5:1.1,28:0,39.9:0,40:1.25,66:1.,74:.9,94:1.1,97:.25,102:0,156.9:0,157:1.1,172:1.,174:.8,208:.65,236:.6,240:1.15,288:1.,290:1.15,334:1.1,337:.6,358:.6,361.5:.5,362:.05,368:.1,376:.5,398:.6,400:1.1,430:.8,455:1.,480:.6,482.9:.2,483:1.25,535:1.,559:1.1,583:.8,618:.8,619:1.15,650:1.,660:.4,664.9:.05,665:0,694:0,696:.4,720:.9,741:.9,750:.35,754:0,801:0,802:1.,838:.8,840:1.,880:.95,893:1.1,894:.6,911:1.,912.8:.8,913:0,979:0,984:.3,1012:.6,1020:.6,1042:.75,1060:.95,1068:.5,1071.9:.1,1072:1.2,1080:1.,1098:.85}
fm=int(.012*SR)
for a,b,s0 in SEG:
    i,j=at(a),min(at(b),L); kk=int(s0*SR); y=m[kk-fm:kk+j-i].copy(); r=np.linspace(0,1,fm)[:,None]; y[:fm]*=np.sin(r*np.pi/2)
    if b!=1098: y[-fm:]*=np.cos(r*np.pi/2)
    if i==0: y=y[fm:]; BUS["mus"][:len(y)]+=y
    else: BUS["mus"][i-fm:i-fm+len(y)]+=y
BUS["mus"][:L]*=auto(M,1,1098)[:L][:,None]*db(-25+MUSG)
# ---------------------------------------------------------------- hierarchy: hero moments keep their size, everything else steps back (levels measured against the sniper master)
TRIM=dict(hit=-5.,fx=1.,foley=-6.,air=-6.5,wh=-7.); HERO={28:3,40:3,103:5,119:4,289:3,483:4,665:5,721:4.5,742:3.5,802:3.5,917:8.5,1072:4}; HOOKUP=1.5
gain=np.zeros(X)
for f_,g_ in HERO.items(): i_=at(f_)-int(.02*SR); j_=at(f_)+int((.9 if f_==917 else .4)*SR); gain[i_:j_]=np.maximum(gain[i_:j_],g_)
gain=uniform_filter1d(gain,int(.03*SR)); hook_=np.interp(1+np.arange(X)/SR*30,[1,125,135,1070,1073,1098,1099,1e5],[1,1,0,0,1,1,1,1])*HOOKUP
for k_,v_ in TRIM.items(): BUS[k_]*=db(v_+hook_+(gain if k_=="hit" else gain*.4 if k_ in("fx","wh") else 0))[:,None]
# ---------------------------------------------------------------- wrap tails, duck, sum
for k in BUS: b=BUS[k]; e=b[L:2*L]; b[:len(e)]+=e; BUS[k]=b[:L]
v=subprocess.run(["ffmpeg","-v","error","-i",R+"freefall/freefall_vo_LOCKED.wav","-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE,check=True).stdout; vo=np.frombuffer(v,np.float32).reshape(-1,2).astype(float); vo=np.pad(vo,((0,max(0,L-len(vo))),(0,0)))[:L]
ve=np.sqrt(uniform_filter1d((vo**2).mean(1),int(.03*SR))); ve=maximum_filter1d(ve,int(.16*SR)); ve=uniform_filter1d(ve,int(.07*SR)); act=np.clip(ve/db(-24),0,1)
SOSL=butter(2,600,"low",fs=SR,output="sos")
def duck(x,lo,hi,a=act): l=sosfiltfilt(SOSL,x,axis=0); return l*db(-lo*a)[:,None]+(x-l)*db(-hi*a)[:,None]
# big hits keep their first 70 ms untouched, so they crack and then step aside for the word
for k_,c_ in (("hit",db(-5.5)),("wh",db(-10)),("foley",db(-13)),("fx",db(-14))): BUS[k_]=np.tanh(BUS[k_]/c_)*c_
h=np.abs(BUS["hit"]).max(1); hs=uniform_filter1d(h,int(.004*SR)); tr=hs>2.2*np.roll(uniform_filter1d(h,int(.12*SR)),int(.07*SR))+db(-26); gate=maximum_filter1d(tr.astype(float),int(.06*SR)); gate=uniform_filter1d(gate,int(.012*SR)); acth=act*(1-.75*gate)
fr_=1+np.arange(L)/SR*30; acth=np.where((fr_>920.5)&(fr_<942),act*1.45,acth); acth=np.where((fr_>667)&(fr_<690),act*1.25,acth); acth=uniform_filter1d(acth,int(.02*SR))     # the words "glass roof" and "fast enough" come through the debris
B=dict(hit=duck(BUS["hit"],1.5,11,acth),fx=duck(BUS["fx"],2,10),foley=duck(BUS["foley"],1.5,9),air=duck(BUS["air"],3,12),wh=duck(BUS["wh"],1,5),mus=duck(BUS["mus"],3,11.5),amb=duck(BUS["amb"],2,7))
bed=sum(B.values()); mix=vo+bed
def save(x,p): subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",p],input=x.astype(np.float32).tobytes(),check=True)
def meas(p):
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],stderr=subprocess.PIPE,text=True,encoding="utf8",errors="ignore").stderr[-900:]; return [float(re.search(k+r":\s+(-?[\d.]+)",e).group(1)) for k in (" I","LRA","Peak")]
def lim(x,c):                                        # circular look-ahead limiter: 5 ms attack, ~60 ms release
    pk=np.abs(x).max(1); w=int(.005*SR); g=np.minimum(1,c/np.maximum(maximum_filter1d(pk,2*w+1,mode="wrap"),1e-9)); r=-maximum_filter1d(-0-(g),1); r=g.copy(); a=np.exp(-1/(.06*SR)); y=np.empty_like(g); s=1.
    for i in range(len(g)): s=g[i] if g[i]<s else 1-(1-s)*a if 1-(1-s)*a<g[i] else g[i]; y[i]=s
    return x*uniform_filter1d(y,w,mode="wrap")[:,None],y
g=1.; OUT=O+"freefall_mix_v1.wav"
for q in range(8):
    y,gr=lim(mix*g,db(-3.6)); save(y,OUT); I,lra,tp=meas(OUT); print("I",I,"LRA",lra,"TP",tp,"max GR",round(-20*np.log10(gr.min()),1),"dB at frames",[int(1+i*.1*30) for i in np.argsort(gr[:L//4800*4800].reshape(-1,4800).min(1))[:10]],"share over 3 dB",round(float((gr<.708).mean()),3))
    if abs(I+14.5)<.12: break
    g*=db(-14.5-I)
for k,b in B.items(): save(b*g,O+f"stem_{k}.wav")
save(vo*g,O+"stem_vo.wav")
# ---------------------------------------------------------------- report
bp=lambda x:sosfilt(butter(2,[600,5000],"band",fs=SR,output="sos"),x,axis=0); ph=lambda x:sosfilt(butter(4,[250,8000],"band",fs=SR,output="sos"),x,axis=0); rms=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
W=json.load(open(R+"freefall/freefall_timestamps.json"))["words"]; V,Bd=bp(vo),bp(bed); mg=[(rms(V[int(w["start"]*SR):int(w["end"]*SR)])-rms(Bd[int(w["start"]*SR):int(w["end"]*SR)]),w["word"],w["frame_start"]) for w in W]
print("speech clarity margin 600-5k: median %.1f dB"%np.median([x[0] for x in mg]),"| worst",[(w,f,round(x,1)) for x,w,f in sorted(mg)[:12]])
P=ph(y)
for n,f in (("yank",28),("1:20",40),("glass",103),("bomber",150),("pack",216),("200mph",289),("cloth",483),("half",559),("water",665),("branch",721),("snow",742),("1943",802),("SMASH",917),("1:20b",1072)): a=at(f); print(f"{n:8s} {f:5d} full {rms(y[a:a+9600]):6.1f} phone {rms(P[a:a+9600]):6.1f} | before {rms(y[a-9600:a]):6.1f} / {rms(P[a-9600:a]):6.1f}")
print("seam: last 50 ms",round(rms(y[-2400:]),1),"first 50 ms",round(rms(y[:2400]),1),"sample step",np.abs(y[0]-y[-1]).max().round(4),"typical step",np.abs(np.diff(y[:4800],axis=0)).max().round(4))
