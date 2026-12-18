import cv2,numpy as np
c=cv2.VideoCapture('skintag/previews/SKINTAG_preview_v1_nocaps.mp4');O=[]
while 1:
    ok,i=c.read()
    if not ok: break
    O.append(i)
Z=lambda f:cv2.resize(cv2.imread('reference/hdW-XeoDzzA/frames30/f_%04d.jpg'%(f+1)),(540,960),interpolation=cv2.INTER_AREA)
def pair(P,out):
    r=[]
    for z,o in P:
        a,b=Z(z),O[o-1].copy();cv2.putText(a,'ZACK %d'%z,(8,32),0,.9,(0,0,255),2);cv2.putText(b,'OURS %d'%o,(8,32),0,.9,(255,0,0),2);r.append(np.hstack([a,b]))
    cv2.imwrite(out,np.hstack(r),[1,90])
pair([(62,4),(190,80)],'_temp/k1.jpg');pair([(275,150),(322,231)],'_temp/k2.jpg');pair([(395,372),(528,470)],'_temp/k3.jpg');pair([(590,545),(715,655)],'_temp/k4.jpg');pair([(765,715),(840,762)],'_temp/k5.jpg')
def flow(get,N):
    p=None;M=[]
    for f in range(N):
        g=cv2.cvtColor(cv2.resize(get(f),(180,320),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)[:230]
        if p is not None: fl=cv2.calcOpticalFlowFarneback(p,g,None,.5,3,15,3,5,1.2,0);m=np.hypot(fl[...,0],fl[...,1]);M.append((np.median(m)*6,np.percentile(m,90)*6))
        p=g
    return np.array(M)
mz,mo=flow(Z,966),flow(lambda f:O[f],931)
for n,m in(('zack',mz),('ours',mo)):
    q=m[:,1];print(n,'p90 motion px/frame @1080: mean %.1f median %.1f | frames nearly still (<1px) %.0f%%'%(q.mean(),np.median(q),(q<1).mean()*100));s=q<1;run=best=0;L=[]
    for i,v in enumerate(list(s)+[False]):
        if v: run+=1
        else:
            if run>=12: L.append((i-run+1,i,run))
            run=0
    print('  still runs >=12f',L)
    print('  per second p90:',[round(float(q[k:k+30].mean()),1) for k in range(0,len(q),30)])
def st(get,F):
    R=[]
    for f in F:
        i=get(f);h=cv2.cvtColor(i,cv2.COLOR_BGR2HSV);l=cv2.cvtColor(i,cv2.COLOR_BGR2GRAY).astype(float);R.append((l.mean()/255,l.std()/255,np.percentile(l,2)/255,np.percentile(l,98)/255,h[...,1].mean()/255,cv2.Laplacian(l,cv2.CV_64F).var()))
    return np.mean(R,0).round(3)
print('luma,contrast,p2,p98,sat,detail'); 
for n,g,F in(('zack arm',Z,range(0,220,8)),('ours arm',lambda f:O[f],range(0,105,5)),('zack macro',Z,range(262,330,5)),('ours macro',lambda f:O[f],range(130,255,6)),('zack cut',Z,range(365,540,8)),('ours cut',lambda f:O[f],range(285,480,8)),('zack wound',Z,range(560,725,8)),('ours wound',lambda f:O[f],range(500,670,8)),('zack freeze',Z,range(755,960,10)),('ours freeze',lambda f:O[f],range(702,768,5))): print(n,st(g,F))
