import glob,cv2,numpy as np,sys,json
fs=sorted(glob.glob(sys.argv[1]+"/frames30/f_*.jpg"))
H=[];L=[];S=[];B=[]
for f in fs:
    im=cv2.imread(f);hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    h=cv2.calcHist([hsv],[0,1],None,[30,16],[0,180,0,256]);cv2.normalize(h,h);H.append(h)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);L.append(g.mean()/255);S.append(hsv[...,1].mean()/255);B.append((g<20).mean())
d=[0]+[1-cv2.compareHist(H[i-1],H[i],cv2.HISTCMP_CORREL) for i in range(1,len(H))]
d=np.array(d);thr=max(0.35,np.percentile(d,99))
cuts=[i for i in range(1,len(d)) if d[i]>thr and d[i]>2.5*np.median(d[max(0,i-8):i+8])]
print("cuts at frames:",cuts)
seg=[0]+cuts+[len(fs)];ln=np.diff(seg)/30
print("n shots",len(ln),"mean len %.2fs median %.2fs min %.2fs max %.2fs"%(ln.mean(),np.median(ln),ln.min(),ln.max()))
print("shot lengths s:",[round(x,2) for x in ln])
L=np.array(L);S=np.array(S);B=np.array(B)
print("luma mean %.2f sat %.2f near-black %.2f%%"%(L.mean(),S.mean(),B.mean()*100))
for s in range(0,len(fs),90): print(f"{s/30:5.1f}s luma {L[s:s+90].mean():.2f} sat {S[s:s+90].mean():.2f} black {B[s:s+90].mean()*100:.1f}%")
