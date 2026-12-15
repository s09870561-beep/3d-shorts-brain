"""Dragon VO master v2 (user's pick A = natural/lawrence_talk_s75). Natural speed: no stretch, no pitch change, no EQ beyond a 60 Hz high-pass.
Light phrase ride -> light de-ess -> 1.8:1 comp -> true-peak limiter; pauses re-spaced by meaning (only shortened, never lengthened). Breath before 'Unless' kept.
usage: python master_A.py out.wav"""
import re,subprocess,math,json,sys,hashlib
import numpy as np,soundfile as sf,scipy.signal as ss
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR,FPS,TAIL=48000,30,.25;OUT=sys.argv[1];SRC="../natural/lawrence_talk_s75.mp3"
# raw pause start, end, target length
P=[(6.140,6.570,.30),(7.775,8.135,.20),(10.340,10.725,.22),(13.040,13.395,.26),(15.645,16.035,.18),(18.415,18.775,.24),(20.510,20.845,.17),
(23.125,23.485,.30),(27.380,27.770,.24),(28.565,28.840,.20),(32.455,32.865,.32),(35.375,35.765,.28),(38.655,38.965,.18)]
# as performed: dragon|Breathe, explodes|(breath) Unless, mouth?|Goodbye, safe|For one second|Then you cook, Now breathe|One perfect, And that animal?|A beetle
PH=[0,1.25,4.10,6.35,7.95,10.53,11.98,13.2,15.84,18.6,20.68,23.3,24.18,25.43,27.57,28.7,32.66,33.8,35.57,36.57,38.81,41.2]
x,sr=sf.read("raw.wav");assert sr==SR and x.ndim==1
x=ss.sosfiltfilt(ss.butter(2,60,"high",fs=SR,output="sos"),x-x.mean())
env=lambda s,ms:np.sqrt(np.maximum(uniform_filter1d(s*s,max(1,int(ms*SR/1000))),1e-14))
lv=[]
for a,b in zip(PH,PH[1:]):
    e=env(x[int(a*SR):int(b*SR)],10)[::480]**2;lv.append(10*np.log10(e[e>e.max()*1e-3].mean()))
lv=np.array(lv);ride=np.clip(.45*(np.median(lv)-lv),-1.2,1.2);G=np.zeros(len(x))
for a,b,r in zip(PH,PH[1:],ride):G[int(a*SR):int(b*SR)]=r
x=x*10**(uniform_filter1d(G,int(.06*SR))/20)
def smooth(gr,att,rel):
    B=24;m=math.ceil(len(gr)/B);q=np.pad(gr,(0,m*B-len(gr))).reshape(m,B).min(1);ka,kr=math.exp(-.5/att),math.exp(-.5/rel);s=0;o=np.empty(m)
    for i,t in enumerate(q):
        k=ka if t<s else kr;s=t+(s-t)*k;o[i]=s
    return np.interp(np.arange(len(gr)),np.arange(m)*B+B/2,o)
sb=ss.sosfiltfilt(ss.butter(2,[5000,10500],"band",fs=SR,output="sos"),x);e=20*np.log10(env(sb,6));th=np.percentile(e[e>-60],88)
ds=smooth(np.maximum(-np.maximum(e-th,0)*.6,-3.5),1.5,40);x=x+sb*(10**(ds/20)-1)
e=20*np.log10(env(x,10));v=e[e>-45];th=np.percentile(v,60);cg=smooth(np.maximum(-np.maximum(e-th,0)*(1-1/1.8),-5),8,120);la=int(.005*SR)
x=x*10**(np.concatenate([cg[la:],np.repeat(cg[-1],la)])/20)
print(f"ride {ride.min():+.1f}..{ride.max():+.1f} dB | de-ess max {ds.min():.1f} | comp max {cg.min():.1f}")
X=int(.010*SR);w=.5-.5*np.cos(np.pi*(np.arange(X)+.5)/X);y=None;cur=0;edits=[]
def app(y,s):
    if y is None:return s.copy()
    y=y.copy();y[-X:]=y[-X:]*(1-w)+s[:X]*w;return np.concatenate([y,s[X:]])
for a,b,t in P:
    c0=int((a+t*.55)*SR);c1=int((b-t*.45)*SR);assert c1>c0,(a,b,t)
    y=app(y,x[cur:c0+X//2]);cur=c1-X//2;edits.append((a,b,round((c1-c0)/SR,4),round(c0/SR,4)))
off=41.10;y=app(y,x[cur:int((off+.05)*SR)]);cut=sum(q[2] for q in edits);end=off-cut
k=int(.002*SR);y[:k]*=np.linspace(0,1,k);k=int(.04*SR);y[-k:]*=.5+.5*np.cos(np.linspace(0,np.pi,k))
N=round((end+TAIL)*FPS);L=N*SR//FPS;y=np.concatenate([y,np.zeros(max(0,L-len(y)))])[:L]
def lufs(p):
    m=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True,encoding="utf-8",errors="replace").stderr
    s=m[m.rfind("Summary:"):];q=lambda r:float(re.findall(r,s)[-1]);return q(r"I:\s+(-?[\d.]+) LUFS"),q(r"Peak:\s+(-?[\d.]+) dBFS"),q(r"LRA:\s+(-?[\d.]+) LU")
def lim(v,c=-1.5,look=.003,rel=.06):
    up=np.abs(ss.resample_poly(v,4,1)).reshape(-1,4).max(1);gr=np.minimum(1,10**(c/20)/np.maximum(up,1e-9));l=int(look*SR);gm=minimum_filter1d(gr,2*l+1)
    B=48;nb=math.ceil(len(gm)/B);gb=np.pad(gm,(0,nb*B-len(gm)),constant_values=1).reshape(nb,B).min(1);kk=math.exp(-1e-3/rel);s=1.;o=np.empty(nb)
    for i,t in enumerate(gb):
        s=t if t<s else t+(s-t)*kk;o[i]=s
    g=uniform_filter1d(np.minimum(np.repeat(o,B)[:len(v)],gm),l);return v*g,20*np.log10(g)
sf.write("w.wav",y,SR,subtype="FLOAT");gain=-15.5-lufs("w.wav")[0]
for _ in range(10):
    z,gr=lim(y*10**(gain/20));sf.write("w.wav",z,SR,subtype="FLOAT");I,TP,_l=lufs("w.wav")
    if abs(I+15.5)<.06:break
    gain+=-15.5-I
rng=np.random.default_rng(1);z=z+(rng.random(L)-rng.random(L))/2**23
sf.write(OUT,z,SR,subtype="PCM_24");I,TP,LRA=lufs(OUT)
json.dump(dict(source="dragon/vo_takes/natural/lawrence_talk_s75.mp3",source_sha256=hashlib.sha256(open(SRC,"rb").read()).hexdigest(),N=N,duration_s=N/FPS,speech_end_s=round(end,3),removed_silence_s=round(cut,3),I=I,TP=TP,LRA=LRA,gain_db=round(gain,2),limiter_max_gr_db=round(float(gr.min()),2),edits=edits,tempo=1.0),open(OUT.replace(".wav","_meta.json"),"w"),indent=1)
print(f"{OUT}: N={N} {N/FPS:.3f}s speech end {end:.3f} cut {cut:.3f}s | I {I} TP {TP} LRA {LRA} | gain {gain:+.1f} limiter max {gr.min():.1f} dB, >1dB {100*(gr<-1).mean():.1f}% >3dB {100*(gr<-3).mean():.2f}%")
