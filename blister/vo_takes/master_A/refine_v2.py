"""Refine CTC word starts (V2_fa.json) acoustically. Rule checked by eye on zoomed spectrograms 2026-12-09:
stop-initial words: CTC start = burst (keep). Other words: CTC fires late on the vowel/nasal, so start = previous word's CTC end,
moved forward past any silent gap. Words after a pause: walk back from the CTC start to where energy begins. Writes V2_refined.json."""
import json,re,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
x,S=sf.read(r"D:\3d shorts\blister\blister_vo_v2_LOCKED.wav");H=.005;e=10*np.log10(np.maximum(uniform_filter1d(x*x,int(.01*S)),1e-14))[::int(H*S)];pk=np.percentile(e,99.5);TH=pk-42
fa=json.load(open("V2_fa.json"));idx=lambda t:int(round(t/H))
STOP=re.compile(r"^(p|b|t(?!h)|d|k|c(?!e|i)|g|j|ch|q)",re.I)
out=[]
for i,w in enumerate(fa):
    s=w["s"];wd=re.sub(r"\W","",w["w"]).lower();how=""
    pause= i==0 or s-fa[i-1]["e"]>0.25
    if pause:
        j=idx(s)
        while j>0 and e[j-1]>TH+7 and s-(j-1)*H<.07:j-=1
        r=j*H;how="pause:walkback"
    elif STOP.match(wd):r=s;how="stop:ctc"
    else:
        j0=idx(fa[i-1]["e"]);j1=idx(s);q=[j for j in range(j0,j1) if e[j]<=TH+3]
        if q:r=(q[-1]+1)*H;how="gap:onset"
        else:r=j0*H;how="prev_end"
        r=min(r,s)
    out.append(dict(w=w["w"],s=round(max(r,0),3),ctc=s,rule=how))
for i in range(1,len(out)):assert out[i]["s"]>out[i-1]["s"],(i,out[i])
json.dump(out,open("V2_refined.json","w"),indent=0)
for i,o in enumerate(out):print(f"{i:3d} {o[chr(119)]:13s} {o[chr(115)]:7.3f} ctc {o[chr(99)+chr(116)+chr(99)]:7.3f} {o[chr(114)+chr(117)+chr(108)+chr(101)]}")
