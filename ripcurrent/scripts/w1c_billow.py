import numpy as np;from scipy.spatial import cKDTree;import scipy.ndimage as nd;from PIL import Image
O="D:/3d shorts/assets/ripcurrent/tex/";N=1024;yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
def dome(c,seed,r=.95):
    g=np.random.default_rng(seed);p=g.random((c*c,2))*N;h=g.random(c*c)*.5+.5;P=np.concatenate([p+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]);H=np.tile(h,9)
    d,i=cKDTree(P).query(np.stack([xx.ravel(),yy.ravel()],1),k=5,workers=4);q=np.sqrt(np.maximum(0,1-(d/(r*N/c))**2))*H[i];return q.max(1).reshape(N,N)
z=.55*dome(9,1)+.28*dome(21,2)+.13*dome(48,3)+.06*dome(110,4);z=nd.gaussian_filter(z,1.2,mode="wrap");z=(z-z.min())/(z.max()-z.min())
Image.fromarray((z*65535).astype(np.uint16)).save(O+"billow.png");print(z.mean(),z.std())
