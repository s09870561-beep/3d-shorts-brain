"""python blister/scripts/merge.py RENDERROOT OUTDIR A B     (RENDERROOT holds foot/ and macro/)
blur samples -> one PNG per frame, averaged in linear light, and the two worlds dissolved into each other at the two joins. 8 bit out with a little dither against banding."""
import sys,os,cv2,numpy as np
s,o,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);os.makedirs(o,exist_ok=True);rng=np.random.default_rng(7);sm=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
J1,J2=(256,262),(631,637)                                   # foot -> section, section -> foot
def parts(f):
    m=sm((f-J1[0])/(J1[1]-J1[0]))*(1-sm((f-J2[0])/(J2[1]-J2[0])));return [(k,w) for k,w in(("foot",1-m),("macro",m)) if w>1e-4]
def load(k,f):
    p=f"{s}/{k}/f{f:04d}"
    if os.path.exists(p+".ok"): return np.mean([(cv2.imread(f"{p}_{i}.png").astype(np.float32)/255)**2.2 for i in range(int(open(p+".ok").read()))],0),p+".ok"
    if os.path.exists(p+".png"): return (cv2.imread(p+".png").astype(np.float32)/255)**2.2,p+".png"
    return None,None
miss=[]
if __name__=="__main__":
    for f in range(a,b+1):
        L=[(load(k,f),w) for k,w in parts(f)];q=f"{o}/f{f:04d}.png"
        if any(x[0] is None for x,_ in L): miss.append(f);continue
        if os.path.exists(q) and all(os.path.getmtime(q)>os.path.getmtime(x[1]) for x,_ in L): continue
        I=sum(x[0]*w for x,w in L);cv2.imwrite(q,np.clip(I**(1/2.2)*255+rng.uniform(0,1,I.shape[:2])[...,None],0,255).astype(np.uint8))
    print("MERGED",a,b,"missing",miss[:20],len(miss))
