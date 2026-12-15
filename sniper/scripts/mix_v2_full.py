# v2 sound for the whole reel; reuses the synth voices of mix.py -> previews/v2_full.wav
src=open(r"D:\3d shorts\sniper\scripts\mix.py",encoding="utf8").read(); exec(src.split("duck(178,189")[0])
RG=[(1,1185)]
# wind recording is uneven: loop its steady part at constant level
w0=load(R+'/assets/derinkuyu/audio/sfx/402710__kasdonatov__desert-wind-stereo.mp3'); lv_=np.sqrt(uniform_filter1d((w0**2).mean(1),2*SR)); ok=np.where(lv_>.25*np.percentile(lv_,90))[0]; w0=w0[ok[0]:ok[-1]]/(lv_[ok[0]:ok[-1],None]+1e-4)
xf=SR; 
while len(w0)<L: w0=np.concatenate([w0[:-xf],w0[-xf:]*np.linspace(1,0,xf)[:,None]**.5+w0[:xf]*np.linspace(0,1,xf)[:,None]**.5,w0[xf:]])
wind=w0[:L]/np.sqrt((w0[:L]**2).mean())
def curve(pts,f0,f1):
    i,j=at(f0),at(f1); fr=1+np.arange(i,j)/SR*30; k=sorted(pts); return i,j,np.interp(fr,k,[pts[q] for q in k]),fr
def layer(b,x,f0,g,pan=None):
    if x.ndim==1: x=np.stack([x,x],-1)
    if pan is not None: x=x*np.stack([np.minimum(1,1-pan),np.minimum(1,1+pan)],-1)
    i=at(f0); n=min(len(x),L-i); b[i:i+n]+=x[:n]*db(g)
# music level by frame
fr=1+np.arange(L)/SR*30; M={1:.75,24:.75,28:.35,33:.35,34:1.15,62:1.0,66:.42,129:.75,140:.95,172:.95,180:.10,189:.10,194:.55,222:.45,232:0,266:0,290:.14,326:.30,366:.22,375:.10,378:1.15,420:.95,430:.85,526:.95,572:.8,635:1.0,652:.9,660:.42,688:.50,740:.65,746:.40,800:.60,843:.95,866:.80,868:.95,940:1.15,965:1.2,978:.9,984:.5,988:.07,1040:.05,1104:.05,1112:.40,1122:.75,1144:.70,1150:.04,1157:.04,1161:.55,1185:.75}; k=sorted(M); env=np.interp(fr,k,[M[q] for q in k])
ve=uniform_filter1d(np.abs(vo).max(1),int(.02*SR)); ve=maximum_filter1d(ve,int(.25*SR)); ve=uniform_filter1d(ve,int(.12*SR)); sd=1-.45*np.clip(ve/.12,0,1)
bed+=m*db(-24)*(env*sd)[:,None]
A={1:.5,64:.5,66:1.5,129:1.4,134:1.0,174:.8,180:1.5,187:1.5,190:.7,230:1.0,240:1.5,265:1.5,266:.9,326:1.0,366:1.6,376:1.6,380:.8,424:.9,526:1.1,556:1.6,574:2.4,600:2.0,634:1.2,645:1.4,657:.12,744:.10,746:1.4,867:1.1,868:.8,986:.8,987:1.1,1023:.8,1025:1.4,1056:1.4,1060:.45,1080:.45,1082:1.8,1088:1.5,1122:1.4,1150:1.6,1157:1.4,1162:.6,1185:.5}; k=sorted(A); amb=wind*db(-35)*np.interp(fr,k,[A[q] for q in k])[:,None]
def air(f0,f1,lo,hi,env_,seed):
    i,j,e,f=curve(env_,f0,f1); n=filt(np.random.default_rng(seed).standard_normal((j-i,2)),[lo,hi],"band"); return n/np.abs(n).max()*e[:,None],f
