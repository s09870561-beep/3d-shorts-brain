import cv2, numpy as np, sys
P='D:/3d shorts/snowsniper/_prev/post/f%04d.png'
shots=[('S01',1,36),('S02',37,76),('S03',77,104),('S04',105,136),('S05',137,196),('S06',197,214),('S07',215,291),('S08',292,316),('S09',317,371),('S10',372,394),('S11',395,447),('S12',448,470),('S13',471,534),('S14',535,564),('S15',565,600),('S16',601,652),('S17',653,690),('S18',691,792),('S19',793,861),('S20',862,927),('S21',928,989),('S22',990,1053)]
def st(f):
    im=cv2.imread(P%f).astype(np.float32)
    b,g,r=im[...,0],im[...,1],im[...,2]
    Y=0.2126*r+0.7152*g+0.0722*b
    mx=im.max(2); mn=im.min(2); s=np.where(mx>0,(mx-mn)/np.maximum(mx,1),0)
    hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV)
    h=hsv[...,0].astype(float)*2
    sw=s>0.25
    # hue bins weighted
    bins={'red/orange 0-45':((h<45)|(h>=330))&sw,'yellow 45-70':(h>=45)&(h<70)&sw,'green 70-170':(h>=70)&(h<170)&sw,'cyan/blue 170-260':(h>=170)&(h<260)&sw,'magenta 260-330':(h>=260)&(h<330)&sw}
    wh=Y>200
    whrb=(r[wh].mean()-b[wh].mean()) if wh.sum()>50 else np.nan
    sh=Y<np.percentile(Y,20)
    shrb=r[sh].mean()-b[sh].mean()
    return dict(Y=Y.mean(),p05=np.percentile(Y,5),p95=np.percentile(Y,95),sat=s.mean(),RB=(r-b).mean(),whiteRB=whrb,white_pct=wh.mean()*100,shadowRB=shrb,clip=(Y>250).mean()*100,
      hues={k:v.mean()*100 for k,v in bins.items()})
for n,a,bb in shots:
    fs=list(range(a,bb+1,2))
    if not fs: fs=[a]
    R=[st(f) for f in fs[::max(1,len(fs)//6)]]
    m=lambda k: np.nanmean([x[k] for x in R])
    hu={k:np.mean([x['hues'][k] for x in R]) for k in R[0]['hues']}
    print(f"{n} f{a}-{bb}: Y {m('Y'):5.1f} p05 {m('p05'):5.1f} p95 {m('p95'):5.1f} sat {m('sat'):.3f} R-B {m('RB'):+5.1f} whiteRB {m('whiteRB'):+5.1f} white% {m('white_pct'):4.1f} shadowRB {m('shadowRB'):+5.1f} clip% {m('clip'):4.1f} | "+' '.join(f"{k.split()[0]}:{v:.1f}" for k,v in hu.items()))
