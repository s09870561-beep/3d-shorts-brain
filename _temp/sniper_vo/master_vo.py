"""Sniper VO master. Natural speed (no stretch/pitch). Pauses shortened inside digital-silence only, drama holds kept.
Zero-phase EQ -> phrase rider -> split-band de-ess -> 2.5:1 comp -> TP limiter. 48k/24-bit mono, length = N/30 s."""
import re,subprocess,math,json,sys,hashlib,glob
import numpy as np,soundfile as sf,scipy.signal as ss
from scipy.ndimage import minimum_filter1d,uniform_filter1d
SR,FPS,TAIL=48000,30,0.30
TIGHT=sys.argv[1]=='tight'; OUT=sys.argv[2]
# (raw start, raw end, target s) ; pauses not listed stay exactly as performed
P=[(2.015,2.330,.20),(4.065,4.510,.28),(7.525,7.890,.24),(8.780,9.305,.36),(11.195,11.550,.24),(14.565,14.980,.24),
(18.290,18.660,.30),(19.560,19.955,.22),(22.755,23.095,.28),(23.955,24.350,.22),(26.455,26.805,.22),(27.680,28.000,.22),
(28.835,29.225,.30),(29.815,30.235,.30),(34.615,35.020,.32),(35.785,36.160,.26),(37.375,37.665,.22),(38.860,39.150,.22),(47.630,48.070,.36)]
PH=[0,2.2,4.3,6.57,7.7,9.0,11.4,13.15,14.8,18.5,19.75,22.9,24.15,26.6,27.85,29.0,30.0,31.35,34.8,36.0,37.5,39.0,41.1,43.1,44.55,45.55,46.22,47.85,50.29]
x,sr=sf.read('raw_48k.wav');assert sr==SR and x.ndim==1
x=x-x.mean()
# --- zero-phase EQ
n=1<<int(np.ceil(np.log2(len(x)+SR)));f=np.fft.rfftfreq(n,1/SR);o=lambda c:np.log2(np.maximum(f,1)/c)
g=-2.0*np.exp(-.5*(o(170)/.55)**2)-1.2*np.exp(-.5*(o(2700)/.6)**2)+1.0*np.exp(-.5*(o(850)/.6)**2)-2.4/(1+np.exp(-(o(4000))*5))
H=10**(g/20)/np.sqrt(1+(76/np.maximum(f,1e-3))**8)
x=np.fft.irfft(np.fft.rfft(x,n)*H,n)[:len(x)]
def env(s,ms):
    k=max(1,int(ms*SR/1000));return np.sqrt(np.maximum(uniform_filter1d(s*s,k),1e-14))
# --- phrase rider: 50 % of the deviation from the median, max +-2 dB, changes happen inside pauses
lv=[]
for a,b in zip(PH,PH[1:]):
    s=x[int(a*SR):int(b*SR)];e=env(s,10)[::480]**2;lv.append(10*np.log10(e[e>e.max()*1e-3].mean()))
lv=np.array(lv);ride=np.clip(.5*(np.median(lv)-lv),-2,2);G=np.zeros(len(x))
for a,b,r in zip(PH,PH[1:],ride):G[int(a*SR):int(b*SR)]=r
x=x*10**(uniform_filter1d(G,int(.06*SR))/20)
def smooth(gr,att,rel):  # gr in dB (<=0), block 0.5 ms
    B=24;m=math.ceil(len(gr)/B);q=np.pad(gr,(0,m*B-len(gr))).reshape(m,B).min(1);ka,kr=math.exp(-.5/att),math.exp(-.5/rel);s=0;o=np.empty(m)
    for i,t in enumerate(q):
        k=ka if t<s else kr;s=t+(s-t)*k;o[i]=s
    return np.interp(np.arange(len(gr)),np.arange(m)*B+B/2,o)
