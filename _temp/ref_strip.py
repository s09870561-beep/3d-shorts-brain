import sys,cv2,numpy as np
root,out,W,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
ids=[]
for a in sys.argv[5:]:
    if '-' in a: s,e=a.split('-');ids+=range(int(s),int(e)+1)
    else: ids.append(int(a))
H=W*16//9;R=-(-len(ids)//cols);S=np.zeros((H*R,W*cols,3),np.uint8)
for j,k in enumerate(ids):
    im=cv2.resize(cv2.imread(f"{root}/frames30/f_{k+1:04d}.jpg"),(W,H),interpolation=cv2.INTER_AREA)
    for c,t in(((0,0,0),3),((0,255,255),1)):cv2.putText(im,f"f{k}",(4,14),0,.45,c,t)
    S[j//cols*H:(j//cols+1)*H,j%cols*W:(j%cols+1)*W]=im
cv2.imwrite(out,S,[1,90])
