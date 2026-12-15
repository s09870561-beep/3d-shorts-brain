import glob,re,subprocess,difflib,numpy as np,os,sys
from faster_whisper import WhisperModel
H=os.path.dirname(os.path.abspath(__file__)); S=16000
norm=lambda s:re.findall(r"[a-z']+",s.lower().replace("10","ten").replace("puss","pus").replace("’","'"))
ref=norm(open(H+"/../../vo_clean_v2.txt",encoding="utf8").read())
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8")
def dec(f,af=None):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(S)]+(["-af",af] if af else [])+["-f","f32le","-"],capture_output=True).stdout,np.float32)
for f in sorted(glob.glob(H+"/*.mp3")):
    a=dec(f); seg,_=m.transcribe(a,language="en",word_timestamps=True,beam_size=5,condition_on_previous_text=False)
    W=[w for s in seg for w in s.words]; h=norm(" ".join(w.word for w in W))
    d=[(ref[i:j],h[k:l]) for t,i,j,k,l in difflib.SequenceMatcher(None,ref,h,autojunk=False).get_opcodes() if t!="equal"]
    b=dec(f,"lowpass=900"); n=1024;T=[];P=[];E=[]
    for i in range(0,len(b)-n,160):
        w=b[i:i+n]*np.hanning(n);r=np.fft.irfft(abs(np.fft.rfft(w,4096))**2);e=r[0]
        if e<1e-9: continue
        lo,hi=S//320,S//65;k=lo+np.argmax(r[lo:hi])
        if r[k]/e>.55: T.append(i/S);P.append(S/k);E.append(e)
    T,P,E=map(np.array,(T,P,E));ok=E>E.max()*1e-3;T,P=T[ok],P[ok];st=12*np.log2(P/np.median(P))
    # phrases = split on sentence punctuation
    ph=[];c=[]
    for w in W:
        c.append(w)
        if re.search(r"[.?!]$",w.word.strip()): ph.append((c[0].start,c[-1].end));c=[]
    lv=[];pm=[]
    for x,y in ph:
        s=a[int(x*S):int(y*S)]; e=np.array([np.mean(s[i:i+160]**2) for i in range(0,len(s)-160,160)])
        if len(e)<10: continue
        lv.append(10*np.log10(e[e>e.max()*1e-3].mean())); q=(T>=x)&(T<=y)
        if q.sum()>5: pm.append(np.median(st[q]))
    gaps=[(round(p.end,2),round(q.start-p.end,2)) for p,q in zip(W,W[1:]) if q.start-p.end>.7]
    print(f"{os.path.basename(f):26s} len {len(a)/S:.1f}s speech {W[0].start:.2f}-{W[-1].end:.2f} {len(ref)/(W[-1].end-W[0].start):.2f} w/s | {np.median(P):.0f} Hz pitch spread {np.percentile(st,90)-np.percentile(st,10):.1f} st, top {np.percentile(st,98):+.1f} | phrase pitch sd {np.std(pm):.2f} st | phrase level sd {np.std(lv):.1f} range {np.ptp(lv):.1f} dB")
    print("    diffs:",d or "none","| long gaps:",gaps,"| low conf:",[(w.word.strip(),round(w.start,2),round(w.probability,2)) for w in W if w.probability<.5])
