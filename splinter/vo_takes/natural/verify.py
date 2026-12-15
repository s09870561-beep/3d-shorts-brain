import sys,glob,re,difflib,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8")
n=lambda s:re.findall(r"[a-z']+",s.lower().replace("’","'"))
ref=n(open('../../vo_clean.txt',encoding='utf8').read())
for f in sorted(glob.glob('../../VO_LISTEN/*.wav')):
    z=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    W=[w for s in m.transcribe(z,language="en",word_timestamps=True,beam_size=5,condition_on_previous_text=False)[0] for w in s.words]
    h=n("".join(w.word for w in W))
    print(f,[(ref[i:j],h[k:l]) for t,i,j,k,l in difflib.SequenceMatcher(None,ref,h,autojunk=False).get_opcodes() if t!='equal'] or 'all words ok')
    print('  gaps>.3:',[(p.word.strip(),round(float(q.start-p.end),2)) for p,q in zip(W,W[1:]) if q.start-p.end>.3],'last word ends',round(float(W[-1].end),2),'of',round(len(z)/16000,2))