# --- de-ess 5-10.5 kHz
sb=ss.sosfiltfilt(ss.butter(2,[5000,10500],'band',fs=SR,output='sos'),x);e=20*np.log10(env(sb,6))
th=np.percentile(e[e>-60],88);ds=smooth(np.maximum(-(np.maximum(e-th,0))*(1-1/3),-5),1.5,40);x=x+sb*(10**(ds/20)-1)
# --- 2.5:1 compressor
e=20*np.log10(env(x,8));v=e[e>-45];th=np.percentile(v,55);cg=smooth(np.maximum(-(np.maximum(e-th,0))*(1-1/2.5),-8),6,90);la=int(.004*SR)
x=x*10**(np.concatenate([cg[la:],np.repeat(cg[-1],la)])/20)
print(f'ride {ride.min():+.1f}..{ride.max():+.1f} dB | de-ess max {ds.min():.1f} | comp median GR on speech {np.median(cg[e>-45]):.1f}, max {cg.min():.1f}')
# --- pause edit: remove the middle of each silence, 8 ms raised-cosine crossfade
off=50.155;edits=[];X=int(.008*SR);w=.5-.5*np.cos(np.pi*(np.arange(X)+.5)/X);parts=[];cur=0;y=None
def app(y,s):
    if y is None:return s.copy()
    y=y.copy();y[-X:]=y[-X:]*(1-w)+s[:X]*w;return np.concatenate([y,s[X:]])
if TIGHT:
    for a,b,t in P:
        # keep 55 % of target after the outgoing word (natural tail), 45 % before the incoming one
        c0=int((a+t*.55)*SR);c1=int((b-t*.45)*SR);assert c1>c0
        y=app(y,x[cur:c0+X//2]);cur=c1-X//2;edits.append((a,b,round((c1-c0)/SR,4),c0/SR))
y=app(y,x[cur:int((off+.06)*SR)])
cut=sum(q[2] for q in edits);end=off-cut
k=int(.003*SR);y[:k]*=np.linspace(0,1,k);k=int(.05*SR);y[-k:]*=.5+.5*np.cos(np.linspace(0,np.pi,k))
N=round((end+TAIL)*FPS);L=N*SR//FPS;y=np.concatenate([y,np.zeros(max(0,L-len(y)))])[:L]
def lufs(p):
    m=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,encoding='utf-8',errors='replace').stderr
    s=m[m.rfind('Summary:'):];q=lambda r:float(re.findall(r,s)[-1]);return q(r'I:\s+(-?[\d.]+) LUFS'),q(r'Peak:\s+(-?[\d.]+) dBFS'),q(r'LRA:\s+(-?[\d.]+) LU')
def lim(v,c=-1.5,look=.003,rel=.06):
    up=np.abs(ss.resample_poly(v,4,1)).reshape(-1,4).max(1);gr=np.minimum(1,10**(c/20)/np.maximum(up,1e-9));l=int(look*SR);gm=minimum_filter1d(gr,2*l+1)
    B=48;nb=math.ceil(len(gm)/B);gb=np.pad(gm,(0,nb*B-len(gm)),constant_values=1).reshape(nb,B).min(1);kk=math.exp(-1e-3/rel);s=1.;o=np.empty(nb)
    for i,t in enumerate(gb):
        s=t if t<s else t+(s-t)*kk;o[i]=s
    gg=uniform_filter1d(np.minimum(np.repeat(o,B)[:len(v)],gm),l);return v*gg,20*np.log10(gg)
sf.write('w.wav',y,SR,subtype='FLOAT');gain=-15.5-lufs('w.wav')[0]
for it in range(10):
    z,gr=lim(y*10**(gain/20));sf.write('w.wav',z,SR,subtype='FLOAT');I,TP,_=lufs('w.wav')
    if abs(I+15.5)<.06:break
    gain+=-15.5-I
rng=np.random.default_rng(1);z=z+(rng.random(L)-rng.random(L))/2**23
sf.write(OUT,z,SR,subtype='PCM_24');I,TP,LRA=lufs(OUT)
src=glob.glob(r'D:/3d shorts/sniper/vo_takes/ElevenLabs_2026-12-06T18*.mp3')[0]
json.dump(dict(source=src,source_sha256=hashlib.sha256(open(src,'rb').read()).hexdigest(),N=N,duration_s=N/FPS,speech_end_s=round(end,3),removed_silence_s=round(cut,3),I=I,TP=TP,LRA=LRA,gain_db=round(gain,2),limiter_max_gr_db=round(gr.min(),2),edits=edits,tempo=1.0),open(OUT.replace('.wav','_meta.json'),'w'),indent=1)
print(f'{OUT}: N={N} {N/FPS:.3f}s end {end:.3f} cut {cut:.3f}s | I {I} TP {TP} LRA {LRA} | gain {gain:+.1f} limiter max {gr.min():.1f} dB, >1dB on {100*(gr<-1).mean():.1f}% >3dB {100*(gr<-3).mean():.2f}%')
