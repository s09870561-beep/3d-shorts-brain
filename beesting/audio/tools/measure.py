"""python measure.py MIX.wav  -> per-section loudness, band balance, voice margin"""
import sys,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
x,sr=sf.read(sys.argv[1]);v,_=sf.read("beesting/beesting_vo_LOCKED.wav");v=v if v.ndim==1 else v.mean(1);m=x.mean(1);n=min(len(m),len(v));v=np.pad(v,(0,max(0,len(m)-len(v))))[:len(m)]
def b(x,lo,hi): return sosfiltfilt(butter(2,[lo,hi],"band",fs=sr,output="sos"),x)
r=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
SEC=[("S01 sting",1,76),("S02 pump",76,164),("S03 muscles",164,288),("S04 saw",288,404),("S05 venom",404,482),("S06 banana",482,545),("S07 bees",545,620),("S08 card",620,736),("S09 seventy",736,832),("S10 test",832,911),("S11 pull",911,981),("S12 late",981,1101)]
g=np.dot(m,v)/np.dot(v,v);bed=m-g*v;print("voice gain in mix %.2f"%g)
print("section        full   <120  120-400 400-2k  2k-8k  | phone: voice  bed  margin")
for nme,a,c in SEC:
    s=slice(int((a-1)/30*sr),int((c-1)/30*sr));y=m[s];print("%-13s %6.1f %6.1f %6.1f %6.1f %6.1f | %6.1f %6.1f %6.1f"%(nme,r(y),r(b(m,32,120)[s]),r(b(m,120,400)[s]),r(b(m,400,2000)[s]),r(b(m,2000,8000)[s]),r(b(g*v,300,7000)[s]),r(b(bed,300,7000)[s]),r(b(g*v,300,7000)[s])-r(b(bed,300,7000)[s])))
o=subprocess.run(["ffmpeg","-hide_banner","-i",sys.argv[1],"-af","ebur128","-f","null","-"],capture_output=True,text=True,errors="ignore").stderr
M=[float(l.split("M:")[1].split()[0]) for l in o.splitlines() if " M:" in l and "t:" in l]
print("momentary LUFS every .5 s:"," ".join("%.0f"%M[i] for i in range(4,len(M),5)))
