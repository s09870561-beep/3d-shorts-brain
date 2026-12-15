# mblur.py : motion blur from the picture itself. Optical flow to the next and previous frame, then an average along the path (180 degree shutter). What the camera follows stays sharp.
import numpy as np, cv2
SEG=[(1,64),(65,193),(194,701),(702,955),(956,1062),(1063,1078)]            # flow never crosses a join
_dis=None
def flow(a,b):
    """flow a->b in full-size pixels, with a mask that drops where the two directions disagree"""
    global _dis
    if _dis is None: _dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    h,w=a.shape[:2]; s=540/w; g=[cv2.cvtColor(cv2.resize(x,(540,round(h*s)),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY) for x in(a,b)]; f=_dis.calc(g[0],g[1],None); r=_dis.calc(g[1],g[0],None); H,W=g[0].shape; X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); rb=cv2.remap(r,X+f[...,0],Y+f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); e=np.linalg.norm(f+rb,axis=-1); m=np.linalg.norm(f,axis=-1); ok=np.clip(1.6-e/(1.+.25*m),0,1); f=f*ok[...,None]; f=cv2.GaussianBlur(f,(0,0),2.2); return cv2.resize(f,(w,h),interpolation=cv2.INTER_LINEAR)/s
def blur(f,ld,shutter=.5,mx=90,n=16):
    """ld(f) -> uint8 rgb array"""
    a,b=next((a,b) for a,b in SEG if a<=f<=b); im=ld(f); fl=[]
    if f<b: fl.append(flow(im,ld(f+1)))
    if f>a: fl.append(-flow(im,ld(f-1)))
    v=sum(fl)/len(fl)*shutter; m=np.linalg.norm(v,axis=-1,keepdims=True); p98=float(np.percentile(m,98))
    if p98<1.2: return im,p98
    v=v*np.minimum(1,mx/np.maximum(m,1e-3)); h,w=im.shape[:2]; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); acc=np.zeros(im.shape,np.float32); src=(im.astype(np.float32)/255)**2.2
    n=int(np.clip(p98/2.2,6,28))
    for t in(np.arange(n)+.5)/n-.5: acc+=cv2.remap(src,(X+v[...,0]*t).astype(np.float32),(Y+v[...,1]*t).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return (np.clip(acc/n,0,1)**(1/2.2)*255+.5).astype(np.uint8),p98
