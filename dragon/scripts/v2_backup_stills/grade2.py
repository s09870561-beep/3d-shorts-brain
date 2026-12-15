# grade2.py <in> <out.png> : soft glow, warm/cool split, light vignette, fine grain
import cv2,sys,numpy as np
im=cv2.imread(sys.argv[1])[...,:3][...,::-1].astype(np.float32)/255; h,w=im.shape[:2]
hot=im*np.clip((im.max(-1,keepdims=True)-.72)/.28,0,1)*np.clip((im[...,:1]-im[...,2:])*2.2+.15,0,1); gl=.6*cv2.GaussianBlur(hot,(0,0),w/110)+.5*cv2.GaussianBlur(hot,(0,0),w/30); im=1-(1-im)*(1-np.clip(.42*gl*np.float32([1,.80,.55]),0,1))
L=(im@np.float32([.3,.59,.11]))[...,None]; im=L+(im-L)*1.12; im+=(im-.40)*.10*(1-np.abs(2*L-1)); im+=np.float32([-.006,.0,.012])*(1-L)+np.float32([.010,.003,-.010])*L
y,x=np.mgrid[0:h,0:w].astype(np.float32); im*=(1-.42*((x/w-.5)**2*1.1+(y/h-.5)**2*.9))[...,None]
bl=cv2.GaussianBlur(im,(0,0),1.1); im=im+(im-bl)*.35; g=np.random.RandomState(1).normal(0,.007,(h,w)).astype(np.float32); im+=cv2.GaussianBlur(g,(0,0),.6)[...,None]*1.5
im=np.clip(im,0,1); cv2.imwrite(sys.argv[2],(im*255+.5).astype(np.uint8)[...,::-1]); g=im@np.float32([.3,.59,.11])*255; print(sys.argv[2],"luma %.0f crushed %.1f%% clipped %.1f%%"%(g.mean(),(g<8).mean()*100,(g>250).mean()*100))
