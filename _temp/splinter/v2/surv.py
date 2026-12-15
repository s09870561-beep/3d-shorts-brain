import sys,numpy as np,cv2; sys.path.insert(0,"D:/3d shorts/splinter/scripts/v2")
from multiprocessing import Pool
D="D:/3d shorts/splinter/render_v2"
SEG=[(1,64),(65,193),(194,701),(702,955),(956,1062),(1063,1078)]
def ld(f): return cv2.resize(cv2.imread(f"{D}/f_{f:04d}.png",0),(540,960),interpolation=cv2.INTER_AREA)
def one(f):
    cv2.setNumThreads(1)
    if any(f==b for a,b in SEG): return f,0,0
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); a,b=ld(f),ld(f+1); u=d.calc(a,b,None); r=d.calc(b,a,None); X,Y=np.meshgrid(np.arange(540,dtype=np.float32),np.arange(960,dtype=np.float32)); rb=cv2.remap(r,X+u[...,0],Y+u[...,1],1,borderMode=cv2.BORDER_REPLICATE); e=np.linalg.norm(u+rb,axis=-1); m=np.linalg.norm(u,axis=-1)
    return f,float(np.percentile(m,90)*2),float((e>1.+.25*m).mean()*100)
if __name__=="__main__":
    with Pool(8) as p: R=p.map(one,range(1,1079),chunksize=8)
    np.save("D:/3d shorts/_temp/splinter/v2/surv.npy",np.array(R))
    S=[(int(f),round(m),round(b)) for f,m,b in R if b>8 and m>4]; print(len(S)); print(S)
