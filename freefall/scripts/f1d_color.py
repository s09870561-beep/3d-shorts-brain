"""Colour the 1950-65 IGN survey and use it for the near and town maps (modern photo only supplies broad hue and fills the missing corner)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G
P=r"D:\3d shorts\freefall\assets\maps"+"\\"; L=lambda n,m="RGB":np.asarray(Image.open(P+n).convert(m),np.float32)/255
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
lum=lambda a:a@np.array([.3,.59,.11],np.float32)
def ramp(l,st):
    x=[s[0] for s in st]; return np.stack([np.interp(l,x,[s[1][i] for s in st]) for i in range(3)],-1).astype(np.float32)
LAND=[(0,(.045,.065,.045)),(.22,(.13,.17,.085)),(.42,(.27,.33,.15)),(.58,(.42,.43,.23)),(.74,(.62,.55,.36)),(1,(.86,.80,.66))]
TOWN=[(0,(.07,.085,.07)),(.22,(.16,.19,.12)),(.40,(.36,.30,.22)),(.55,(.54,.40,.30)),(.72,(.66,.59,.50)),(1,(.82,.79,.73))]
def poly(sz,pts,bl): im=Image.new("L",(900,900)); ImageDraw.Draw(im).polygon(pts,fill=255); return G(np.asarray(im.resize((sz,sz),Image.BILINEAR),np.float32)/255,bl)
def norm(l,lo=1.,hi=99.):
    m=l>.02; a,b=np.percentile(l[m],[lo,hi]); x=np.clip((l-a)/(b-a),0,1); b1=G(x,60); return np.clip(.5+(x-b1)*1.45+(b1-.5)*.75,0,1)
def teal(l,w,c,sig):
    lo=G(l,sig); d=np.clip((lo-.42)/.25,0,1)[...,None]; t=np.array([.05,.215,.295])*(1-d)+np.array([.145,.39,.42])*d; return c*(1-w[...,None])+np.clip(t*(1+(G(l,1)-lo)*1.1)[...,None],0,1)*w[...,None]
def edge(sz,f): d=np.minimum(np.arange(sz),np.arange(sz)[::-1])/sz; e=sst(0,f,d); return np.minimum.outer(e,e)
def crop(big,eb,es,sz): k=big.shape[0]; h=k*es/eb/2; im=Image.fromarray((np.clip(big,0,1)*255).astype(np.uint8)); return np.asarray(im.resize((sz,sz),Image.BICUBIC,box=(k/2-h,k/2-h,k/2+h,k/2+h)),np.float32)/255
mod,modT,far=L("m_near.jpg"),L("m_town.jpg"),L("g_far.jpg"); n=4096; W0=np.asarray(Image.open(P+"m_near_w.png").resize((n,n)),np.float32)/255
h=L("h50_near.jpg","L"); miss=G((G(h,3)<.03).astype(np.float32),10); miss=sst(.02,.6,miss); l=norm(np.where(h<.02,.5,h))
w=np.maximum(W0,poly(n,[(518,352),(575,314),(600,288),(650,262),(712,287),(780,258),(900,212),(900,245),(495,458)],4)); w=np.maximum(w,.80*poly(n,[(582,276),(612,250),(650,232),(700,215),(760,200),(850,182),(878,192),(876,214),(800,240),(770,253),(712,283),(650,262),(612,288)],8))
urb=sst(.15,.55,poly(n,[(300,330),(440,290),(500,235),(575,240),(590,300),(520,345),(490,490),(440,500),(340,560),(270,500)],40))[...,None]
l=.5+(l-.5)*.86; c=ramp(l,LAND)*(1-urb)+ramp(l,TOWN)*urb; hue=G(mod,(14,14,0)); hue=hue/(lum(hue)[...,None]+1e-3); c=c*(.72+.28*hue); c=lum(c)[...,None]*(1-.74)+c*.74; c*=np.array([.98,1.,1.04]); c=teal(l,w,c,30)
# the missing corner is open sea: one even water tone over the whole bay mouth, so no photo edge shows
sea=sst(.3,.7,poly(n,[(95,770),(225,655),(345,612),(440,540),(500,520),(630,560),(628,660),(560,745),(575,800),(640,905),(-10,905),(-10,790)],7)); q=1-sst(0,.5,G(miss,60)); det=(G(l,1.5)-G(l,40))*q; sc_=np.array([.07,.25,.32])*(1+.8*det)[...,None]; sh=(sst(.1,.95,G(sea,130))*np.maximum(w,sst(.55,1.,sea)))[...,None]; sh=np.maximum(sh,(sst(.02,.5,G(miss,50))*sst(.55,1.,sea))[...,None]); c=c*(1-sh)+sc_*sh; w=np.maximum(w,sea)
e=edge(n,.15)[...,None]; near=c*e+crop(far,90000,12000,n)*(1-e)
ht=L("h50_town.jpg","L"); lt=.5+(norm(ht)-.5)*.82; wt=np.clip(np.asarray(Image.open(P+"m_town_w.png").resize((n,n)),np.float32)/255,0,1); wt=np.maximum(wt,crop(np.repeat(w[...,None],3,2),12000,2000,n)[...,0]); wt=G(wt,2)
smooth=sst(.05,.028,np.sqrt(np.maximum(G(lt*lt,5)-G(lt,5)**2,0)))      # keep quays and jetties crisp inside the soft mask
wt=sst(.25,.75,wt*(.55+.6*smooth)); veg=sst(.10,.0,G(lt,9)-.30)[...,None]*.55; ct=ramp(lt,TOWN)*(1-veg)+ramp(lt,LAND)*veg; ct=teal(lt,wt,ct,60)
dark=sst(.34,.20,G(lt,14))*smooth; ct=ct*(1-dark[...,None]*.8)+np.array([.05,.15,.18])*(dark[...,None]*.8)
e=edge(n,.10)[...,None]; town=ct*e+crop(near,12000,2000,n)*(1-e); wt=wt*e[...,0]+crop(np.repeat(w[...,None],3,2),12000,2000,n)[...,0]*(1-e[...,0]); dark=dark*e[...,0]
for a,m,nm in((near,w*edge(n,.02)+W0*(1-edge(n,.02)),"near"),(town,np.maximum(wt,dark),"town")):
    Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(P+f"g_{nm}.jpg",quality=94); Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).resize((2048,2048)).save(P+f"g_{nm}_w.png")
s=Image.new("RGB",(1800,900)); [s.paste(Image.open(P+f"g_{k}.jpg").resize((900,900),Image.LANCZOS),(i*900,0)) for i,k in enumerate(("near","town"))]; s.save(r"D:\3d shorts\_temp\h.jpg")
