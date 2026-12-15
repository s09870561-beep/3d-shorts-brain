# plan_sub.py : which frames get true motion blur, and how many moments each
import numpy as np,json
R=np.load("D:/3d shorts/_temp/splinter/v2/surv.npy"); m=np.zeros(1080); b=np.zeros(1080); m[R[:,0].astype(int)]=R[:,1]; b[R[:,0].astype(int)]=R[:,2]
for j in(64,193,701,955,1062,1078): m[j],b[j]=m[j-1],b[j-1]
mm=np.array([np.median(m[max(1,i-2):i+3]) for i in range(1080)]); mm=np.maximum(mm,np.minimum(m,mm*1.6)); on=((mm>18)&(b>5))|(mm>60)|((b>10)&(mm>11)); on[0]=False; on[1079]=False
on[566:613]=True; on[673:680]=False
SEG=[(1,64),(65,193),(194,701),(702,955),(956,1062),(1063,1078)]
for a,c in SEG:
    i=[f for f in range(a,c+1) if on[f]]
    for x,y in zip(i,i[1:]):
        if 1<y-x<=7 and not(x<676<y): on[x:y]=True
P={}
on[520]=on[856]=False
for f in range(1,1079):
    if on[f]: K=int(np.clip(np.ceil(mm[f]*.42/13),4,11)); P[str(f)]=[K,max(4,int(np.ceil(28/K)))]
json.dump(P,open("D:/3d shorts/_temp/splinter/v2/plan.json","w"))
F=[int(x) for x in P]; g=lambda f:"C" if 194<=f<=701 else "D" if 956<=f<=1062 else "A"; T={}
for f in F: T[g(f)]=T.get(g(f),0)+P[str(f)][0]
r=[]; 
for f in F: r=r+[[f,f]] if not r or f!=r[-1][1]+1 else r[:-1]+[[r[-1][0],f]]
print(len(F),"frames",T,r); print("hours",(T["C"]*5.+T["A"]*5.+T["D"]*2.2)/3600)
