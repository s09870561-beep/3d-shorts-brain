# FINAL sound for the sniper reel: real recordings (CC0 / Mixkit), music cut on its own downbeats, circular loop, split-band ducking.
# -> sniper/audio/sniper_mix_FINAL.wav + stems.   Locked voice-over is only ever added, never processed.
import numpy as np,subprocess,re,os,json
from scipy.signal import butter,sosfilt,sosfiltfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
R="D:/3d shorts/"; S=R+"assets/sniper/sfx/"; D=R+"assets/derinkuyu/audio/"; O=R+"sniper/audio/"; os.makedirs(O,exist_ok=True)
SR=48000; N=1185; L=N*SR//30; X=L+8*SR; rng=np.random.default_rng(7)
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
BUS={k:np.zeros((X,2)) for k in ("hit","fx","foley","air","mus","amb")}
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
# ---------------------------------------------------------------- S01  hook
# (the second shot's echo from the end of the reel wraps round to here by itself)
air(1,34,700,7000,{1:.16,10:.24,18:.36,23.8:.5,27.6:1,29.5:.6,32:.2,34:0},-18,{1:0,23:0,27:-.7,30:-.3},3); air(1,34,110,520,{1:.2,18:.4,26:1,29:.4,34:0},-19,None,4)
passby(27.8,-15,-.6); whoosh(2607,28.6,-19,1.,-.2,mx=.35); slam(34,-13.5)
air(34,65,900,5000,{34:.5,44:.8,58:1,64.2:1,64.5:0},-33,None,5)
for q in range(49,130,15): tick(q)
x=cut(cl,1.95,.5,.05,.2); put("foley",lev(x,-29),92); grit(96,-24.5,.95,11.5); x=filt(mk(2498),900,"low"); put("foley",lev(x,-23),113.5,al=onset(x,.4))
# S02  launch along the line of fire
whoosh(1714,155,-18,.8,mx=1.0); air(130,186,160,2800,{130:.2,134:.5,145:.9,155:1,166:.65,174:.15,182:0,186:0},-23,None,21); put("hit",drum(-21),130); passby(149.5,-15.5,-.65); whoosh(2604,166,-25,.8); breath(177,-32,0)
# S03  the shot, then nothing
rv=cut(tailr,.15,.55,.02,.02)[::-1]; put("fx",lev(rv,-27)*np.linspace(0,1,len(rv))[:,None]**2,188.4,al=len(rv)); put("hit",rifle(b1),189); grit(191,-27,.7,12.9)
air(191,265,700,6000,{191:.3,197:1,204:.7,226:.32,236:.08,265:.03},-24,None,25)
# S04  scope: heart, breath, tilt, stone
for q,g in ((268,-20),(298,-21),(328,-22)): heart(q,g)
breath(276,-30,2); breath(313,-31,1); whoosh(2604,350,-23,1.3); put("hit",big(-14),378); rk=mk(1703); rk=filt(cut(rk,.25,1.9,.01,1.2),220,"high"); put("foley",lev(rk,-20),379); grit(392,-28,1.1,28.2); put("hit",drum(-17.5),403); label(403)
# S05  gravity
slam(424); air(424,526,700,4200,{424:.7,450:.8,470:.5,500:.18,525:.1},-32,None,29); whoosh(2604,478,-20,1.5); tone(468,518,{468:210,512:52},{468:0,478:.6,500:1,512:.4,518:0},-27); label(500); put("hit",drum(-19),507)
# S06  wind
slam(526); air(526,582,800,4600,{526:.8,577:1,581:0,582:0},-31,None,30); whoosh(1474,582,-17.5,1.,-.1,"air"); whoosh(1471,580,-19,1.2,.3,"air")
air(556,634,220,1700,{556:0,564:.2,572:.38,579:1,590:.75,606:.3,634:.1},-22,{560:.6,576:.35,592:-.45},31); grit(579,-23,1.2,12.0,-.15); put("foley",lev(cut(fl,8.2,1.1,.05,.5),-28),578); label(604)
# S07  up through the cloud into quiet space
slam(635); whoosh(1489,655,-16,1.1); whoosh(2605,656,-20); air(635,664,180,3600,{635:.2,645:.6,653:1,657:.7,664:0},-22,None,34)
for h,g in ((55,-29),(82.6,-33),(110.4,-34),(165,-37)): tone(654,746,{654:h,746:h},{654:0,668:.8,700:1,735:.9,746:0},g)
tone(684,732,{684:330,728:196},{684:0,692:.7,704:1,722:.6,732:0},-34,.2); put("hit",drum(-19.5,True),728)
# S08  respect
whoosh(1471,746.5,-25,1.2); breath(757,-31,2); breath(801,-32,3); put("foley",lev(cut(cl,1.4,.9,.05,.4),-33),770); put("hit",drum(-21),783); label(783,-28); put("hit",big(-18),843); label(843); click(849,-27,2857)
# S09  every gate locks harder than the last
slam(868); air(868,986,900,4800,{868:.6,940:.9,964:1.2,984:1.3,985.8:0,986:0},-31,None,37); rs=mk(645); p=int(6.47*SR); rs=rs[p-int(3.7*SR):p]; put("fx",lev(rs,-24)*np.linspace(.05,1,len(rs))[:,None]**2,986,al=len(rs))
for k,q in enumerate((898,916,943)): whoosh(2607,q-.5,-23+k,1.-.06*k,(-.3,.3,0)[k],mx=.3); put("hit",drum(-18.5+k),q); m=mk(2858); put("foley",lev(m,-24+k,.05),q,al=onset(m,.5))
put("hit",big(-15.5),964); click(964,-20,2858); click(967,-24,2857)
# S10  one heartbeat, the glint starts to sing
heart(991,-21); heart(1004,-18); tone(1009,1028,{1009:1180,1028:1180},{1009:0,1020:1,1025:.6,1028:0},-41)
# S11  one step
put("foley",lev(cut(cl,1.95,.34,.06,.12),-27),1024.5); g0=load(D+"sfx/384890__ali_6868__knight-right-footstep-on-gravel-5-with-chainmail.wav"); g0=filt(g0,4500,"low"); bs=mk(2498)
put("hit",lev(g0,-17,.06),1042,al=onset(g0,.35)); put("hit",lev(bs,-15,.06),1042,al=onset(bs,.4)); put("hit",drum(-17,True),1042); grit(1043,-24,.8,13.0)
# S12  time stretches, then snaps
whoosh(2604,1060,-22,1.2,mx=.4); sl=stretch(mk(1714)[int(.7*SR):int(1.2*SR)],1.7); sl=filt(sl,900,"low"); sl=sl[:at(1081)-at(1060)]; put("air",lev(sl,-21)*np.clip(np.linspace(0,5,len(sl)),0,1)[:,None]*np.clip(np.linspace(40,0,len(sl)),0,1)[:,None],1060)
passby(1081,-11.5,.75,1.06); whoosh(2607,1082.5,-17,.9,.5,mx=.1); put("foley",lev(cut(fl,9.8,.7,.01,.45),-23),1083); grit(1085,-26,.6,11.6,.4)
# S13  the sound arrives
put("hit",far(),1105); grit(1107,-32,.5,12.5)
# S14  fired again -> loops into frame 1
heart(1126,-21); heart(1143,-19); breath(1130,-30,1); click(1153,-25); rv2=cut(tailr,.15,.3,.02,.01)[::-1]; put("fx",lev(rv2,-28)*np.linspace(0,1,len(rv2))[:,None]**2,1156.6,al=len(rv2)); put("hit",rifle(b2),1157)
air(1158,1186,700,7000,{1158:.5,1164:.3,1186:.16},-18,None,39); air(1158,1186,110,520,{1158:.5,1164:.3,1186:.2},-19,None,40)
for q in list(range(439,526,15))+list(range(541,635,15))+list(range(650,745,15))+list(range(883,986,10)): tick(q)
# ---------------------------------------------------------------- ambience: real desert wind, level loop, seamless
w0=load(D+"sfx/402710__kasdonatov__desert-wind-stereo.mp3"); e=np.sqrt(uniform_filter1d((w0**2).mean(1),2*SR)); ok=np.where(e>.25*np.percentile(e,90))[0]; w0=w0[ok[0]:ok[-1]]/(e[ok[0]:ok[-1],None]+1e-4); xf=SR
def xloop(a,b): r=np.linspace(0,1,xf)[:,None]; return np.concatenate([a[:-xf],a[-xf:]*(1-r)**.5+b[:xf]*r**.5,b[xf:]])
w=w0
while len(w)<L+xf: w=xloop(w,w0)
w=w[:L+xf]; r=np.linspace(0,1,xf)[:,None]; w[:xf]=w[:xf]*r**.5+w[L:L+xf]*(1-r)**.5; w=w[:L]; w/=np.sqrt((w**2).mean())
A={1:.5,64:.5,66:1.5,129:1.4,134:1,174:.8,180:1.5,187:1.5,190:.7,230:1.1,240:1.8,265:1.8,266:1,326:1.1,366:1.7,376:1.7,380:.8,424:.9,526:1.1,556:1.6,574:2.4,600:2,634:1.2,645:1.4,657:.12,744:.1,746:1.5,867:1.1,868:.8,986:.8,987:1.3,1023:1,1025:1.5,1056:1.5,1060:.45,1080:.45,1082:1.9,1088:1.6,1122:1.5,1150:1.7,1157:1.4,1162:.6,1185:.5}
BUS["amb"][:L]=w*db(-35)*auto(A,1,1186)[:,None]
# ---------------------------------------------------------------- music: every re-entry is one of the track's own downbeats
m=load(D+"leberch-suspense-mystery-375354.mp3"); lv=np.sqrt(uniform_filter1d((m**2).mean(1),3*SR))[:,None]+1e-4; m=m/lv**.5; m/=np.sqrt((m[SR*20:SR*100]**2).mean()); db_=lambda k:36.49+2.1240*k
D1=db_(-5); SEG=[(1,34,D1-33/30),(34,190,D1),(190,378,db_(7)-.0),(378,424,db_(0)),(424,526,db_(2)),(526,635,db_(15)),(635,746,db_(23)),(746,868,db_(7)),(868,1100,db_(26)),(1100,1157,db_(10)-12/30),(1157,1186,D1-33/30-29/30)]
M={1:.8,24:.8,28:.35,33:.35,34:1.15,62:1,66:.45,129:.8,140:1,172:1,180:.1,187:0,190:0,194:.5,222:.42,232:0,266:0,290:.16,326:.32,366:.24,375:.06,377.9:.06,378:1.2,420:1,430:.9,526:1,572:.85,634:.9,635:1.05,652:.9,660:.45,688:.55,740:.7,746:.5,800:.65,843:1,866:.85,868:1,940:1.2,965:1.3,980:1.3,985.5:1.1,986.5:0,1100:0,1106:.05,1112:.45,1122:.8,1144:.75,1150:.03,1156.9:.03,1161:.6,1185:.8,1186:.8}
fm=int(.012*SR)
for a,b,s in SEG:
    i,j=at(a),at(b); k=int(s*SR); y=m[k-fm:k+j-i].copy(); r=np.linspace(0,1,fm)[:,None]; y[:fm]*=np.sin(r*np.pi/2); 
    y[-fm:]*=np.cos(r*np.pi/2) if b!=1186 else 1
    if i==0: y=y[fm:]; BUS["mus"][:len(y)]+=y      # frame 1 continues frame 1185 of the same bar
    else: BUS["mus"][i-fm:i-fm+len(y)]+=y
