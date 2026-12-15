"""Light finish for one natural take, same chain as cactus master_C (60 Hz HP, <=1.2 dB phrase ride, light de-ess, 1.8:1 comp, TP limiter, pauses only shortened).
usage: python finish.py <take, e.g. is_s23> <out.wav>   (run from vo_takes)"""
import re,subprocess,math,json,sys,hashlib,os
import numpy as np,soundfile as sf,scipy.signal as ss
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR,FPS,TAIL=48000,30,.25;seed,OUT=sys.argv[1],sys.argv[2];SRC=f"natural/{seed}.wav" if os.path.exists(f"natural/{seed}.wav") else f"natural/{seed}.mp3";W=f"natural/_w{seed}.wav"
subprocess.run(["ffmpeg","-v","error","-y","-i",SRC,"-ac","1","-ar",str(SR),"-c:a","pcm_f32le",W],check=True)
x,_=sf.read(W);x=ss.sosfiltfilt(ss.butter(2,60,"high",fs=SR,output="sos"),x-x.mean())
env=lambda s,ms:np.sqrt(np.maximum(uniform_filter1d(s*s,max(1,int(ms*SR/1000))),1e-14))
# sentence joins in script order: target pause, and why
T=[("to swim.",.22),("sixty seconds.",.30),("calm one.",.20),("the trap.",.28),("miss it.",.28),("the beach.",.18),("back out.",.20),("the exit.",.34),("Thirty seconds.",.18),("for shore.",.18),("go backwards.",.32),("So stop.",.22),("pull you under.",.22),("swim sideways.",.26),("length wide.",.32),("got caught.",.18),("save them.",.20),("got trapped.",.34),("the sea.",.36),("Everyone lived.",.34),("calm again.",.24)]
A=json.load(open(SRC[:-4]+".json"))["alignment"];t="".join(A["characters"]);E=A["character_end_times_seconds"];T=[q for q in T if q[0] in t]
db=20*np.log10(env(x,10));pk=np.percentile(db,98);q=db<pk-42;runs=[];d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0]))
runs=[(a/SR,b/SR) for a,b in zip(d[::2],d[1::2]) if b-a>.1*SR]
P=[]
for key,tg in T:
    e=E[t.index(key)+len(key)-1];c=[r for r in runs if r[0]>.2 and abs((r[0]+r[1])/2-e)<.7]
    if not c: print("  no pause found after",key,"- kept as performed"); continue
    r=max(c,key=lambda r:r[1]-r[0]) if key=="an hour." else min(c,key=lambda r:abs(r[1]-e));P.append((*r,tg,key))
last=[r for r in runs if r[1]>len(x)/SR-.02];OFF=min(last[0][0] if last else len(x)/SR,len(x)/SR);LEAD=max(0,(runs[0][1] if runs[0][0]<.01 else 0)-.03)
PH=[0]+[(p[0]+p[1])/2 for p in P]+[OFF];lv=[]
for a,b in zip(PH,PH[1:]):
    e=env(x[int(a*SR):int(b*SR)],10)[::480]**2;lv.append(10*np.log10(e[e>e.max()*1e-3].mean()))
lv=np.array(lv);ride=np.clip(.45*(np.median(lv)-lv),-1.2,1.2);G=np.zeros(len(x))
for a,b,r in zip(PH,PH[1:],ride):G[int(a*SR):int(b*SR)]=r
x=x*10**(uniform_filter1d(G,int(.06*SR))/20)
def smooth(gr,att,rel):
    B=24;m=math.ceil(len(gr)/B);q=np.pad(gr,(0,m*B-len(gr))).reshape(m,B).min(1);ka,kr=math.exp(-.5/att),math.exp(-.5/rel);s=0;o=np.empty(m)
    for i,v in enumerate(q):
        k=ka if v<s else kr;s=v+(s-v)*k;o[i]=s
    return np.interp(np.arange(len(gr)),np.arange(m)*B+B/2,o)
