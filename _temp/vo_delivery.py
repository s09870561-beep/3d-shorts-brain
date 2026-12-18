"""Delivery stats of a narration: pitch, melody, speed, pauses. usage: vo_delivery.py <wav/mp3> [words.txt]  (words.txt: start end word; made with whisper if missing)"""
import sys,os,subprocess,numpy as np,librosa
os.environ["HF_HUB_OFFLINE"]="1"
p=sys.argv[1]
y,sr=librosa.load(p,sr=16000,mono=True)
if len(sys.argv)>2:W=[l.rstrip("\n").split("\t") for l in open(sys.argv[2],encoding="utf8")];W=[(float(a),float(b),c) for a,b,c in W]
else:
    from faster_whisper import WhisperModel
    s,_=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8").transcribe(y,language="en",word_timestamps=True)
    W=[(w.start,w.end,w.word.strip()) for g in s for w in g.words]
f,v,_=librosa.pyin(y,fmin=65,fmax=320,sr=sr,frame_length=1024,hop_length=160)
f=f[v&~np.isnan(f)];st=12*np.log2(f/np.median(f))
dur=W[-1][1]-W[0][0];gap=np.array([b[0]-a[1] for a,b in zip(W,W[1:])])
print(f"{os.path.basename(p)}: words {len(W)} speech {dur:.2f}s wps {len(W)/dur:.2f} | f0 median {np.median(f):.0f} Hz  p10-p90 {np.percentile(f,10):.0f}-{np.percentile(f,90):.0f}  melody sd {st.std():.2f} st | gaps>.12s {(gap>.12).sum()} total {gap[gap>.12].sum():.2f}s max {gap.max():.2f}")
if "-t" in sys.argv or len(sys.argv)==2:print("  ",' '.join(w[2] for w in W))
