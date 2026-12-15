import numpy as np,subprocess,re,json
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
R=r"D:\3d shorts"; SR=48000; N=1185; L=int(N/30*SR); rng=np.random.default_rng(1)
def load(p,ss=0,t=None):
    c=["ffmpeg","-v","error","-ss",str(ss)]+(["-t",str(t)] if t else [])+["-i",p,"-ac","2","-ar",str(SR),"-f","f32le","-"]; return np.frombuffer(subprocess.run(c,stdout=subprocess.PIPE,check=True).stdout,np.float32).reshape(-1,2).astype(float)
at=lambda f:int((f-1)/30*SR); db=lambda x:10**(x/20)
def filt(x,fc,k): return sosfilt(butter(2,np.array(fc)/(SR/2),k,output="sos"),x,axis=0)
vo=load(R+r"\sniper\sniper_vo_v3_LOCKED.wav"); vo=np.pad(vo,((0,max(0,L-len(vo))),(0,0)))[:L]
fx=np.zeros((L,2)); bed=np.zeros((L,2))
def put(b,x,f,g=0.0,pan=0):
    if x.ndim==1: x=np.stack([x,x],-1)
    i=at(f); x=x[:max(0,L-i)]*db(g)*[min(1,1-pan),min(1,1+pan)]; b[i:i+len(x)]+=x
def norm(x): return x/np.abs(x).max()
T=lambda s:np.arange(int(s*SR))/SR
def gun(close=True):
    t=T(2.6 if close else 2.2); n=rng.standard_normal(len(t)); n2=rng.standard_normal(len(t))
    crack=filt(n,[900,9000],"band")*np.exp(-t/.018); body=filt(n,[90,1100],"band")*np.exp(-t/.11)*2.6; sub=np.sin(2*np.pi*(38*t+70*.06*(1-np.exp(-t/.06))))*np.exp(-t/.32)*1.5
    tail=filt(n2,[120,1500],"band")*np.exp(-t/.75)*.5*(1-np.exp(-t/.05)); x=np.tanh(1.8*norm(crack*1.4+body+sub*.6))+.5*tail
    if not close: x=filt(x,700,"low"); x=x+.4*np.roll(x,int(.23*SR))+.25*np.roll(x,int(.47*SR))
    return norm(x)
def whoosh(dur,peak=.6,lo=250,hi=3500):
    t=T(dur); u=t/dur; n=rng.standard_normal(len(t)); e=np.where(u<peak,(u/peak)**2.2,((1-u)/(1-peak))**1.6); a=filt(n,[lo,lo*3],"band"); b=filt(n,[hi*.4,hi],"band"); return norm((a*(1-e*.5)+b*e)*e)
def tick(): t=T(.05); return np.sin(2*np.pi*1900*t)*np.exp(-t/.006)+.5*np.sin(2*np.pi*900*t)*np.exp(-t/.01)
def heart():
    t=T(.5); f=lambda o:np.where(t>o,np.sin(2*np.pi*52*(t-o))*np.exp(-np.maximum(0,t-o)/.07),0); return norm(f(0)+.7*f(.17))
def chime(h): t=T(.7); return norm(sum(np.sin(2*np.pi*h*k*t)*np.exp(-t/(.22/k))/k for k in (1,2,3)))
def whizz():
    t=T(.75); u=t-.42; fr=np.where(u<0,2600,1300)+900/(1+np.exp(u*30)); n=filt(rng.standard_normal(len(t)),[1500,7000],"band"); e=np.exp(-np.abs(u)/.07); return norm((n+.35*np.sin(2*np.pi*np.cumsum(fr)/SR))*e)
def boom(): t=T(1.6); return norm(np.sin(2*np.pi*(34*t+50*.1*(1-np.exp(-t/.1))))*np.exp(-t/.4))
# --- ambience + music
wind=load(R+r"\assets\derinkuyu\audio\sfx\402710__kasdonatov__desert-wind-stereo.mp3",1,39.5); wind=np.pad(wind,((0,max(0,L-len(wind))),(0,0)))[:L]; wind/=np.sqrt((wind**2).mean()); amb=wind*db(-37)
mp=R+r"\assets\derinkuyu\audio\leberch-suspense-mystery-375354.mp3"; m=load(mp); rms=uniform_filter1d((m**2).mean(1),SR); st=int(SR*8); best=max(range(0,len(m)-L-SR,SR),key=lambda i:rms[i:i+L].mean()); print("music from",best/SR,"s")
m=m[best:best+L]; lv=np.sqrt(uniform_filter1d((m**2).mean(1),3*SR))[:,None]+1e-4; m=m/lv**.6; m/=np.sqrt((m**2).mean())
env=np.ones(L)
def duck(a,b,v,fi=.06,fo=.12):
    global env
    i,j=at(a),at(b); e=np.ones(L); e[i:j]=v; n1=int(fi*SR); e=np.convolve(np.pad(e,n1,mode="edge"),np.ones(n1)/n1,"same")[n1:-n1]; env=env*e
