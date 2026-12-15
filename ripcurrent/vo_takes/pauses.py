import sys,json,re,numpy as np,soundfile as sf
from scipy.ndimage import uniform_filter1d
for n in sys.argv[1:]:
    x,SR=sf.read(f"natural/{n}.wav");A=json.load(open(f"natural/{n}.json"))["alignment"];t="".join(A["characters"]);S=A["character_start_times_seconds"];E=A["character_end_times_seconds"]
    db=20*np.log10(np.sqrt(uniform_filter1d(x*x,480))+1e-7);q=db<np.percentile(db,98)-42
    d=np.flatnonzero(np.diff(np.r_[0,q.astype(int),0]));print(n,len(x)/SR)
    print(" sil",[(round(a/SR,2),round(b/SR,2)) for a,b in zip(d[::2],d[1::2]) if b-a>.1*SR])
    b0=t.index("]")+1
    print(" ends",[(t[max(b0,m.start()-12):m.end()].replace("\n"," "),round(E[m.start()],2)) for m in re.finditer(r"[.,]",t) if m.start()>b0])