BUS["mus"][:L]*=auto(M,1,1186)[:,None]*db(-25)
# ---------------------------------------------------------------- wrap tails, duck, sum
for k in BUS: b=BUS[k]; e=b[L:2*L]; b[:len(e)]+=e; BUS[k]=b[:L]
v=subprocess.run(["ffmpeg","-v","error","-i",R+"sniper/sniper_vo_v3_LOCKED.wav","-ac","2","-ar",str(SR),"-f","f32le","-"],stdout=subprocess.PIPE,check=True).stdout; vo=np.frombuffer(v,np.float32).reshape(-1,2).astype(float); vo=np.pad(vo,((0,max(0,L-len(vo))),(0,0)))[:L]
ve=np.sqrt(uniform_filter1d((vo**2).mean(1),int(.03*SR))); ve=maximum_filter1d(ve,int(.16*SR)); ve=uniform_filter1d(ve,int(.07*SR)); act=np.clip(ve/db(-24),0,1)
SOSL=butter(2,600,"low",fs=SR,output="sos")
def duck(x,lo,hi,a=act): l=sosfiltfilt(SOSL,x,axis=0); return l*db(-lo*a)[:,None]+(x-l)*db(-hi*a)[:,None]
# big hits keep their first 70 ms untouched, so they crack and then step aside for the word
h=np.abs(BUS["hit"]).max(1); hs=uniform_filter1d(h,int(.004*SR)); tr=hs>2.2*np.roll(uniform_filter1d(h,int(.12*SR)),int(.07*SR))+db(-26); gate=maximum_filter1d(tr.astype(float),int(.06*SR)); gate=uniform_filter1d(gate,int(.012*SR)); acth=act*(1-.75*gate)
B=dict(hit=duck(BUS["hit"],1.5,11,acth),fx=duck(BUS["fx"],2,10),foley=duck(BUS["foley"],1.5,9),air=duck(BUS["air"],3,13),mus=duck(BUS["mus"],3,11.5),amb=duck(BUS["amb"],2,7))
bed=sum(B.values()); mix=vo+bed
def save(x,p): subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",p],input=x.astype(np.float32).tobytes(),check=True)
def meas(p):
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],stderr=subprocess.PIPE,text=True,encoding="utf8",errors="ignore").stderr[-900:]; return [float(re.search(k+r":\s+(-?[\d.]+)",e).group(1)) for k in (" I","LRA","Peak")]
def lim(x,c):                                        # circular look-ahead limiter: 5 ms attack, ~60 ms release
    pk=np.abs(x).max(1); w=int(.005*SR); g=np.minimum(1,c/np.maximum(maximum_filter1d(pk,2*w+1,mode="wrap"),1e-9)); r=-maximum_filter1d(-0-(g),1); r=g.copy(); a=np.exp(-1/(.06*SR)); y=np.empty_like(g); s=1.
    for i in range(len(g)): s=g[i] if g[i]<s else 1-(1-s)*a if 1-(1-s)*a<g[i] else g[i]; y[i]=s
    return x*uniform_filter1d(y,w,mode="wrap")[:,None],y
