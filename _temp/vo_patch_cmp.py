import json, subprocess, numpy as np, sys
sys.stdout.reconfigure(encoding="utf-8")
SR=16000
def load(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).astype(float)
def db(v): return 20*np.log10(np.sqrt(np.mean(v**2))+1e-12)
def f0(x):
    out=[];n,h=640,160;lo,hi=SR//400,SR//70
    for i in range(0,len(x)-n,h):
        fr=x[i:i+n]-x[i:i+n].mean()
        if (fr**2).sum()<1e-3: continue
        ac=np.correlate(fr,fr,"full")[n-1:];lag=lo+np.argmax(ac[lo:hi])
        if ac[lag]/ac[0]>0.5: out.append(SR/lag)
    v=np.array(out); v=v[(v>80)&(v<260)]; return np.median(v), np.std(12*np.log2(v/np.median(v)))
def bands(x):
    n=1024;sp=np.zeros(n//2+1)
    for i in range(0,len(x)-n,n//2): sp+=np.abs(np.fft.rfft(x[i:i+n]*np.hanning(n)))**2
    f=np.fft.rfftfreq(n,1/SR); e=[(80,250),(250,600),(600,1500),(1500,3500),(3500,7900)]
    return np.array([10*np.log10(sp[(f>=a)&(f<b)].sum()/sp.sum()) for a,b in e])
def stats(x,W):
    seg=x[int(W[0]["s"]*SR):int(W[-1]["e"]*SR)]
    body=np.concatenate([x[int(w["s"]*SR):int(w["e"]*SR)] for w in W[:-1]]); last=x[int(W[-1]["s"]*SR):int(W[-1]["e"]*SR)]
    p,ps=f0(seg); return dict(dur=W[-1]["e"]-W[0]["s"], rate=len(W)/(W[-1]["e"]-W[0]["s"]), lvl=db(body), end=db(last)-db(body), pitch=p, pvar=ps, bands=bands(seg))
x=load("vo_takes/v2_take5.mp3"); T=json.load(open("vo_work/v2_take5_words.json",encoding="utf-8"))
t=[w["w"].lower().strip(".,?!") for w in T]
i=t.index("but"); j=i+t[i:].index("you")      # sentence 2
k=j+1; l=k+t[k:].index("them")                 # sentence 3
ctx=stats(x,T[:i]+T[l+1:l+12])                 # surrounding context for voice match
O={"A":stats(x,T[i:j+1]),"B":stats(x,T[k:l+1])}
print(f"context: pitch {ctx['pitch']:.0f}Hz level {ctx['lvl']:.1f}dB")
print("orig sentence A ('But radioactive...') %.0f-%.2fs, B ('So you lay...') %.2f-%.2fs"%(T[i]["s"],T[j]["e"],T[k]["s"],T[l]["e"]))
for name,ref in (("A","orig"),("B","orig")): pass
for lab,files in (("A",["p1","p2"]),("B",["p3","p4"])):
    o=O[lab]; print(f"\n{lab} original: dur {o['dur']:.2f}s rate {o['rate']:.2f} lvl {o['lvl']:.1f} END {o['end']:+.1f}dB pitch {o['pitch']:.0f}Hz var {o['pvar']:.2f}st")
    for f in files:
        y=load(f"vo_takes/patch/{f}.mp3"); W=json.load(open(f"vo_work/patch_{f}_words.json",encoding="utf-8")); s=stats(y,W)
        tim=np.abs(s["bands"]-ctx["bands"]).mean(); otim=np.abs(o["bands"]-ctx["bands"]).mean()
        print(f"  {f}: dur {s['dur']:.2f}s rate {s['rate']:.2f} lvl {s['lvl']:.1f} END {s['end']:+.1f}dB pitch {s['pitch']:.0f}Hz ({s['pitch']-ctx['pitch']:+.0f} vs context) var {s['pvar']:.2f}st  tone diff vs context {tim:.2f}dB (orig {otim:.2f})")
