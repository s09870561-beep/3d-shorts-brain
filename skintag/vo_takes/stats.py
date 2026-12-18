import os,librosa,numpy as np
os.environ["HF_HUB_OFFLINE"]="1"
from faster_whisper import WhisperModel
M=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8")
want=''.join(c for c in open('../vo_clean.txt',encoding='utf8').read().lower() if c.isalnum() or c==' ' or c=='\n').split()
for n in("D_MY_PICK_Lawrence",):
    y,sr=librosa.load(f"../VO_LISTEN/{n}.wav",sr=16000)
    s,_=M.transcribe(y,language="en",word_timestamps=True);W=[(w.start,w.end,''.join(c for c in w.word.lower() if c.isalnum())) for g in s for w in g.words]
    ok=[w[2] for w in W]==want;i=lambda k,n=0:[w for w in W if w[2]==k][n]
    f,v,_=librosa.pyin(y,fmin=65,fmax=320,sr=sr,frame_length=1024,hop_length=160);t=np.arange(len(f))*.01;h=i("tearing")[1]
    a,b=np.nanmedian(f[t<h]),np.nanmedian(f[t>h])
    print(n,f"{len(y)/sr:.2f}s words ok {ok} | hook {h:.2f}s pitch {a:.0f} vs body {b:.0f} Hz |",' '.join(f"{k}{q} {i(k,q)[0]:.2f}" for k,q in(("tag",0),("looks",0),("stalk",0),("living",0),("nerves",0),("pull",0),("snaps",0),("bleed",0),("open",0),("bacteria",0),("instead",0),("freeze",0),("dark",0),("falls",0))))