# ---- S01A: the rifle's tail still rolling, the bullet tearing closer, then the pass (left) and the whip
tail=gun(); s0=int(.16*SR); t_=tail[s0:]; layer(fx,t_*np.clip(np.arange(len(t_))/(.004*SR),0,1),1,-13)
x,f=air(1,34,700,6500,{1:.10,10:.16,18:.30,24:.62,26.5:1,28.5:.55,31:.2,34:0},3); layer(fx,x,1,-7,np.interp(f,[1,23,27,30],[0,0,-.75,-.35]))
x,f=air(1,34,120,520,{1:.12,18:.3,26:1,29:.5,34:0},4); layer(fx,x,1,-7)
put(fx,whoosh(.36,.55,260,4200),26.5,-8)
# ---- S01B: the clock slams in on "nine"; bullet air stays with us until the cut
put(fx,boom(),34,-9.5); t=T(.35); hit=filt(rng.standard_normal(len(t)),[180,2400],"band")*np.exp(-t/.028); put(fx,norm(hit),34,-14)
x,f=air(34,65,900,4200,{34:.45,44:.8,58:1,64.3:1,64.5:0},5); layer(fx,x,34,-25)
for q in range(49,130,15): put(fx,tick(),q,-25,.1)
# ---- S01C: hard cut to quiet; the heel lifts, sand trickles, the heel settles
def trickle(dur,rate,seed,dec):
    r=np.random.default_rng(seed); n=int(dur*SR); y=np.zeros((n,2))
    for _ in range(int(rate*dur)):
        p=int((r.random()**dec)*(n-800)); l=r.integers(60,420); g=r.standard_normal(l)*np.exp(-np.arange(l)/(l*.22))*r.random()**2.5; pn=r.uniform(-.4,.4); y[p:p+l]+=g[:,None]*[1-max(0,pn),1+min(0,pn)]
    return norm(filt(y,[1400,9000],"band"))
t=T(.36); cr=filt(rng.standard_normal(len(t)),[260,900],"band")*np.sin(np.pi*t/.36)**2*(.6+.4*np.sin(2*np.pi*31*t)); put(fx,norm(cr),94,-18)
put(fx,trickle(.95,260,8,1.6),96,-13.5); t=T(.16); th=np.sin(2*np.pi*70*t)*np.exp(-t/.035); put(fx,norm(th),113.5,-12)
def ring(dur,f0):
    t=T(dur); return norm(sum(np.sin(2*np.pi*f0*k*t+k)*g for k,g in ((1,1),(1.503,.5),(2.01,.35)))*np.sin(np.pi*np.clip(t/dur,0,1))**1.5)
put(fx,ring(.5,2900),82,-35); put(fx,ring(.9,2900),113,-33)
# ---- S10: near silence, one heartbeat with the blink, the glint starts to sing
put(fx,heart(),1004,-7); put(fx,ring(1.5,2350),1009,-31)
# ---- S11: cloth, breath of effort, the boot
t=T(.42); cl_=filt(rng.standard_normal(len(t)),[700,3800],"band")*np.sin(np.pi*t/.42)**2*(.5+.5*np.sin(2*np.pi*7*t)**2); put(fx,norm(cl_),1029,-19)
st_=norm(load(R+r"\assets\derinkuyu\audio\sfx\384890__ali_6868__knight-right-footstep-on-gravel-5-with-chainmail.wav")); on=int(np.argmax(np.abs(st_).max(1)>.35)); pre=min(on,int(.02*SR)); st_=filt(st_[on-pre:],4200,"low"); put(fx,norm(st_),1042-pre/SR*30,-10.5); put(fx,boom(),1042,-13); put(fx,trickle(.6,420,9,2.2),1043,-18)
# ---- S12: time stretches (low throb of the slowed bullet), then snaps: crack and whizz to the right
t=T(.62); put(fx,norm(whoosh(.5,.85,120,1400)),1054,-17)
i,j,e,f=curve({1059:0,1062:.7,1072:1,1079:.85,1080.8:0},1059,1081); t=np.arange(j-i)/SR; fr_=np.interp(f,[1059,1081],[74,52]); th=np.sin(2*np.pi*np.cumsum(fr_)/SR)*(.6+.4*np.sin(2*np.pi*6.5*t)); nz=filt(np.random.default_rng(7).standard_normal(j-i),[160,700],"band"); layer(fx,(th+.8*nz/np.abs(nz).max())*e,1059,-13.5,np.interp(f,[1060,1080],[-.5,.15]))
t=T(.30); ck=filt(rng.standard_normal(len(t)),[1300,11000],"band")*np.exp(-t/.010)+.5*filt(rng.standard_normal(len(t)),[300,1500],"band")*np.exp(-t/.04); put(fx,norm(ck),1081,-2)
w=whizz(); w=w[int(.41*SR):]; put(fx,w*np.clip(np.arange(len(w))/96,0,1),1081,-3.5,.5); put(fx,norm(whoosh(.45,.12,300,4500)),1081,-9,.4)
t=T(.5); fl=filt(rng.standard_normal(len(t)),[250,1800],"band")*np.exp(-t/.16)*(.45+.55*np.abs(np.sin(2*np.pi*13*t))); put(fx,norm(fl),1082,-14)
# ---- S13: the shot arrives on "shot"
put(fx,gun(False),1105,-4.5); put(fx,boom(),1105,-13); put(fx,trickle(.5,160,10,2),1107,-27)
# ==== S02-S09 and S14
def slamfx(f):
    put(fx,boom(),f,-9.5); t=T(.35); put(fx,norm(filt(rng.standard_normal(len(t)),[180,2400],"band")*np.exp(-t/.028)),f,-14)
