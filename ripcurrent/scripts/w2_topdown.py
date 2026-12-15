import numpy as np,sys;from PIL import Image;import water as W
t=float(sys.argv[1]) if len(sys.argv)>1 else 3.;y,x=np.mgrid[130:-30:-.2,-45:45:.2];z,s,e,B,zb,dy=W.sea(x,y,t)
d=np.maximum(z-zb,0);pal=np.array([[222,214,190],[188,196,165],[120,178,152],[52,150,134],[14,104,104],[6,74,86]],float);xs=[0,.25,.9,1.7,3,6]
c=np.stack([np.interp(d,xs,pal[:,i]) for i in range(3)],-1)
l=W.samp("foam_lace",x/14,y/14);f=np.maximum(s,W.ss(e*.98,e*.98+.16,l)*(e<1));st=W.rip_streaks(x,y,t);l2=W.samp("foam_lace",x/17.,(y-W.RIP*t)/40);f=np.maximum(f,W.ss(.90,.99,l2)*st*.6)
gy,gx=np.gradient(z,.2);sh=np.clip(1+gy*.5-gx*.25,.5,1.5);c=c*sh[...,None];c=c*(1-f[...,None])+np.array([246,249,250])*f[...,None]*np.clip(.75+.25*sh[...,None],0,1)
land=z<zb;c[land]=[228,220,200];Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(sys.argv[2]);print(z.min(),z.max(),f.mean())
