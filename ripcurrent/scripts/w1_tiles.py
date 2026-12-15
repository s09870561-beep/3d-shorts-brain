"""Tileable maps for the sea: foam lace (thresholdable), fine chop height (FFT), soft noise. Output assets/ripcurrent/tex"""
import numpy as np,scipy.ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
O="D:/3d shorts/assets/ripcurrent/tex/";N=2048;rng=np.random.default_rng(7)
def fnoise(beta,n=N,lo=1,hi=1e9,seed=0):
    r=np.random.default_rng(seed);fx=np.fft.fftfreq(n)*n;k=np.hypot(*np.meshgrid(fx,fx));k[0,0]=1
    a=(k**-beta)*((k>=lo)&(k<=hi));z=np.fft.ifft2(a*np.exp(2j*np.pi*r.random((n,n)))).real;return (z-z.mean())/z.std()
def rank(z):
    s=np.argsort(z.ravel());o=np.empty(z.size,np.float32);o[s]=np.linspace(0,1,z.size);return o.reshape(z.shape)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
def worley(cells,warp,seed):
    r=np.random.default_rng(seed);p=r.random((cells*cells,2))*N;P=np.concatenate([p+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)])
    wx=fnoise(1.9,lo=2,hi=90,seed=seed+1)*warp;wy=fnoise(1.9,lo=2,hi=90,seed=seed+2)*warp
    d,_=cKDTree(P).query(np.stack([(xx+wx).ravel(),(yy+wy).ravel()],1),k=2,workers=4);return ((d[:,1]-d[:,0])/(N/cells)).reshape(N,N)
# lace: thin bright walls around holes of several sizes; value = how long that bit of foam survives
a=worley(13,26,1);b=worley(34,13,11);c=worley(90,6,21)
lace=1.0*np.exp(-a*7.5)+.75*np.exp(-b*6)+.42*np.exp(-c*5)+.22*fnoise(1.5,lo=3,hi=60,seed=5)+.07*fnoise(.8,lo=80,seed=6)
Image.fromarray((rank(lace)*65535).astype(np.uint16)).save(O+"foam_lace.png")
# whitewater: lumpy boiling mass
l=.55*(1-np.minimum(worley(26,16,31)*1.6,1))+.3*(1-np.minimum(worley(70,7,41)*1.6,1))+.2*fnoise(1.7,lo=4,hi=200,seed=8)
Image.fromarray((rank(l)*65535).astype(np.uint16)).save(O+"foam_lump.png")
# chop: wind-aligned ripples, 1024 px
n=1024;r=np.random.default_rng(3);fx=np.fft.fftfreq(n)*n;kx,ky=np.meshgrid(fx,fx);k=np.hypot(kx,ky);k[0,0]=1
cosw=(kx*.35+ky*.94)/k;S=np.exp(-(5/k)**2)*k**-4.1*(.10+cosw**2)*np.exp(-(k/75)**2)
z=np.fft.ifft2(np.sqrt(S)*k**-.35*(r.normal(size=(n,n))+1j*r.normal(size=(n,n)))).real;z=(z-z.mean())/z.std();z=z+.13*z*z
z=np.clip((z+3.2)/7.2,0,1);Image.fromarray((z*65535).astype(np.uint16)).save(O+"chop.png")
Image.fromarray((np.clip(fnoise(1.8,n=1024,lo=1,hi=120,seed=9)/7+.5,0,1)*65535).astype(np.uint16)).save(O+"soft.png")
for f in("foam_lace","foam_lump","chop","soft"):Image.fromarray((np.array(Image.open(O+f+".png")).astype(np.float32)/257).astype(np.uint8)).resize((512,512)).save(O+"_"+f+".jpg")
