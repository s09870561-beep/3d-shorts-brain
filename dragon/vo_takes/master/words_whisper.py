"""stt_venv python words_whisper.py in.wav out.json"""
import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",sys.argv[1],"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
m=WhisperModel(r"D:/3d shorts/_temp/whisper_models/models--Systran--faster-whisper-small.en/snapshots/d1d751a5f8271d482d14ca55d9e2deeebbae577f",device="cpu",compute_type="int8")
W=[dict(w=w.word.strip(),s=float(w.start),e=float(w.end),p=float(w.probability)) for s in m.transcribe(a,language="en",word_timestamps=True,condition_on_previous_text=False)[0] for w in s.words]
json.dump(W,open(sys.argv[2],"w"),indent=0);print(len(W),"words")
