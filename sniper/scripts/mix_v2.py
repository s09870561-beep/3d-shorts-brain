# v2 sound for the hook (1-129) and the miss (987-1122); reuses the synth voices of mix.py -> previews/v2_preview_mix.wav (full timeline length)
src=open(r"D:\3d shorts\sniper\scripts\mix.py",encoding="utf8").read(); exec(src.split("duck(178,189")[0])
RG=[(1,129),(987,1122)]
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
fr=1+np.arange(L)/SR*30; M={1:.75,24:.75,28:.35,33:.35,34:1.15,62:1.0,66:.42,129:.75,130:.9,984:.9,988:.07,1040:.05,1104:.05,1112:.40,1122:.75}; k=sorted(M); env=np.interp(fr,k,[M[q] for q in k])
ve=uniform_filter1d(np.abs(vo).max(1),int(.02*SR)); ve=maximum_filter1d(ve,int(.25*SR)); ve=uniform_filter1d(ve,int(.12*SR)); sd=1-.45*np.clip(ve/.12,0,1)
bed+=m*db(-24)*(env*sd)[:,None]
A={1:.5,64:.5,66:1.5,129:1.4,987:1.1,1023:.8,1025:1.4,1056:1.4,1060:.45,1080:.45,1082:1.8,1088:1.5,1122:1.4}; k=sorted(A); amb=wind*db(-35)*np.interp(fr,k,[A[q] for q in k])[:,None]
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
fxd=fx*(1-.22*np.clip(ve/.12,0,1))[:,None]; mix=vo+fxd+bed+amb
P=R+r"\sniper\previews"+"\\"; tail_=src[src.index("def save(x,p)"):src.index("o=R+r")]; exec(tail_)
g=1.0
for q in range(6):
    y=lim(mix*g,db(-1.8)); seg=[]
    for a,b in RG:
        z=y[at(a):at(b+1)].copy(); n=int(.004*SR); z[-n:]*=np.linspace(1,0,n)[:,None]; seg.append(z)
    save(np.concatenate(seg),P+"v2_both.wav"); I,lra,tp=meas(P+"v2_both.wav"); print("I",I,"LRA",lra,"TP",tp)
    if abs(I+14.8)<.15: break
    g*=db(-14.8-I)
save(seg[0],P+"v2_hook.wav"); save(seg[1],P+"v2_miss.wav")
def lv(b,a,c): z=b[at(a):at(c)]; return round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1)
print("window      vo    fx    music+wind")
for a,b in ((1,24),(24,34),(34,64),(65,95),(96,129),(987,1023),(1024,1041),(1042,1056),(1060,1080),(1081,1088),(1089,1104),(1105,1122)): print(a,b,lv(vo,a,b),lv(fxd,a,b),lv(bed+amb,a,b))
