import sys,cv2,numpy as np
src,w,rng,out,step,n=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5]),int(sys.argv[6])
def load(f):
    k=int(open(f'{src}/{w}_{f:04d}.ok').read());return (np.mean([(cv2.imread(f'{src}/{w}_{f:04d}_{j}.png').astype(np.float32)/255)**2.2 for j in range(k)],0)**(1/2.2)*255).astype(np.uint8)
a,b=map(int,rng.split('-'));I=[];prev=None;D=[]
for f in range(a,b+1):
    i=load(f);g=cv2.resize(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(135,240)).astype(float)
    if prev is not None: D.append((f,np.abs(g-prev).mean()))
    prev=g
    if (f-a)%step==0: s=cv2.resize(i,(216,384),interpolation=cv2.INTER_AREA);cv2.putText(s,str(f),(4,22),0,.7,(0,0,255),2);I.append(s)
I+=[np.zeros_like(I[0])]*(-len(I)%n);cv2.imwrite(out,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,88])
d=np.array([x[1] for x in D])
for j in range(2,len(d)-2):
    m=np.median(d[max(0,j-3):j+4])
    if d[j]>3 and d[j]>2.2*m: print('spike f%d diff %.1f local %.1f'%(D[j][0],d[j],m))
