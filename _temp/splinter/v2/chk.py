import cv2,numpy as np,sys
v,o=sys.argv[1:3]; c=cv2.VideoCapture(v); p=None; D=[]; th={}
want=list(range(1,1079,22))
i=0
while 1:
    k,f=c.read()
    if not k: break
    i+=1; s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32)
    if p is not None: D.append((i,abs(s-p).mean()))
    p=s
    if i in want: th[i]=cv2.resize(f,(196,348),interpolation=cv2.INTER_AREA)
d=dict(D); r=[]
for i in range(4,i-2):
    n=np.median([d.get(j,0) for j in (i-2,i-1,i+1,i+2)]); r.append((d[i]/(n+.6),i,d[i],n))
r.sort(reverse=True); print("frames",p is not None and max(d)); print("jumps",[(a[1],round(a[2],1),round(a[3],1)) for a in r[:14]])
print("repeats",[j for j in d if d[j]<.05])
n=len(th); W=np.zeros((348*((n+9)//10),1960,3),np.uint8)
for q,(j,t) in enumerate(th.items()):
    cv2.putText(t,str(j),(4,16),0,.5,(255,255,255),1); W[q//10*348:q//10*348+348,q%10*196:q%10*196+196]=t
cv2.imwrite(o,W)
