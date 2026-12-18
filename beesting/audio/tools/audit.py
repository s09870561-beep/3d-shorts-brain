"""which cues can be heard? cue level (its stem, phone band, loudest 40 ms) against everything else at the same time"""
import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import uniform_filter1d
d="beesting/audio/v3/stems/";N=("voice","fx","whoosh","hero","bee","clock","space","amb","music");b=lambda x,lo,hi:sosfiltfilt(butter(2,[lo,hi],"band",fs=48000,output="sos"),x)
W={k:sf.read(d+k+".wav")[0].mean(1) for k in N};BD=((200,600),(600,1800),(1800,5000),(5000,10000));E={k:[np.sqrt(uniform_filter1d(b(v,*q)**2,1920)+1e-14) for q in BD] for k,v in W.items()}
M=dict(fx="fx",wh="whoosh",hero="hero",bee="bee",clock="clock",amb="amb");R=[]
for f,i,bus,g,s0,n in json.load(open(d+"cues.json")):
    a,c=max(0,s0),min(len(W["fx"]),s0+n)
    if c-a<200: continue
    best=-99
    for q in range(4):
        me=E[M[bus]][q][a:c];ot=np.sqrt(sum(E[k][q][a:c]**2 for k in N if k!=M[bus]));best=max(best,float(np.percentile(20*np.log10(me/ot),90)))
    R.append((best,f,i,bus,g))
R.sort();print(len(R),"cues; masked (<-6 dB in every band):",sum(r[0]<-6 for r in R));print(" | ".join(f"f{r[1]:.0f} {r[2]} {r[3]} {r[0]:.0f}" for r in R if r[0]<-6))
