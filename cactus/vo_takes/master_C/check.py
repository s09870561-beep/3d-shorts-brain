import numpy as np,soundfile as sf,scipy.signal as ss,json
def lt(p):
    y,r=sf.read(p);f,P=ss.welch(y,r,nperseg=8192);c=np.array([100,160,250,400,630,1000,1600,2500,4000,6300,10000]);o=np.array([10*np.log10(P[(f>=k/1.26)&(f<k*1.26)].sum()) for k in c]);return c,o-10*np.log10((10**(o/10)).sum())
c,a=lt("raw.wav");_,m=lt("C.wav");print("band diff master-raw dB",dict(zip(c.tolist(),(m-a).round(1).tolist())))
M=json.load(open("C_meta.json"));x,S=sf.read("raw.wav");y,_=sf.read("C.wav");cum=M["lead_trim_s"]
L=lambda s:round(float(20*np.log10(np.sqrt((s**2).mean())+1e-9)))
for p,q,d,c0 in M["edits"]:
    t=c0-cum;cum+=d;print(f"join {t:.2f}: raw {L(x[int((c0-.012)*S):int((c0+.012)*S)])}/{L(x[int((c0+d-.012)*S):int((c0+d+.012)*S)])} dB, cut {d:.2f}s")
print("tail last 0.2s rms",L(y[-int(.2*S):]),"dB | length",len(y)/S,"s =",len(y)/S*30,"frames | sr",S,sf.info("C.wav").subtype)
