import cv2,glob,numpy as np,sys
P=sorted(glob.glob("_temp/bs_fix/t*.png"));T=[]
for p in P:
    i=cv2.resize(cv2.imread(p),(216,384));t=p[-12:-4].lstrip("t0");cv2.putText(i,t,(5,22),0,.6,(0,0,0),4);cv2.putText(i,t,(5,22),0,.6,(255,255,255),2);T.append(i)
while len(T)%10:T.append(T[0]*0)
cv2.imwrite("_temp/bs_fix/sheet.jpg",np.vstack([np.hstack(T[k:k+10]) for k in range(0,len(T),10)]),[1,90])
