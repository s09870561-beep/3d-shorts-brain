"""Count hard cuts in a reel master: colour-histogram jumps between consecutive frames.
usage: python cut_count.py video.mp4 [video2 ...]"""
import sys, cv2, numpy as np
for path in sys.argv[1:]:
    cap=cv2.VideoCapture(path); fps=cap.get(cv2.CAP_PROP_FPS) or 30
    H=[]
    while True:
        ok,im=cap.read()
        if not ok: break
        im=cv2.resize(im,(135,240)); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
        h=cv2.calcHist([hsv],[0,1],None,[30,16],[0,180,0,256]); cv2.normalize(h,h); H.append(h)
    d=np.array([0]+[1-cv2.compareHist(H[i-1],H[i],cv2.HISTCMP_CORREL) for i in range(1,len(H))])
    raw=[i for i in range(1,len(d)) if d[i]>0.35 and d[i]>3*np.median(d[max(0,i-8):i+8])+0.05]
    cuts=[]
    for i in raw:                      # a flash or whip gives a run of jumps: count it once
        if not cuts or i-cuts[-1]>int(0.3*fps): cuts.append(i)
    n=len(H)/fps; seg=np.diff([0]+cuts+[len(H)])/fps
    first=[round(c/fps,1) for c in cuts[:6]]
    print(f"{path.split('/')[0]:10s} {n:5.1f}s cuts={len(cuts):2d} ({len(cuts)/n*10:.1f}/10s) median shot {np.median(seg):.1f}s first cuts at {first}")
