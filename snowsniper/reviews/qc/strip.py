import cv2, numpy as np, sys
R='D:/3d shorts/snowsniper/_prev/'
def strip(fr, name, D='raw'):
    ims=[]
    for f in fr:
        im=cv2.imread(R+'%s/f%04d.png'%(D,f))
        im=cv2.resize(im,(270,480))
        cv2.putText(im,str(f),(5,25),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,255),2)
        ims.append(im)
    rows=[np.hstack(ims[i:i+8]+[np.zeros_like(ims[0])]*(8-len(ims[i:i+8]))) for i in range(0,len(ims),8)]
    cv2.imwrite('D:/3d shorts/snowsniper/reviews/qc/'+name, np.vstack(rows))
strip(range(703,735,2),'strip_s18_703-733.jpg')
strip(list(range(79,93,2))+list(range(741,757,2)),'strip_f85_f745_f751.jpg')
strip(list(range(303,319,2)),'strip_s08_303-317.jpg')
strip(list(range(135,151,2)),'strip_s05_135-149.jpg')
