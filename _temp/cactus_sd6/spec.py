import numpy as np, soundfile as sf
from scipy.signal import stft
from PIL import Image, ImageDraw
SR=48000; rows=[]
for tag in ("v5","v6"):
    x=sf.read(f"D:/3d shorts/cactus/audio/cactus_mix_{tag}.wav")[0].mean(1)
    f,t,Z=stft(x,SR,nperseg=2048,noverlap=2048-480); A=20*np.log10(np.abs(Z)+1e-7)
    # log-frequency rows 40 Hz..16 kHz
    fl=np.geomspace(40,16000,220); idx=np.searchsorted(f,fl); img=A[idx]
    img=np.clip((img+100)/70,0,1)[::-1]; rows.append((tag,img))
W=rows[0][1].shape[1]; H=220
im=Image.new("RGB",(W,H*2+30),(0,0,0)); d=ImageDraw.Draw(im)
for k,(tag,img) in enumerate(rows):
    c=(np.stack([img**1.5,img**.8*.9,img**.5*.6],-1)*255).astype(np.uint8); im.paste(Image.fromarray(c),(0,k*(H+15)))
    d.text((4,k*(H+15)+2),tag,fill=(255,255,0))
    for fr in (99,200,331,431,515,700,834):
        X=int((fr-1)/30*SR/480); d.line([(X,k*(H+15)),(X,k*(H+15)+H)],fill=(255,255,255)); d.text((X+2,k*(H+15)+H-12),f"S{fr}",fill=(255,255,255))
im=im.resize((1500,im.height)); im.save("spec_v5_v6.png"); print(im.size)
