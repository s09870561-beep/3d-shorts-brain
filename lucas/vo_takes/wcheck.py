import sys,re,subprocess,numpy as np
from faster_whisper import WhisperModel
ref=open(r"D:\3d shorts\lucas\vo_tts_v1.txt",encoding="utf8").read().split("]",1)[1]
norm=lambda s:re.findall(r"[a-z0-9']+",s.lower().replace("-"," ").replace("u.s.","u s"))
R=norm(ref);m=WhisperModel(sys.argv.pop(1),device="cpu",compute_type="int8")
import difflib
for f in sys.argv[1:]:
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    segs,_=m.transcribe(a,language="en",beam_size=5);h=" ".join(s.text for s in segs)
    import re as _r;hh=h.replace("kilometers","kilometres").replace("U.S.","u s").replace("US ","u s ").replace("1919","nineteen nineteen").replace("49","forty nine").replace("300","three hundred").replace("500","five hundred").replace("19 ","nineteen ").replace(" 3 "," three ").replace("1,400","fourteen hundred").replace("1400","fourteen hundred").replace("17-year-old","seventeen year old").replace("17 year old","seventeen year old").replace(" 200 "," two hundred ").replace("one hundred","a hundred").replace(" 4 "," four ").replace(" 5 "," five ").replace("centimeters","centimetres");H=norm(hh)
    d=[(op,R[i1:i2],H[j1:j2]) for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,R,H).get_opcodes() if op!="equal"]
    print(f.split("\\")[-1],"ref",len(R),"hyp",len(H),"diffs",d);print("  ",h.strip())
