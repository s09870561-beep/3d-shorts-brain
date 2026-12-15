import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
M=sys.argv[1]
for name in ("small.en",):
    m=WhisperModel(M,device="cpu",compute_type="int8")
    for s in (11,23,37):
        a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"veins_s{s}.mp3","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
        R=[]
        for beam in (5,1):
            seg,_=m.transcribe(a,language="en",word_timestamps=True,beam_size=beam,condition_on_previous_text=False,temperature=0)
            W=[w for x in seg for w in x.words];p=np.array([w.probability for w in W]);R.append(p)
            if beam==5: hook=[round(w.probability,2) for w in W[:8]]; low=[(w.word.strip(),round(w.start,1),round(w.probability,2)) for w in W if w.probability<.7]
        print(f"s{s}: mean p {R[0].mean():.3f}  min {R[0].min():.2f}  <0.7: {len(low)}  greedy mean {R[1].mean():.3f} | hook {hook}\n    {low}")
