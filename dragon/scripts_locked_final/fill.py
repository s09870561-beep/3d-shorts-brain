# fill.py <dir> : missing single frames are interpolated from both neighbours by optical flow, never across a join
import cv2,numpy as np,sys,os
D=sys.argv[1]; CUTS={240,333,386,672,736,944,1185,103}; P=lambda f:f"{D}/f_{f:04d}.png"; ok=lambda f:1<=f<=1191 and os.path.exists(P(f)) and os.path.getsize(P(f))>5000
miss=[f for f in range(1,1192) if not ok(f)]; bad=[]; made=[]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
for f in miss:
    a,b=ok(f-1) and f-1 not in made and f not in CUTS,ok(f+1) and (f+1) not in CUTS
    if a and b:
        A,B=cv2.imread(P(f-1)),cv2.imread(P(f+1)); g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in(A,B)]; F,G=dis.calc(g[0],g[1],None),dis.calc(g[1],g[0],None); h,w=g[0].shape; y,x=np.mgrid[0:h,0:w].astype(np.float32)
        wa=cv2.remap(A,x-.5*F[...,0],y-.5*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); wb=cv2.remap(B,x-.5*G[...,0],y-.5*G[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); im=((wa+wb)/2+.5).astype(np.uint8)
    elif a: im=cv2.imread(P(f-1))
    elif ok(f+1): im=cv2.imread(P(f+1))
    else: bad.append(f); continue
    cv2.imwrite(P(f),im); made.append(f)
open(D+"/interpolated.txt","w").write(" ".join(map(str,made))); print("interpolated",len(made),"unfillable",bad)
