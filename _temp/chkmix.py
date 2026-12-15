import numpy as np,subprocess,json,difflib
SR=48000
ld=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],stdout=subprocess.PIPE).stdout,np.float32).reshape(-1,2).astype(float)
from scipy.signal import butter,sosfilt
m=ld('freefall/audio/freefall_mix_v1.wav'); ph=lambda x:sosfilt(butter(4,[300,7000],'band',fs=SR,output='sos'),x,axis=0); r=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9)
p=ph(m); mono=ph(m.mean(1))
for n,f in (('glass',103),('111',111),('119',119),('200',289),('cloth',483),('water',665),('branch',721),('snow',742),('1943',802),('SMASH',917),('936',936),('loop',1072)):
    a=int((f-1)/30*SR); q=m[a:a+6000]; print(n,f,'peak',round(20*np.log10(np.abs(q).max()),1),'full',round(r(q),1),'phone',round(r(p[a:a+6000]),1),'phone mono',round(r(mono[a:a+6000]),1))
for a,b in ((1,127),(128,400),(400,760),(764,799),(800,916),(917,949),(950,1071)): i,j=int((a-1)/30*SR),int(b/30*SR); print(a,b,'phone',round(r(p[i:j]),1),'full',round(r(m[i:j]),1))
