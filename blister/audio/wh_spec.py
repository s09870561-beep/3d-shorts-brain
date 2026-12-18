# Spectrogram of the whoosh stem with the camera speed drawn on top (cyan): each whoosh should swell, peak and fade with its move.
import json,sys,numpy as np,soundfile as sf
from PIL import Image,ImageDraw
from scipy.signal import spectrogram
w,SR=sf.read(sys.argv[1]);w=w.mean(1);k=np.array(json.load(open(sys.argv[2])));rows=[]
for a,b in ((1,280),(280,560),(560,840),(840,1098)):
    s0,s1=int((a-1)/30*SR),int((b-1)/30*SR);f,t,S=spectrogram(w[s0:s1],SR,nperseg=1024,noverlap=1024-160)
    S=10*np.log10(S[f<12000]+1e-14);S=np.clip((S+110)/70,0,1)[::-1];W=(b-a)*6;H=200
    im=Image.fromarray((np.stack([S**.8*255,S**1.8*200,S**3*120],-1)).astype(np.uint8)).resize((W,H));d=ImageDraw.Draw(im)
    d.line([((f_-a)*6,H-1-min(H-1,k[f_-1]*H/16)) for f_ in range(a,b)],fill=(0,255,255),width=2)
    for f_ in range(a,b):
        if f_%30==1: d.text(((f_-a)*6+2,2),str(f_),fill=(255,255,255))
    im2=Image.new('RGB',(1680,H));im2.paste(im,(0,0));rows.append(im2)
O=Image.new('RGB',(1680,len(rows)*205));[O.paste(r,(0,i*205)) for i,r in enumerate(rows)];O.save(sys.argv[3])
