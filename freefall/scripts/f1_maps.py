"""Ground maps for the fall: Saint-Nazaire style estuary, harbour, winter farmland. x=east, y=north, metres, station at (0,0).
Colour is sRGB; alpha = water mask. Near map 12 km (2.9 m/px), far map 96 km (23 m/px). Also the cloud map."""
import numpy as np, sys
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from PIL import Image
OUT=r"D:\3d shorts\freefall\assets\maps"+"\\"
rng=np.random.default_rng(1943)
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
TAB=rng.random((512,512)).astype(np.float32)
def vn(x,y,s,o=0):
    x=x/s+37.7*o+200; y=y/s+91.3*o+200; i=np.floor(x).astype(np.int32); j=np.floor(y).astype(np.int32); u=x-i; v=y-j; u=u*u*(3-2*u); v=v*v*(3-2*v)
    g=lambda a,b:TAB[a&511,b&511]
    return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
def fbm(x,y,s,n=5,o=0): return sum(vn(x,y,s/2**k,o+k)*.5**k for k in range(n))/(2-.5**(n-1))-.5
def land(x,y):
    """signed distance-like field, >0 on land"""
    w=fbm(x,y,2600,6,3)*1500; fine=fbm(x,y,300,4,9)*130
    north=y+760+.10*np.maximum(x,0)*0-np.where(x<-900,(-900-x)*.34,0)+w*sst(1000,3800,np.hypot(x,y))+fine*sst(700,1500,np.hypot(x,y)*1.)
    south=-(y+3350+np.where(x<1500,(1500-x)*.9,0)-np.maximum(x-3000,0)*.05)+w*.8+fine
    return np.maximum(north,south)
BAS=[(430,-640,200,560,0),(560,330,190,1050,0),(250,-700,60,260,0)]   # harbour basins x0,y0,w,h
def basin(x,y):
    d=np.full(x.shape,-1e9,np.float32)
    for a,b,w,h,_ in BAS: d=np.maximum(d,np.minimum.reduce([x-a,a+w-x,y-b,b+h-y]))
    d=np.maximum(d,np.minimum.reduce([x-480,560-x,y+900,-600-y]))      # channel to the river
    return d
def town(x,y):
    r=np.hypot((x+250)/1.35,(y-350))+fbm(x,y,700,4,21)*1100
    return 1-sst(900,1750,r)
