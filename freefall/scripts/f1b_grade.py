"""Grade the IGN photos: teal water (mask to alpha), no 1975 bridge, near/town levels matched to the far photo, seamless blend into it."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G, uniform_filter as U, label, binary_opening, binary_fill_holes, zoom, binary_dilation
Image.MAX_IMAGE_PIXELS=None
P=r"D:\3d shorts\freefall\assets\maps"+"\\"
L=lambda n:np.asarray(Image.open(P+n).convert("RGB"),np.float32)/255
lum=lambda a:a@np.array([.3,.59,.11],np.float32)
def sat(a,s): l=lum(a)[...,None]; return l+(a-l)*s
def water(a,ext,q=2):
    b=a[::q,::q]; px=ext/b.shape[0]; l=lum(b); sd=np.sqrt(np.maximum(U(l*l,9)-U(l,9)**2,0)); r,g,bl=b[...,0],b[...,1],b[...,2]
    m=(G(r-bl,2)>.035)&(sd<.022)&(G(g-r,3)<.012)&(G(l,2)>.25)&(G(l,2)<.60); m=binary_opening(m,iterations=3); lb,n=label(m); c=np.bincount(lb.ravel()); c[0]=0
    keep=np.isin(lb,np.where(c*px*px>3.0e5*(1 if ext>5000 else .15))[0]); keep=~binary_opening(~keep,iterations=int(max(2,26/px)))|keep; keep=binary_dilation(keep,iterations=2); lb,n=label(~keep); c=np.bincount(lb.ravel()); keep|=np.isin(lb,np.where(c*px*px<(1.1e6 if ext>5000 else 6e3))[0])&(lb>0)
    return np.clip(zoom(G(keep.astype(np.float32),1.2),q,order=1),0,1)
def teal(a,w,px):
    l=lum(a); lo=G(l,220/px/2); d=np.clip((lo-.30)/.22,0,1)[...,None]           # turbid = shallower
    c=np.array([.055,.235,.315])*(1-d)+np.array([.20,.46,.47])*d; c=c*(1+(G(l,1.2)-lo)*3.2)[...,None]; return a*(1-w[...,None])+c*w[...,None]
far=np.clip(sat(L("ign_far.jpg"),.82)*np.array([1.06,.98,1.0]),0,1)
near=L("ign_near.jpg"); n=near.shape[0]; s=n/700
# bridge: polyline in 700-px sheet coordinates -> replace by pixels shifted sideways, feathered
pl=[(452,200),(470,238),(490,268),(512,300),(522,335),(530,365),(535,392)]
yy,xx=np.mgrid[0:n,0:n].astype(np.float32); bx=np.interp(yy/s,[p[1] for p in pl],[p[0] for p in pl])*s
wm=np.clip(1-(np.abs(xx-bx)-7*s)/(3*s),0,1)*((yy/s>232)&(yy/s<394)); src=(np.roll(near,int(22*s),1)+np.roll(near,-int(22*s),1))/2; near=near*(1-wm[...,None])+src*wm[...,None]
w=water(near,12000); near=teal(near,w,12000/n)
town=L("ign_town.jpg"); wt=np.clip(zoom(w[int(n/2-n/12):int(n/2+n/12),int(n/2-n/12):int(n/2+n/12)],town.shape[0]/(2*int(n/12)),order=1),0,1)
if wt.shape[0]!=town.shape[0]: wt=np.asarray(Image.fromarray((wt*255).astype(np.uint8)).resize(town.shape[:2]),np.float32)/255
town=teal(town,wt,2000/town.shape[0])
def land(a,wa):
    b=sat(np.clip(a,0,1),1.45)*np.array([1.10,1.04,.90]); b=np.clip(b,0,1)**.86; return a*wa[...,None]+b*(1-wa[...,None])
near=land(near,w); town=land(town,wt)
# feather near into far, town into near (so no square shows)
def edge(sz,f): d=np.minimum(np.arange(sz),np.arange(sz)[::-1])/sz; e=np.clip(d/f,0,1); e=e*e*(3-2*e); return np.minimum.outer(e,e)
def crop(big,eb,es,sz): k=big.shape[0]; h=int(round(k*es/eb/2)); c=big[k//2-h:k//2+h,k//2-h:k//2+h]; return np.asarray(Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).resize((sz,sz),Image.BICUBIC),np.float32)/255
e=edge(n,.16)[...,None]; near=near*e+crop(far,90000,12000,n)*(1-e)
e=edge(4096,.12)[...,None]; town=town*e+crop(near,12000,2000,4096)*(1-e)
fw=np.clip((far[...,2]-far[...,0]-.10)/.10,0,1)*np.clip((.75-lum(far))/.2,0,1); fw=G(fw,1)
for a,m,nm in ((far,fw,"far"),(near,np.maximum(w*edge(n,.16),crop(np.repeat(fw[...,None],3,2),90000,12000,n)[...,0]*(1-edge(n,.16))),"near"),(town,wt,"town")):
    Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(P+f"g_{nm}.jpg",quality=94); Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((2048,2048)).save(P+f"g_{nm}_w.png")
c=Image.new("RGB",(2100,1400))
for i,nm in enumerate(("far","near","town")): c.paste(Image.open(P+f"g_{nm}.jpg").resize((700,700)),(i*700,0)); c.paste(Image.open(P+f"g_{nm}_w.png").convert("RGB").resize((700,700)),(i*700,700))
c.save(r"D:\3d shorts\_temp\ff_grade.jpg")
