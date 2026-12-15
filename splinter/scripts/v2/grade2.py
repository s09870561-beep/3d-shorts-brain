# grade2.py <in.png> <out.png> : same grade for stills and (later) every frame
import sys,numpy as np
from PIL import Image,ImageFilter
def grade(im):
    a=np.asarray(im.convert("RGB"),np.float32)/255; h,w=a.shape[:2]; Y,X=np.mgrid[0:h,0:w]; hi=np.clip(a-.72,0,1)/.28; b=np.asarray(Image.fromarray((np.clip(hi,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w*.016)),np.float32)/255; a=1-(1-a)*(1-.16*b)
    l=(a*[.2126,.7152,.0722]).sum(-1,keepdims=True); a=l+(a-l)*1.24; a=np.clip(a,0,1); s=a*a*(3-2*a); a=a*.60+s*.40; sh=np.clip(1-l*2.2,0,1); a=a+sh*np.array([-.004,.0,.010]); r2=((X/w-.5)/.5)**2*.5+((Y/h-.5)/.5)**2*.7; a=a*(1-.14*np.clip(r2-.3,0,2)**1.2)[...,None]; return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
if __name__=="__main__": grade(Image.open(sys.argv[1])).save(sys.argv[2])
