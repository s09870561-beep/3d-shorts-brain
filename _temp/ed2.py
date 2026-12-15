p='scripts/overlay_final.py'; s=open(p,encoding='utf-8').read()
for o,n in [("'--cy','.52'","'--cy','.69'"),("KEY={1:COR,2:COR,3:COR,","KEY={2:YEL,3:YEL,"),("98:COR","98:YEL"),("COR=(255,104,88)","COR=(255,116,100)"),("cx,cy,r=W/2,H*.70,","cx,cy,r=W/2,H*.545,")]:
    assert s.count(o)==1,o; s=s.replace(o,n)
open(p,'w',encoding='utf-8').write(s)
