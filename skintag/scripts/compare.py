"""compare.py <our png> <zack frame no> <out jpg>: side by side + luma/saturation numbers"""
import sys,cv2,numpy as np
a=cv2.imread(sys.argv[1]);z=cv2.imread('reference/hdW-XeoDzzA/frames30/f_%04d.jpg'%(int(sys.argv[2])+1))
f=lambda i:cv2.resize(i,(720,1280),interpolation=cv2.INTER_AREA)
cv2.imwrite(sys.argv[3],np.hstack([f(z),f(a)]),[1,92])
for n,i in(("zack",z),("ours",a)):
    i=f(i)[:,:,::-1].astype(float)/255;l=i@[.2126,.7152,.0722];s=np.where(i.max(2)>0,(i.max(2)-i.min(2))/np.maximum(i.max(2),1e-6),0);print(n,"luma %.2f sat %.2f dark<.05 %.1f%% white>.97 %.1f%%"%(l.mean(),s.mean(),(l<.05).mean()*100,(l>.97).mean()*100))
