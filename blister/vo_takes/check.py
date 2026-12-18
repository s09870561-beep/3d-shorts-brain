"""check.py <files...> : greedy wav2vec2 transcript (independent of the script) + word diff, pitch, speed. Run with _temp/align_venv."""
import os,re,sys,difflib
os.environ["TORCH_HOME"]=r"D:\3d shorts\_temp\torch_hub"
import torch,torchaudio,numpy as np,subprocess
B=torchaudio.pipelines.WAV2VEC2_ASR_LARGE_LV60K_960H;m=B.get_model().eval();L=B.get_labels()
ref=[re.sub(r"[^A-Z']","",w.upper()) for w in open("../vo_clean.txt",encoding="utf8").read().split()]
for f in sys.argv[1:]:
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout;x=np.frombuffer(r,np.float32).copy()
    with torch.inference_mode():e=m(torch.from_numpy(x)[None])[0][0].argmax(-1).tolist()
    s="".join(L[a] for a,b in zip(e,[None]+e) if a!=b and a!=0);h=[w for w in s.split("|") if w]
    R=ref[:25] if "hook_s" in f else ref
    print("==",f,f"{len(x)/16000:.2f}s",len(h),"words heard")
    for o in difflib.SequenceMatcher(None,R,h).get_opcodes():
        if o[0]!="equal":print("   ",o[0],R[o[1]:o[2]],"->",h[o[3]:o[4]])
