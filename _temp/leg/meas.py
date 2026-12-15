import cv2,numpy as np,sys
R=dict(med=("z21",[("sky",20,20),("sky",20,500),("sky",20,1000),("sky",20,1500),("sky",20,1900),("sky",960,1100),("shinHL",300,480),("shinHL",230,900),("mid",400,700),("mid",400,1500),("mid",330,1250),("shade",690,1150),("shade",640,1500),("edge",215,1150),("cloth",220,120),("cloth",420,240),("clothsh",700,300),("far",760,560),("shoe",900,1780)]),
 close=("z131",[("hl",200,950),("hl",260,600),("mid",400,700),("mid",420,1500),("right",700,900),("shade",960,1100),("edge",30,1000)]))
pre=sys.argv[1]
for n in sys.argv[2].split(","):
    f,pts=R[n]; a=cv2.imread(f+".png")[:,:,::-1].astype(float); b=cv2.resize(cv2.imread(pre+n+".png"),(1080,1920))[:,:,::-1].astype(float)
    for nm,x,y in pts:
        s=(slice(max(0,y-18),y+18),slice(max(0,x-18),x+18)); p=np.median(a[s].reshape(-1,3),0).astype(int); q=np.median(b[s].reshape(-1,3),0).astype(int); print(n,nm,(x,y),"zack",p.tolist(),"ours",q.tolist(),"d",(q-p).tolist())
