import subprocess, numpy as np, os, sys
os.environ["HF_HUB_OFFLINE"]="1"
from faster_whisper import WhisperModel
M=WhisperModel(r"D:\3d shorts\_temp\whisper_models\models--Systran--faster-whisper-small.en\snapshots\d1d751a5f8271d482d14ca55d9e2deeebbae577f",device="cpu",compute_type="int8")
for f in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-af","highpass=f=300,lowpass=f=7000","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    seg,_=M.transcribe(x,language="en",beam_size=5); print("==",os.path.basename(f)); print(" ".join(s.text.strip() for s in seg))