def breath(dur,g0,f,seed):
    n=int(dur*SR); u=np.arange(n)/n; x=filt(np.random.default_rng(seed).standard_normal(n),[380,2600],"band")*np.sin(np.pi*u)**1.6; put(fx,norm(x),f,g0)
def snd(x): return x*np.clip(np.arange(len(x))/96,0,1)
def click(g,f,hz=2600):
    t=T(.09); put(fx,norm(sum(np.sin(2*np.pi*hz*k*t)*np.exp(-t/(.012/k)) for k in (1,1.47,2.31))+.5*filt(rng.standard_normal(len(t)),[2000,9000],"band")*np.exp(-t/.004)),f,g)
pp=norm(load(R+r"\assets\derinkuyu\audio\sfx\mixkit-explainer-video-pops-whoosh-light-pop-3005.wav"))
# S02: launch, the bullet rips past on the left, brakes at the sniper
x,f=air(130,186,160,2600,{130:.15,134:.45,145:.9,155:1,166:.7,174:.16,182:0,186:0},21); layer(fx,x,130,-9)
w=whizz(); w=w[int(.36*SR):]; put(fx,snd(w),149.5,-7,-.55); x,f=air(142,158,700,6500,{142:.05,148:.35,150.6:1,153:.4,158:0},22); layer(fx,x,142,-9,np.interp(f,[148,152],[0,-.7]))
put(fx,boom(),130,-15); put(fx,whoosh(.55,.6,150,1200),164,-17); breath(.5,-27,179,23)
# S03: the shot, the glide, then nothing
put(fx,gun(),189,-3.5); put(fx,boom(),189,-8); put(fx,trickle(.6,260,24,2),190,-22); x,f=air(191,265,800,5200,{191:.3,197:1,204:.7,226:.35,236:.10,265:.05},25); layer(fx,x,191,-16)
for q in (197,205,213,221): t=T(.5); put(fx,norm(np.sin(2*np.pi*(180*t-70*t*t))*np.sin(np.pi*t/.5)**2*np.exp(-t/.2)),q,-24,-.3)
# S04: breath and heart in the scope, the tilt, stone
for q,g in ((268,-11),(298,-12),(328,-13)): put(fx,heart(),q,g)
breath(1.2,-25,276,26); breath(.9,-27,312,27); put(fx,whoosh(1.3,.5,180,1700),327,-17)
stn=norm(load(R+r"\dam\audio\sfx_real\sfx_stone_slide.wav")); put(fx,stn[:int(1.1*SR)]*np.clip(np.linspace(1.1,0,int(1.1*SR))*3,0,1)[:len(stn),None],377,-12); put(fx,boom(),378,-8); put(fx,boom(),403,-10); put(fx,trickle(1.1,300,28,1.8),392,-21); put(fx,pp,403,-19)
# S05: side by side, then the fall
slamfx(424); x,f=air(424,526,700,3800,{424:.7,450:.8,470:.5,500:.18,525:.1},29); layer(fx,x,424,-25); put(fx,ring(.8,1750),434,-31); put(fx,whoosh(1.5,.62,140,1800),453,-13)
i,j,e,f=curve({468:0,478:.6,500:1,512:.4,518:0},468,518); fr_=np.interp(f,[468,512],[210,48]); layer(fx,np.sin(2*np.pi*np.cumsum(fr_)/SR)*e,468,-18); put(fx,pp,500,-18); put(fx,boom(),507,-15)
# S06: breeze, then the gust from the right
slamfx(526); x,f=air(526,582,800,4200,{526:.8,577:1,581:0,582:0},30); layer(fx,x,526,-24)
x,f=air(556,634,220,1500,{556:0,564:.25,572:.40,579:1,590:.8,606:.35,634:.12},31); layer(fx,x,556,-9,np.interp(f,[560,576,592],[.6,.35,-.45])); x,f=air(574,620,2200,8000,{574:.1,580:1,592:.6,620:0},32); layer(fx,x,574,-18,np.interp(f,[574,596],[.5,-.5]))
put(fx,boom(),578,-15); put(fx,trickle(1.0,700,33,1.4),579,-19,-.15); put(fx,pp,604,-18)
# S07: up through the cloud; space is quiet
slamfx(635); x,f=air(635,664,180,3200,{635:.2,645:.6,653:1,657:.75,664:0},34); layer(fx,x,635,-7); i,j,e,f=curve({654:0,668:.8,700:1,735:.9,746:0},654,746); t=np.arange(j-i)/SR; layer(fx,(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*82.6*t+1)+.35*np.sin(2*np.pi*110.4*t))*e/1.9,654,-21)
put(fx,ring(.7,1450),667,-29); i,j,e,f=curve({684:0,692:.7,704:1,722:.6,732:0},684,732); layer(fx,np.sin(2*np.pi*np.cumsum(np.interp(f,[684,728],[330,196]))/SR)*e,684,-27,np.interp(f,[684,728],[0,.4])); put(fx,boom(),728,-14)
# S08: wind, cloth, breath
put(fx,whoosh(.6,.3,200,1500),745.6,-20); breath(1.3,-27,756,35); breath(1.2,-28,800,36); put(fx,pp,783,-21); put(fx,boom(),783,-17); put(fx,boom(),843,-13); put(fx,pp,843,-18); click(-30,848)
# S09: every gate straightens the path, the last one locks
slamfx(868); x,f=air(868,986,900,4200,{868:.8,986:1},37); layer(fx,x,868,-25)
for q,h in ((895,196),(913,233),(940,294)):
    put(fx,whoosh(.42,.62,300,3800),q-5,-14); t=T(.9); put(fx,norm(sum(np.sin(2*np.pi*h*k*t)*np.exp(-t/(.28/k))/k for k in (1,2,3.01))),q+3,-19); put(fx,boom(),q+3,-15); click(-21,q+3)
