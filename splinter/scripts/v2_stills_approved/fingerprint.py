# grows a fingerprint (whorl) with real ridge endings and forks: noise filtered again and again along an orientation field. -> assets/splinter/tex/fingerprint.png (16 bit)
import numpy as np
from scipy.fft import rfft2,irfft2
from scipy.ndimage import zoom,gaussian_filter
from PIL import Image
PX=320; W,H=int(2.6*PX),int(3.6*PX); X0,Y0=-1.3,-2.2                 # cm, pad coordinates (x across, y to the tip)
y,x=np.mgrid[0:H,0:W]; X=X0+x/PX; Y=Y0+y/PX; Zc=X+1j*Y
cores=[.02+.26j,-.03+.00j]; delt=[-.78-.72j,.80-.66j]
th=.5*(sum(np.angle(Zc-c) for c in cores)-sum(np.angle(Zc-d) for d in delt)); th=th-th[H//2,W//2]*0
# the pattern must run across the finger far below the core
ref=th[int((-1.9-Y0)*PX),W//2]; th=th-ref; th+=.10*np.sin(2.1*X+1.3*Y)
per=.047*PX; NB=36; rg=np.random.default_rng(4); im=rg.normal(0,1,(H,W)); im=gaussian_filter(im,2.)
ky=np.fft.fftfreq(H)[:,None]; kx=np.fft.rfftfreq(W)[None]
F=[]
for b in range(NB):
    t=pi_=np.pi*b/NB; nx,ny=-np.sin(t),np.cos(t); f0=1/per; s=.0115; st=.0085
    g=0
    for sg in(1,-1):
        dx,dy=kx-sg*f0*nx,ky-sg*f0*ny; g=g+np.exp(-.5*(((dx*nx+dy*ny)/s)**2+((-dx*ny+dy*nx)/st)**2))
    F.append(g)
bi=(np.mod(th,np.pi)/np.pi*NB); b0=np.floor(bi).astype(int)%NB; b1=(b0+1)%NB; fr=bi-np.floor(bi)
for it in range(14):
    f=rfft2(im); out=np.zeros_like(im)
    for b in range(NB):
        r=irfft2(f*F[b],s=im.shape); m=b0==b; out[m]+=(r*(1-fr))[m]; m=b1==b; out[m]+=(r*fr)[m]
    im=np.tanh(out/out.std()*1.1)
im=gaussian_filter(im,.8); prof=np.clip(im,-1,1); prof=np.sign(prof)*np.abs(prof)**.8
# sweat pores on the ridge tops
big=zoom(prof,2,order=3)[:2*H,:2*W]; big=np.clip(big,-1,1); hp=np.zeros_like(big); n=0
ys,xs=np.where(zoom(gaussian_filter(prof,1.),2,order=1)[:2*H,:2*W]>.80); o=rg.permutation(len(ys)); occ=np.zeros((2*H//24+2,2*W//24+2),bool)
for i in o:
    a,b=ys[i],xs[i]
    if occ[a//24,b//24]: continue
    occ[a//24,b//24]=True; hp[a,b]=1
hp=gaussian_filter(hp,2.6); hp/=hp.max(); big=big-1.0*hp; big=(big+2.)/3.2
Image.fromarray((np.clip(big,0,1)[::-1]*65535).astype(np.uint16)).save("D:/3d shorts/assets/splinter/tex/fingerprint.png"); Image.fromarray((np.clip(big,0,1)[::-1]*255).astype(np.uint8)).resize((W,H)).save("D:/3d shorts/_temp/splinter/v2/fp.png"); print(big.shape)
