# merge_sub.py : averages the moments of one frame in linear light. The small steps between two moments are filled along the (short, reliable) flow
import numpy as np,cv2,os
def flow(d,a,b):
    h,w=a.shape[:2]; g=[cv2.cvtColor(cv2.resize(x,(540,h*540//w),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(a,b)]; f=d.calc(g[0],g[1],None); r=d.calc(g[1],g[0],None); H,W=g[0].shape; X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); rb=cv2.remap(r,X+f[...,0],Y+f[...,1],1,borderMode=cv2.BORDER_REPLICATE); e=np.linalg.norm(f+rb,axis=-1); m=np.linalg.norm(f,axis=-1); ok=np.clip(1.6-e/(1.+.25*m),0,1)*np.clip(2-m/40,0,1); return cv2.resize(cv2.GaussianBlur(f*ok[...,None],(0,0),1.5),(w,h))*(w/540)
def merge(files,n=5):
    cv2.setNumThreads(2); S=[cv2.imread(x) for x in files]; assert all(s is not None for s in S),files[0]; d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); K=len(S); F=[flow(d,S[i],S[i+1]) for i in range(K-1)]; B=[-flow(d,S[i+1],S[i]) for i in range(K-1)]; h,w=S[0].shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); acc=np.zeros((h,w,3),np.float32)
    for i,s in enumerate(S):
        l=((s/255.)**2.2).astype(np.float32); v=([F[i]] if i<K-1 else [])+([B[i-1]] if i>0 else []); v=sum(v)/len(v)
        for t in ((np.arange(n)+.5)/n-.5).tolist(): acc+=cv2.remap(l,X+v[...,0]*t,Y+v[...,1]*t,1,borderMode=cv2.BORDER_REPLICATE)
    return (np.clip(acc/(n*K),0,1)**(1/2.2)*255+.5).astype(np.uint8)
def job(a):
    """merge, write, check, then drop the pieces"""
    files,out=a; cv2.imwrite(out+".tmp.png",merge(files)); assert cv2.imread(out+".tmp.png") is not None; os.replace(out+".tmp.png",out); [os.remove(x) for x in files]; return out