duck(178,189,0.0); duck(985,1066,.10); duck(1146,1157,0.0); duck(635,745,.6)
ve=uniform_filter1d(np.abs(vo).max(1),int(.02*SR)); ve=maximum_filter1d(ve,int(.25*SR)); ve=uniform_filter1d(ve,int(.12*SR)); sd=1-.45*np.clip(ve/.12,0,1)
bed+=m*db(-24.5)*(env*sd)[:,None]
# pulse under the countdown
for f in list(range(1,130,15))+list(range(424,746,15))+list(range(868,986,15)): put(fx,tick(),f,-25,.15)
# --- effects on picture
put(fx,whoosh(1.5,.75,180,2600),130,-15); put(fx,gun(),189,-5.5); put(fx,boom(),189,-9); put(fx,whoosh(1.8,.15,500,5000),193,-21,.2)
put(fx,whoosh(1.3,.5,200,1800),326,-20); put(fx,boom(),379,-10); st_=load(R+r"\dam\audio\sfx_real\sfx_stone_slide.wav"); put(fx,norm(st_),376,-19)
put(fx,whoosh(.5,.4),424,-20); put(fx,whoosh(1.2,.6),453,-19); put(fx,whoosh(.6,.4),526,-20); put(fx,whoosh(1.4,.5,300,2500),553,-22); put(fx,whoosh(.9,.45),622,-14); put(fx,whoosh(.9,.45),733,-15); put(fx,whoosh(.5,.4),868,-18)
pop=norm(load(R+r"\assets\derinkuyu\audio\sfx\mixkit-explainer-video-pops-whoosh-light-pop-3005.wav"))
for f in (172,395,432,493,602,676,728,776,843,1068): put(fx,pop,f,-19)
for f,h in ((898,660),(916,830),(943,990)): put(fx,chime(h),f,-22)
for f in (987,1003,1019): put(fx,heart(),f,-8)
put(fx,norm(load(R+r"\assets\derinkuyu\audio\sfx\384890__ali_6868__knight-right-footstep-on-gravel-5-with-chainmail.wav")),1041,-12); put(fx,boom(),1042,-17)
put(fx,whizz(),1065,-7,-.3); put(fx,gun(False),1097,-7); put(fx,gun(),1157,-6.5); put(fx,boom(),1157,-10); put(fx,whoosh(.9,.35,250,4500),1159,-14)
fxd=fx*(1-.25*np.clip(ve/.12,0,1))[:,None]
mix=vo+fxd+bed+amb; n=int(.004*SR); mix[-n:]*=np.linspace(1,0,n)[:,None]
def save(x,p): subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-c:a","pcm_s24le",p],input=x.astype(np.float32).tobytes(),check=True)
def meas(p):
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],stderr=subprocess.PIPE,text=True,encoding="utf8",errors="ignore").stderr[-900:]; return [float(re.search(k+r":\s+(-?[\d.]+)",e).group(1)) for k in (" I","LRA","Peak")]
def lim(x,c): # look-ahead peak limiter
    pk=np.abs(x).max(1); w=int(.005*SR); g=np.minimum(1,c/np.maximum(maximum_filter1d(pk,2*w+1),1e-9)); return x*uniform_filter1d(g,w)[:,None]
o=R+r"\sniper\previews\sniper_preview_mix.wav"; g=1.0
for k in range(4):
    y=lim(mix*g,db(-2.0)); save(y,o); I,lra,tp=meas(o); print("I",I,"LRA",lra,"TP",tp)
    if abs(I+14.8)<.15: break
    g*=db(-14.8-I)
for nme,b in (("vo",vo),("fx",fxd),("bed",bed+amb)): print(nme,round(20*np.log10(np.sqrt((b**2).mean())),1))