g=1.; OUT=O+"sniper_mix_FINAL.wav"
for q in range(8):
    y,gr=lim(mix*g,db(-3.0)); save(y,OUT); I,lra,tp=meas(OUT); print("I",I,"LRA",lra,"TP",tp,"max GR",round(-20*np.log10(gr.min()),1),"dB")
    if abs(I+14.5)<.12: break
    g*=db(-14.5-I)
for k,b in B.items(): save(b*g,O+f"stem_{k}.wav")
save(vo*g,O+"stem_vo.wav")
# ---------------------------------------------------------------- report
bp=lambda x:sosfilt(butter(2,[600,5000],"band",fs=SR,output="sos"),x,axis=0); ph=lambda x:sosfilt(butter(4,[250,8000],"band",fs=SR,output="sos"),x,axis=0); rms=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
W=json.load(open(R+"sniper/sniper_timestamps.json"))["words"]; V,Bd=bp(vo),bp(bed); mg=[(rms(V[int(w["start"]*SR):int(w["end"]*SR)])-rms(Bd[int(w["start"]*SR):int(w["end"]*SR)]),w["word"],w["frame_start"]) for w in W]
print("speech clarity margin 600-5k: median %.1f dB"%np.median([x[0] for x in mg]),"| worst",[(w,f,round(x,1)) for x,w,f in sorted(mg)[:12]])
P=ph(y)
for n,f in (("slam9",34),("rifle",189),("pyramid",378),("slam",424),("gust",578),("slam4",635),("slam1",868),("step",1042),("pass",1081),("far",1105),("rifle2",1157)): a=at(f); print(f"{n:8s} {f:5d} full {rms(y[a:a+9600]):6.1f} phone {rms(P[a:a+9600]):6.1f} | before {rms(y[a-9600:a]):6.1f} / {rms(P[a-9600:a]):6.1f}")
print("seam: last 50 ms",round(rms(y[-2400:]),1),"first 50 ms",round(rms(y[:2400]),1),"sample step",np.abs(y[0]-y[-1]).max().round(4),"typical step",np.abs(np.diff(y[:4800],axis=0)).max().round(4))
