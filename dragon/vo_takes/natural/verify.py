import glob,subprocess,sys,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1],device="cpu",compute_type="int8")
for f in sorted(glob.glob("../../VO_LISTEN/*.wav")):
    z=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    W=[w for s in m.transcribe(z,language="en",word_timestamps=True,beam_size=5,condition_on_previous_text=False)[0] for w in s.words]
    print(f); print("  ","".join(w.word for w in W))
    k=[i for i,w in enumerate(W) if "animal" in w.word.lower()][-1];c=z[int((W[k-2].start-.25)*16000):int((W[k].end+.2)*16000)]
    print("   isolated:",[s.text for s in m.transcribe(c,language="en")[0]],"at",round(float(W[k-2].start),2))
    print("   gaps max %.2f"%max(q.start-p.end for p,q in zip(W,W[1:])), "| mouth/goodbye at",[round(float(w.start),1) for w in W if "mouth" in w.word or "butt" in w.word or "flame" in w.word])
