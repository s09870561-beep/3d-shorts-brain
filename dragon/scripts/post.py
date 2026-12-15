# post.py <indir> <outdir> [frames]  : grade + covered joins + flashes, on the rendered PNGs
import cv2,numpy as np,sys,os,math,time
from multiprocessing import Pool
I,OUT=sys.argv[1:3]; INC="--inc" in sys.argv; os.makedirs(OUT,exist_ok=True)
def ss(x,a,b): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def fbm(h,w,seed,sx,sy,oc=5):
    r=np.random.RandomState(seed); o=np.zeros((h,w),np.float32); amp=1.;t=0
    for k in range(oc):
        n=r.rand(int(4*2**k)+3,int(3*2**k)+3).astype(np.float32); M=np.float32([[w/(3*2**k),0,-sx*w*.0-((sx*w)%(w/(3*2**k)))],[0,h/(4*2**k),-((sy*h)%(h/(4*2**k)))]]); o+=amp*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); t+=amp; amp*=.55
    return np.concatenate([o,o[::-1]],0)/t      # mirrored, so it can scroll without a seam
def scroll(n,h,s): return np.roll(n,s,0)[:h]
def grade(im,f):
    """im float RGB 0..1"""
    h,w=im.shape[:2]; R,G,B=im[...,0],im[...,1],im[...,2]
    # bright salmon (film transform of hot fire) -> golden orange; tissue and skin are darker and stay
    warm=np.clip((R-B-.27)/.20,0,1)*np.clip((R-.62)/.22,0,1); m=cv2.GaussianBlur(warm,(0,0),w/400.)[...,None]
    L=im@np.float32([.3,.59,.11]); tgt=np.stack([R,np.clip(G*.97+.055*(R-G)+.05*(L-.5),0,1),B*(1-.50*np.clip(1.25-L,0,1))],-1); im=im*(1-m)+tgt*m
    sm=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA); lum=sm.max(-1,keepdims=True); hot=sm*np.clip((lum-.78)/.22,0,1)
    gl=cv2.resize(cv2.GaussianBlur(hot,(0,0),w/90.)*.6+cv2.GaussianBlur(hot,(0,0),w/28.)*.4,(w,h)); gl*=np.float32([1.,.82,.62]); im=1-(1-np.clip(im,0,1))*(1-.26*np.clip(gl,0,1))
    L=(im@np.float32([.3,.59,.11]))[...,None]; im=L+(im-L)*1.10; im=im+(im-.42)*.07*(1-np.abs(2*L-1)); im+=np.float32([-.006,.0,.010])*(1-L)+np.float32([.008,.002,-.008])*L
    y,x=np.mgrid[0:h,0:w].astype(np.float32); d=((x/w-.5)**2*1.1+(y/h-.5)**2*.9); im*=(1-.34*d)[...,None]; return im
def fx(im,f):
    h,w=im.shape[:2]; L3=lambda c:np.float32(c)
    if f in(103,104): a=(.85,.40)[f-103]; im=1-(1-im)*(1-a*L3([1.,.86,.60]))
    if f in(365,366): a=(.80,.35)[f-365]; im=1-(1-im)*(1-a*L3([1.,.82,.52]))
    if 293<=f<=294: im=1-(1-im)*(1-(.45 if f==293 else .2)*L3([1.,.9,.7]))
    # smoke wipe over the join at 386
    k=ss(f,380,385.5)*(1-ss(f,386.5,393))
    if k>0: n=fbm(h,w,5,0,0); n=scroll(n,h,int(-(f-380)*h*.035)); a=np.clip((n-(1.-1.25*k))/.22,0,1)[...,None]; n2=fbm(h,w,9,0,0)[:h]; c=(.075+.11*n2)[...,None]*L3([1.05,1.,.97]); im=im*(1-a)+c*a
    # flap shut: everything goes dark, the closed line stays as the eyelid line
    k=ss(f,657,668)*(f<672) ; im=im*(1-.985*k)
    if 672<=f<680: im=im*(.04+.96*ss(f,671.5,679))
    if 231<=f<240: im=im*(1-.75*ss(f,231,239.5))
    if 240<=f<246: im=im*(.55+.45*ss(f,239.5,244))
    if 730<=f<736: im=im*(1-.92*ss(f,730,735.5))
    if 736<=f<744: im=im*(.10+.90*ss(f,735.5,743))
    # steam: covers the lens at the end and thins out over the first frames -> loop
    k=ss(f,1176,1183)*(1-.50*ss(f,1185,1191)) if f>1100 else(.5*(1-ss(f,0,13)) if f<13 else 0)
    if k>0: ph=(f if f<100 else f-1191)+20; n=fbm(h,w,31,0,0); n=scroll(n,h,-int(ph*h*.006)); a=np.clip((n-(.98-1.12*k))/.34,0,1)[...,None]*min(1,k*1.15); im=im*(1-a)+L3([.70,.72,.75])*(.86+.22*(n[...,None]-.5))*a
    return im
def one(f):
    p=f"{I}/f_{f:04d}.png"
    q=f"{OUT}/f_{f:04d}.png"
    if not os.path.exists(p) or (INC and time.time()-os.path.getmtime(p)<6) or (INC and os.path.exists(q) and os.path.getsize(q)>5000): return 0
    im=cv2.imread(p)[...,::-1].astype(np.float32)/255; im=fx(grade(im,f),f); g=np.random.RandomState(f).normal(0,.0085,im.shape[:2]).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),.6)*1.6; L=im.mean(-1); im=im+(g*(1-.6*np.abs(2*L-1)))[...,None]
    cv2.imwrite(f"{OUT}/f_{f:04d}.png",(np.clip(im,0,1)*255+.5).astype(np.uint8)[...,::-1]); return 1
if __name__=="__main__":
    F=[int(x[2:6]) for x in sorted(os.listdir(I)) if x.startswith("f_")]
    if INC: F=[f for f in F if not os.path.exists(f"{OUT}/f_{f:04d}.png")]
    with Pool(4 if INC else 6) as p: print("post",sum(p.map(one,F,8)))
