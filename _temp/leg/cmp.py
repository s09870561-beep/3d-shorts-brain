import cv2,numpy as np,sys
# side by side: zack | ours, with zack's edges drawn over ours
pre=sys.argv[1]; out=sys.argv[2]; names=sys.argv[3].split(","); ref=dict(med="z21",close="z131",wide="z901"); H=int(sys.argv[4]) if len(sys.argv)>4 else 900; ov=len(sys.argv)>5
r=[]
for n in names:
    a=cv2.imread(ref[n]+".png"); b=cv2.imread(pre+n+".png"); a=cv2.resize(a,(H*9//16,H),interpolation=3); b=cv2.resize(b,(H*9//16,H),interpolation=3)
    if ov: e=cv2.Canny(cv2.GaussianBlur(a,(5,5),0),40,110); b[e>0]=(255,0,255)
    r+=[a,b]
cv2.imwrite(out,np.hstack(r))