P=[(np.array([.30,.36,.15])),(np.array([.38,.42,.18])),(np.array([.42,.36,.22])),(np.array([.50,.43,.28])),(np.array([.26,.33,.16])),(np.array([.35,.27,.19])),(np.array([.46,.48,.25]))]
def make(size,ext,name):
    a=(np.arange(size)+.5)/size*ext-ext/2; img=np.zeros((size,size,4),np.uint8); px=ext/size
    cell=170; n=int(54000/cell)
    gi,gj=np.meshgrid(np.arange(-n,n),np.arange(-n,n)); pts=np.stack([gi.ravel(),gj.ravel()],1)*cell+rng2.random((4*n*n,2))*cell*.95
    if ext>20000: pts=pts[np.random.default_rng(5).random(len(pts))<1]
    tree=cKDTree(pts); pid=np.random.default_rng(7).random(len(pts)); pal=np.array(P)
    for r0 in range(0,size,256):
        yy=-a[r0:r0+256]; X,Y=np.meshgrid(a,yy); X=X.astype(np.float32); Y=Y.astype(np.float32)
        th=fbm(X,Y,6000,2,41)*2.2; wx=X*np.cos(.35)+Y*np.sin(.35)+fbm(X,Y,900,3,40)*260; wy=-X*np.sin(.35)+Y*np.cos(.35)+fbm(X,Y,900,3,44)*260
        d,i=tree.query(np.stack([wx.ravel()/1.0,wy.ravel()*1.25],1),k=2,p=np.inf,workers=-1); d=d.reshape(X.shape+(2,)); i=i[:,0].reshape(X.shape)
        q=pid[i%len(pid)]; c=pal[(q*len(P)).astype(int)]*(.85+.3*(q*97%1))[...,None]; c=c*.72+np.array([.38,.40,.20])*.28
        ang=q*6.28; rows=np.sin((X*np.cos(ang)+Y*np.sin(ang))/4.5)*.035*(px<5); c=c*(1+rows)[...,None]
        hedge=1-sst(3+px*.4,7+px*1.2,d[...,1]-d[...,0]); c=c*(1-hedge*.45)[...,None]+np.array([.13,.18,.09])*(hedge*.45)[...,None]
        wood=sst(.10,.16,fbm(X,Y,1500,5,60)); tex=(.75+.6*vn(X,Y,9+px,3))[...,None]; c=c*(1-wood)[...,None]+np.array([.13,.19,.09])*tex*wood[...,None]
        road=np.abs(fbm(X,Y,3300,3,70)); rd=1-sst(.0012,.0032+px*2e-5,road); c=c*(1-rd*.8)[...,None]+np.array([.60,.56,.48])*(rd*.8)[...,None]
        # villages
        v=sst(.27,.33,vn(X,Y,1300,81)-.62+fbm(X,Y,160,3,83)*.35); c=c*(1-v*.75)[...,None]+(np.array([.52,.42,.34])*(.6+.8*vn(X,Y,16+px,5))[...,None])*(v*.75)[...,None]
        t=town(X,Y); ca,sa=np.cos(.21),np.sin(.21); u=X*ca+Y*sa; w_=-X*sa+Y*ca; rr=TAB[np.floor(u/13).astype(int)&511,np.floor(w_/11).astype(int)&511]; g=np.where((rr<.48)[...,None],np.array([.60,.35,.24]),np.where((rr<.8)[...,None],np.array([.34,.35,.38]),np.array([.58,.53,.45])))*(.72+.5*((rr*57)%1))[...,None]; yard=(np.minimum(np.abs((u/92+.5)%1-.5)*92/46,np.abs((w_/64+.5)%1-.5)*64/32)<.28)&(rr>.3); g=np.where(yard[...,None],np.array([.27,.31,.17]),g); c=c*(1-t)[...,None]+g*t[...,None]
        # streets: the house mesh uses the same 92 x 64 m grid, rotated 12 deg
        st=np.minimum(np.abs((u/92)%1-.5)*92,np.abs((w_/64)%1-.5)*64); sm=(1-sst(4,6+px,st))*t; c=c*(1-sm*.85)[...,None]+np.array([.36,.35,.34])*(sm*.85)[...,None]
        # rail fan through the station (east-west)
        rail=(1-sst(16,26,np.abs(Y+X*.0)))*(np.abs(X)<2600); c=c*(1-rail*.85)[...,None]+(np.array([.33,.29,.26])*(.85+.3*(np.abs((Y/4.6)%1-.5)<.16))[...,None])*(rail*.85)[...,None]
        b=basin(X,Y); quay=sst(-75,-60,b)*(1-sst(-2,2,b)); c=c*(1-quay)[...,None]+np.array([.60,.57,.52])*(.85+.25*vn(X,Y,20,7))[...,None]*quay[...,None]
        L=land(X,Y); L=np.where((np.abs(X-520)<900)&(Y<-600)&(Y>-1100),np.minimum(L,(Y+760)),L)
        sea=sst(-6-px*.5,6+px*.5,-L); bs=sst(-2-px*.4,2+px*.4,b); L2=np.where(b>0,-60,L)
        beach=sst(2,12,L+0)*(1-sst(38,62,L+fbm(X,Y,200,3,31)*60)); beach=beach*(1-sst(-260,-120,b)); c=c*(1-beach*.9)[...,None]+np.array([.80,.71,.53])*(beach*.9)[...,None]
        dep=np.clip(-L2,0,4000); sh=np.exp(-dep/230)[...,None]; mu=np.exp(-dep/900)[...,None]
        wc=np.array([.045,.20,.29])*(1-mu)+np.array([.13,.36,.38])*mu; wc=wc*(1-sh)+np.array([.42,.53,.43])*sh; wc=wc*(1+.22*fbm(X,Y,1800,5,90))[...,None]
        wc=np.where((b>-3)[...,None],np.array([.09,.27,.31])*(.92+.2*vn(X,Y,60,8))[...,None],wc)
        foam=(1-sst(0,9+px*.5,np.abs(L+7+fbm(X,Y,90,3,95)*22)))*(1-bs)*(b<-150); wm=np.maximum(sea,bs); c=c*(1-wm)[...,None]+wc*wm[...,None]; c=c*(1-foam*.7)[...,None]+.86*(foam*.7)[...,None]
        c=c*(.93+.14*vn(X,Y,4+px*1.3,2))[...,None]*(1+.22*fbm(X,Y,5200,4,12))[...,None]
        for x0,bend in ((455,-1),(590,1)):
            sv=np.clip(-(Y+740)/420,0,1); xc=x0+bend*(60*np.sin(sv*3.14)+18); jt=(1-sst(5+px*.3,8+px*.7,np.abs(X-xc)))*((Y<-740)&(Y>-1160)); c=c*(1-jt)[...,None]+np.array([.66,.63,.57])*jt[...,None]; wm=wm*(1-jt)
        img[r0:r0+256,:,:3]=np.clip(c,0,1)*255; img[r0:r0+256,:,3]=np.clip(wm,0,1)*255
    Image.fromarray(img).save(OUT+name,compress_level=4); Image.fromarray(img[...,:3]).resize((1000,1000),Image.LANCZOS).save(OUT+"chk_"+name[:-4]+".jpg")
def clouds(size,ext,name):
    # tileable fbm through a periodic spectrum: R = density, G = softly lit top (sun from south-west)
    f=np.fft.fftfreq(size)*size; k=np.hypot(*np.meshgrid(f,f)); k[0,0]=1
    r=np.random.default_rng(11); h=np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(size,size)))*k**-1.75*np.exp(-(3.5/k)**2))); h/=h.std()
    d=np.clip((h-.62)/2.1,0,1)**.7; hs=gaussian_filter(d,2.2,mode='wrap'); gx=hs-np.roll(hs,7,1); gy=hs-np.roll(hs,-7,0); lit=np.clip(.62+2.6*(gx*.7+gy*.5),0,1)
    Image.fromarray((np.stack([d,lit,gaussian_filter(d,14,mode='wrap')],-1)*255).astype(np.uint8)).save(OUT+name,compress_level=4); Image.fromarray((d*lit*255).astype(np.uint8)).resize((700,700)).save(OUT+"chk_cloud.jpg")
if __name__=="__main__":
    q=sys.argv[1] if len(sys.argv)>1 else "full"
    rng2=np.random.default_rng(3); make(1024 if q=="t" else 4096,12000,"near.png")
    rng2=np.random.default_rng(3); make(1024 if q=="t" else 4096,96000,"far.png"); clouds(2048,30000,"clouds.png")
