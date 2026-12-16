"""python merge.py RENDERDIR OUTDIR A B    blur samples -> one PNG per frame, averaged in linear light (16 bit in, 8 bit out with a little dither against banding)"""
import sys,os,cv2,numpy as np
s,o,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);os.makedirs(o,exist_ok=True);rng=np.random.default_rng(7)
for f in range(a,b+1):
    k=f"{s}/f{f:04d}.ok";p=f"{o}/f{f:04d}.png"
    if not os.path.exists(k) or (os.path.exists(p) and os.path.getmtime(p)>os.path.getmtime(k)): continue
    n=int(open(k).read());I=np.mean([(cv2.imread(f"{s}/f{f:04d}_{i}.png").astype(np.float32)/255)**2.2 for i in range(n)],0);cv2.imwrite(p,np.clip(I**(1/2.2)*255+rng.uniform(0,1,I.shape[:2])[...,None],0,255).astype(np.uint8))
