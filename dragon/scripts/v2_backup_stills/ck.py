import cv2,numpy as np
for k in("WY_Body","WY_head","WY_Membres"):
    a=cv2.imread(k+"_col.png")[...,:3].astype(np.float32)/255; v=cv2.resize(a.max(-1),(2048,2048),interpolation=cv2.INTER_AREA)
    lo=cv2.GaussianBlur(v,(0,0),9); c=np.clip((lo-v-.05)/.20,0,1); blob=cv2.morphologyEx((v<.36).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(2,(19,19))).astype(np.float32); blob=cv2.GaussianBlur(cv2.dilate(blob,np.ones((15,15))),(0,0),4); c*=1-np.clip(blob*1.3,0,1)
    c=np.clip(cv2.GaussianBlur(c,(0,0),1.0)*1.25,0,1); soft=cv2.GaussianBlur(c,(0,0),7); soft=np.clip(soft*2,0,1)
    cv2.imwrite(f"D:/3d shorts/assets/dragon/tex/{k}_crack.png",(np.dstack([blob,soft,c])*255).astype(np.uint8)); print(k,v.mean(),c.mean())
    if k!="WY_Membres": cv2.imwrite(k+"_p.jpg",cv2.resize(np.hstack([cv2.resize(a,(2048,2048))*255,np.dstack([blob,soft,c])*255]),(1800,900)))
