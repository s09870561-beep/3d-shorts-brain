import sys,re,subprocess,numpy as np
from faster_whisper import WhisperModel
ref=open(r"D:\3d shorts\dna\vo_tts_v1.txt",encoding="utf8").read().split("]",1)[1]
norm=lambda s:re.findall(r"[a-z0-9']+",s.lower().replace("-"," "))
R=norm(ref);m=WhisperModel(sys.argv.pop(1),device="cpu",compute_type="int8")
import difflib
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,language="en",beam_size=5);h=" ".join(s.text for s in segs)
    H=norm(h.replace("meters","metres").replace("kilometers","kilometres").replace("9.5","nine and a half").replace("6 billion","six billion").replace("3 trillion","three trillion").replace(" 2 "," two ").replace("9 in 10","nine in ten"))
    d=[(op,R[i1:i2],H[j1:j2]) for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,R,H).get_opcodes() if op!="equal"]
    print(f.split("\\")[-1],"ref",len(R),"hyp",len(H),"diffs",d);print("  ",h.strip())
