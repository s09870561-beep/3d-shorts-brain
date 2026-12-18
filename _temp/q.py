import glob,cv2,sys,numpy as np
d,w,F,out,n,y0,y1=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')],sys.argv[4],int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7])
def fr(f):
    L=sorted(glob.glob('%s/%s_%04d_*.png'%(d,w,f)));a=np.mean([(cv2.imread(p)/255.)**2.2 for p in L],0)**(1/2.2)*255;i=cv2.resize(a.astype(np.uint8),(540,960))[y0:y1].copy();cv2.putText(i,str(f),(6,28),0,.9,(0,0,255),2);return i
I=[fr(f) for f in F];I+=[np.zeros_like(I[0])]*(-len(I)%n);cv2.imwrite(out,np.vstack([np.hstack(I[k:k+n]) for k in range(0,len(I),n)]),[1,90])
