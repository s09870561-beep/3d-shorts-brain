import subprocess,sys,os
import cv2,numpy as np
v,o=sys.argv[1:3]
c=cv2.VideoCapture(v);F=[]
while 1:
    r,f=c.read()
    if not r:break
    F.append(f)
print(len(F))
def sheet(ids,cols,w,name):
    t=[]
    for i in ids:
        h=int(w*16/9);im=cv2.resize(F[i-1],(w,h),interpolation=cv2.INTER_AREA)
        cv2.rectangle(im,(0,0),(70,24),(0,0,0),-1);cv2.putText(im,str(i),(4,18),0,.6,(0,255,255),2);t.append(im)
    while len(t)%cols:t.append(np.zeros_like(t[0]))
    cv2.imwrite(os.path.join(o,name),np.vstack([np.hstack(t[k:k+cols]) for k in range(0,len(t),cols)]),[1,88])
ids=list(range(1,1192,10))
for n in range(0,len(ids),20): sheet(ids[n:n+20],10,200,f"s{n//20+1}.jpg")
# metrics
g=[cv2.cvtColor(f,6) for f in F]
d=[0]+[float(np.abs(g[i].astype(int)-g[i-1]).mean()) for i in range(1,len(g))]
print("jumps",[(i+1,round(x,1)) for i,x in enumerate(d) if x>18])
print("near-duplicate frames",sum(x<.15 for x in d[1:]))
for a in range(0,1191,60):
    s=np.array([[x.mean(),(x<8).mean()*100,(x>247).mean()*100,cv2.Laplacian(x,6).var()] for x in g[a:a+60]]).mean(0)
    print(a+1,"luma %.0f crushed %.1f%% clipped %.1f%% sharp %.0f motion %.1f"%(*s,np.mean(d[a:a+60])))
sheet([1,71,101,109,125],5,400,"big1.jpg"); sheet([161,231,291,311,331],5,400,"big2.jpg")
sheet([371,441,521,586,641],5,400,"big3.jpg"); sheet([751,791,826,921,961],5,400,"big4.jpg")
sheet([1011,1041,1061,1106,1161],5,400,"big5.jpg")
sheet(list(range(101,141,2)),10,200,"t1.jpg"); sheet(list(range(194,250,3))[:20],10,200,"t2.jpg")
sheet(list(range(300,346,2))[:20],10,200,"t3.jpg"); sheet(list(range(1026,1066,2)),10,200,"t4.jpg")
sheet(list(range(1124,1184,3)),10,200,"t5.jpg"); sheet(list(range(597,677,4)),10,200,"t6.jpg")
sheet([1169,1173,1175,1177,1148],5,400,"c1.jpg"); sheet([611,615,619,623,627],5,400,"c2.jpg"); sheet([209,379,1191,1,486],5,400,"c3.jpg")
print("LOOP diff 1191->1",np.abs(g[0].astype(int)-g[-1]).mean(),"typical 1190->1191",d[-1],"1->2",d[1])