put(fx,boom(),964,-10); click(-15,964,1900); click(-20,967,1500)
for q in list(range(439,526,15))+list(range(541,635,15))+list(range(650,745,15))+list(range(883,986,10)): put(fx,tick(),q,-25,.1)
# S14: breath held, the trigger, the second shot, and the new bullet is frame 1
put(fx,heart(),1126,-12); put(fx,heart(),1143,-9); breath(.7,-26,1131,38); click(-25,1153); put(fx,gun(),1157,-3.5); put(fx,boom(),1157,-8); x,f=air(1158,1186,700,6500,{1158:.45,1164:.28,1186:.10},39); layer(fx,x,1158,-7)
fxd=fx*(1-.22*np.clip(ve/.12,0,1))[:,None]; mix=vo+fxd+bed+amb
P=R+r"\sniper\previews"+"\\"; tail_=src[src.index("def save(x,p)"):src.index("o=R+r")]; exec(tail_)
g=1.0
for q in range(6):
    y=lim(mix*g,db(-3.0)); seg=[]
    for a,b in RG:
        z=y[at(a):at(b+1)].copy(); n=int(.004*SR); z[-n:]*=np.linspace(1,0,n)[:,None]; seg.append(z)
    save(np.concatenate(seg),P+"v2_full.wav"); I,lra,tp=meas(P+"v2_full.wav"); print("I",I,"LRA",lra,"TP",tp)
    if abs(I+14.8)<.15: break
    g*=db(-14.8-I)
def lv(b,a,c): z=b[at(a):at(c)]; return round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1)
print("window      vo    fx    music+wind")
for a,b in ((1,24),(24,34),(34,64),(65,95),(96,129),(130,160),(161,188),(189,200),(205,235),(240,265),(266,325),(326,376),(377,423),(424,467),(468,525),(526,577),(578,634),(635,656),(657,745),(746,867),(868,894),(895,986),(987,1023),(1024,1041),(1042,1056),(1060,1080),(1081,1088),(1089,1104),(1105,1122),(1123,1156),(1157,1185)): print(a,b,lv(vo,a,b),lv(fxd,a,b),lv(bed+amb,a,b))
