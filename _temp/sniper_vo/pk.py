import soundfile as sf,numpy as np,json,scipy.signal as ss
x,sr=sf.read('raw_48k.wav'); W=[w for s in json.load(open('raw_whisper.json',encoding='utf-8'))['segments'] for w in s['words']]
def wd(t):
    return next((w['word'].strip() for w in W if w['start']-.02<=t<=w['end']+.05),'-')
h=int(.01*sr);n=len(x)//h;p=abs(x[:n*h]).reshape(n,h).max(1)
print('top peaks');used=[]
for i in np.argsort(-p):
    if all(abs(i-j)>8 for j in used):
        used.append(i);s=x[i*h:(i+1)*h];print(f'{i*.01:.2f}s {20*np.log10(p[i]):.1f} dB sign {"+" if s.max()>-s.min() else "-"} {wd(i*.01)}')
    if len(used)>=22:break
print('max',x.max(),'min',x.min())
P=20*np.log10(np.percentile(p,[50,80,90,95,99,99.9])); print(P.round(1))
# K-weighted-ish phrase loudness
b=ss.butter(2,100,'high',fs=sr,output='sos');y=ss.sosfilt(b,x)
gaps=[0]+[k+1 for k in range(len(W)-1) if W[k+1]['start']-W[k]['end']>.15]+[len(W)]
sb=ss.sosfiltfilt(ss.butter(4,[5000,9500],'band',fs=sr,output='sos'),x)
for a,c in zip(gaps,gaps[1:]):
    if a==c: continue
    s=slice(int(W[a]['start']*sr),int(W[c-1]['end']*sr));z=y[s]
    e=np.array([ (z[i:i+480]**2).mean() for i in range(0,len(z)-480,480)]);g=e[e>e.max()*1e-3].mean()
    q=np.array([ (sb[s][i:i+960]**2).mean() for i in range(0,len(z)-960,480)]).max()
    print(f"{W[a]['start']:6.2f} {10*np.log10(g):6.1f}dB pk {20*np.log10(abs(z).max()):5.1f} sib {10*np.log10(q):6.1f}  "+' '.join(w['word'].strip() for w in W[a:c]))
# clicks: 2nd-diff outliers in quiet
d=np.abs(np.diff(x,3));loc=ss.medfilt(d[::1][:],1)
r=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'))+1e-5
k=np.where((d>1.5*r[:-3])&(d>0.003))[0];print('click candidates',sorted({round(i/sr,2) for i in k}))
