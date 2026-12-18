import cv2,numpy as np,sys
c=cv2.VideoCapture(sys.argv[1]);G=[]
while 1:
    ok,i=c.read()
    if not ok:break
    G.append(cv2.resize(cv2.cvtColor(i,6),(135,240),interpolation=3).astype(float))
D=[np.abs(a-b).mean() for a,b in zip(G,G[1:])]
print(len(G),'loop f931>f1 %.2f, f930>f931 %.2f, f1>f2 %.2f'%(np.abs(G[-1]-G[0]).mean(),D[-1],D[0]),'f82 %.1f f217 %.1f f878 %.1f'%(D[80],D[215],D[876]))
for j in range(3,len(D)-3):
    m=np.median(D[j-3:j+4])
    if D[j]>3 and D[j]>2.2*m:print('spike f',j+2,round(D[j],1),round(m,1))
