import sys,json,subprocess,re,difflib,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8",download_root="D:/3d shorts/_temp/whisper_models");n=lambda s:re.findall(r"[a-z']+",s.lower().replace("10%","ten percent").replace("50","fifty").replace("10","ten").replace("%"," percent").replace("pairs","pears").replace("’","'"))
ref=n(open('../../vo_clean_v2.txt',encoding='utf8').read())
for f in sys.argv[2:]:
    z=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f+".wav","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    W=[w for s in m.transcribe(z,language="en",word_timestamps=True,beam_size=5,condition_on_previous_text=False)[0] for w in s.words]
    h=n("".join(w.word for w in W));print(f,[(ref[i:j],h[k:l]) for t,i,j,k,l in difflib.SequenceMatcher(None,ref,h,autojunk=False).get_opcodes() if t!='equal'] or 'all words ok',len(h),len(ref))
    json.dump([dict(w=w.word.strip(),s=round(float(w.start),3),e=round(float(w.end),3),p=round(float(w.probability),2)) for w in W],open(f+"_whisper.json","w"))