sb=ss.sosfiltfilt(ss.butter(2,[5000,10500],"band",fs=SR,output="sos"),x);e=20*np.log10(env(sb,6));th=np.percentile(e[e>-60],88)
x=x+sb*(10**(smooth(np.maximum(-np.maximum(e-th,0)*.6,-3.5),1.5,40)/20)-1)
e=20*np.log10(env(x,10));v=e[e>-45];th=np.percentile(v,60);cg=smooth(np.maximum(-np.maximum(e-th,0)*(1-1/1.8),-5),8,120);la=int(.005*SR)
x=x*10**(np.concatenate([cg[la:],np.repeat(cg[-1],la)])/20)
X=int(.010*SR);w=.5-.5*np.cos(np.pi*(np.arange(X)+.5)/X);y=None;cur=int(LEAD*SR);cut=0;worst=-200;rep=[]
def app(y,s):
    if y is None:return s.copy()
    y=y.copy();y[-X:]=y[-X:]*(1-w)+s[:X]*w;return np.concatenate([y,s[X:]])
for a,b,tg,key in P:
    if b-a<=tg+.02:rep.append((key,round(float(b-a),2),"kept"));continue
    c0=int((a+tg*.55)*SR);c1=int((b-tg*.45)*SR);worst=max(worst,*(20*np.log10(np.sqrt(np.mean(x[c-X:c+X]**2))+1e-9) for c in(c0,c1)))
    y=app(y,x[cur:c0+X//2]);cur=c1-X//2;cut+=(c1-c0)/SR;rep.append((key,round(float(b-a),2),tg))
y=app(y,x[cur:int(min(OFF+.05,len(x)/SR)*SR)]);end=OFF-cut-LEAD;k=int(.002*SR);y[:k]*=np.linspace(0,1,k);k=int(.04*SR);y[-k:]*=.5+.5*np.cos(np.linspace(0,np.pi,k))
N=round((end+TAIL)*FPS);L=N*SR//FPS;y=np.concatenate([y,np.zeros(max(0,L-len(y)))])[:L];TMP=f"natural/_t{seed}.wav"
def lufs(p):
    m=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True,encoding="utf-8",errors="replace").stderr
    s=m[m.rfind("Summary:"):];q=lambda r:float(re.findall(r,s)[-1]);return q(r"I:\s+(-?[\d.]+) LUFS"),q(r"Peak:\s+(-?[\d.]+) dBFS"),q(r"LRA:\s+(-?[\d.]+) LU")
def lim(v,c=-1.5,look=.003,rel=.06):
    up=np.abs(ss.resample_poly(v,4,1)).reshape(-1,4).max(1);gr=np.minimum(1,10**(c/20)/np.maximum(up,1e-9));l=int(look*SR);gm=minimum_filter1d(gr,2*l+1)
    B=48;nb=math.ceil(len(gm)/B);gb=np.pad(gm,(0,nb*B-len(gm)),constant_values=1).reshape(nb,B).min(1);kk=math.exp(-1e-3/rel);s=1.;o=np.empty(nb)
    for i,u in enumerate(gb):
        s=u if u<s else u+(s-u)*kk;o[i]=s
    g=uniform_filter1d(np.minimum(np.repeat(o,B)[:len(v)],gm),l);return v*g,20*np.log10(g)
sf.write(TMP,y,SR,subtype="FLOAT");gain=-15.5-lufs(TMP)[0]
for _ in range(10):
    z,gr=lim(y*10**(gain/20));sf.write(TMP,z,SR,subtype="FLOAT");I,TP,_l=lufs(TMP)
    if abs(I+15.5)<.06:break
    gain+=-15.5-I
rng=np.random.default_rng(1);z=z+(rng.random(L)-rng.random(L))/2**23;sf.write(OUT,z,SR,subtype="PCM_24");I,TP,LRA=lufs(OUT)
json.dump(dict(source=SRC,source_sha256=hashlib.sha256(open(SRC,"rb").read()).hexdigest(),N=N,duration_s=N/FPS,speech_end_s=round(end,3),lead_trim_s=round(LEAD,3),removed_silence_s=round(cut,3),pauses=rep,worst_join_db=round(float(worst),1),I=I,TP=TP,LRA=LRA,limiter_max_db=round(float(gr.min()),2)),open(OUT[:-4]+"_meta.json","w"),indent=1)
os.remove(W);os.remove(TMP);print(f"s{seed} N={N} {N/FPS:.2f}s I {I} TP {TP} LRA {LRA} join<= {worst:.0f}dB lim {gr.min():.1f}dB ride {np.round(ride,1)}\n  ",rep)
