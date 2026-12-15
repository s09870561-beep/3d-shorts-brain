import glob,re,subprocess,difflib,numpy as np,os,sys
from faster_whisper import WhisperModel
H=os.path.dirname(os.path.abspath(__file__))
norm=lambda s:re.findall(r"[a-z']+",s.lower().replace("’","'"))
ref=norm(open(H+"/../vo_clean.txt",encoding="utf8").read())
root=sys.argv[1]; m=WhisperModel(root,device="cpu",compute_type="int8")
try: import librosa
except ImportError: librosa=None
for f in sorted(glob.glob(H+"/lawrence_v4_t?.mp3")):
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    seg,_=m.transcribe(a,language="en",word_timestamps=True,beam_size=5,condition_on_previous_text=False)
    W=[w for s in seg for w in s.words]; h=norm(" ".join(w.word for w in W))
    d=[(t,ref[i:j],h[k:l]) for t,i,j,k,l in difflib.SequenceMatcher(None,ref,h,autojunk=False).get_opcodes() if t!="equal"]
    print(os.path.basename(f),"words",len(h),"/",len(ref),"speech %.2f-%.2f  %.2f w/s"%(W[0].start,W[-1].end,len(ref)/(W[-1].end-W[0].start)))
    print("  diffs:",d or "none"); print("  low conf:",[(w.word.strip(),round(w.start,2),round(w.probability,2)) for w in W if w.probability<.55])
    if librosa:
        p=librosa.yin(a,fmin=65,fmax=350,sr=16000); r=librosa.feature.rms(y=a,frame_length=2048,hop_length=512)[0][:len(p)]; p=p[:len(r)][r>r.max()*.12]
        st=12*np.log2(p/np.median(p)); print("  pitch median %.0f Hz, spread (10-90%%) %.1f semitones"%(np.median(p),np.percentile(st,90)-np.percentile(st,10)))
