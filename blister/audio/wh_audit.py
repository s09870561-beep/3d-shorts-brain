# For every camera move: whoosh stem level vs the rest of the mix in a +-0.25 s window around the move's speed peak.
import json,sys,numpy as np,soundfile as sf
from scipy.signal import find_peaks,butter,sosfiltfilt
D=sys.argv[1];k=np.array(json.load(open(sys.argv[2])));SR=48000
L=lambda n:sf.read(f'{D}/{n}.wav')[0].mean(1)
w=L('whoosh');rest=sum(L(n) for n in('voice','fx','hero','space','amb','music'))
bp=sosfiltfilt.__call__ if False else None;so=butter(2,[300,7000],'band',fs=SR,output='sos');ph=lambda x:sosfiltfilt(so,x)
pw,pr_=ph(w),ph(rest)
pk,pr=find_peaks(k,height=.75,prominence=.35,distance=8);bad=0
for p,h in zip(pk,pr['peak_heights']):
    c=int(p/30*SR);a,b=max(0,c-int(.3*SR)),c+int(.2*SR)
    r=lambda x:np.sqrt(np.mean(x[a:b]**2))+1e-9
    rel=20*np.log10(r(w)/r(rest));relp=20*np.log10(r(pw)/r(pr_));ok=rel>-9;bad+=not ok
    print(f"f{p+1:4d} cam {h:5.2f}  whoosh vs mix {rel:6.1f} dB  phone {relp:6.1f}  {'ok' if ok else 'LOW'}")
print('low',bad,'of',len(pk))
