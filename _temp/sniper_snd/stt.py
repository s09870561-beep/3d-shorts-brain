import re,difflib,wave,numpy as np
from faster_whisper import WhisperModel
w=wave.open("D:/3d shorts/_temp/sniper_snd/phone.wav"); au=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
m=WhisperModel("small.en",device="cpu",compute_type="int8",download_root="D:/3d shorts/_temp/whisper_models",local_files_only=True)
s,_=m.transcribe(au,beam_size=5,condition_on_previous_text=False);t=" ".join(x.text for x in s);print(t)
n=lambda q:re.findall(r"[a-z0-9]+",q.lower());a=n(open("D:/3d shorts/sniper/vo_draft_v3.txt",encoding="utf8").read());b=n(t)
print("DIFF",[(o,a[i:j],b[k:l]) for o,i,j,k,l in difflib.SequenceMatcher(None,a,b,False).get_opcodes() if o!="equal"])
