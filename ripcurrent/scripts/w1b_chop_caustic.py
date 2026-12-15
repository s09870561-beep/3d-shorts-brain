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
# chop: wind-aligned ripples, 1024 px
n=1024;r=np.random.default_rng(3);fx=np.fft.fftfreq(n)*n;kx,ky=np.meshgrid(fx,fx);k=np.hypot(kx,ky);k[0,0]=1
cosw=(kx*.35+ky*.94)/k;S=np.exp(-(5/k)**2)*k**-4.1*(.10+cosw**2)*np.exp(-(k/75)**2)
z=np.fft.ifft2(np.sqrt(S)*k**-.35*(r.normal(size=(n,n))+1j*r.normal(size=(n,n)))).real;z=(z-z.mean())/z.std();z=z+.13*z*z
z=np.clip((z+3.2)/7.2,0,1);Image.fromarray((z*65535).astype(np.uint16)).save(O+"chop.png")

# caustics: light focused by smooth ripples (ray histogram)
m=1024;r=np.random.default_rng(12);kx,ky=np.meshgrid(np.fft.fftfreq(m)*m,np.fft.fftfreq(m)*m);k=np.hypot(kx,ky);k[0,0]=1
P=np.sqrt(np.exp(-(7/k)**2)*k**-4.3*np.exp(-(k/34)**2))*np.exp(2j*np.pi*r.random((m,m)));gx=np.fft.ifft2(1j*kx*P).real;gy=np.fft.ifft2(1j*ky*P).real;g=max(gx.std(),gy.std());q=4;M=m*q
yy,xx=np.mgrid[0:M,0:M]/q;f=lambda a:nd.zoom(np.pad(a,2,mode="wrap"),q,order=1)[2*q:2*q+M,2*q:2*q+M]/g
X=(xx+f(gx)*17)%m;Y=(yy+f(gy)*17)%m;H,_,_=np.histogram2d(Y.ravel(),X.ravel(),bins=m,range=[[0,m],[0,m]]);H=nd.gaussian_filter(H/q/q,.8,mode="wrap")
print("caustic",H.min(),H.max());Image.fromarray((np.clip(H/5,0,1)*65535).astype(np.uint16)).save(O+"caustic.png");Image.fromarray((np.clip(H/5,0,1)*255).astype(np.uint8)).save("../previews/water/_caustic.png")
