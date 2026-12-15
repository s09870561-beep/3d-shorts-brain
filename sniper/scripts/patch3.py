p="b3_anim.py"; s=open(p,encoding="utf8").read(); q="b4_gfx.py"; g=open(q,encoding="utf8").read()
def r(a,b,t="s"):
    global s,g
    src=s if t=="s" else g
    assert src.count(a)==1,(src.count(a),a[:70])
    src=src.replace(a,b)
    if t=="s": s=src
    else: g=src
r('lp(H+.24,1.6,sm(.15,1,t))','lp(H+.24,1.6,sm(.80,.996,t))')
r('V(((f-1066)*.5,0,1.32))','V(((f-1069)*.17,0,1.40))')
r('return V((2.5,3.4,1.5)),V((lp(0,.35,w),lp(.45,.4,w),1.12)),32,math.radians(2)*w','return V((1.75-.1*w,2.75,1.48)),V((lp(-.05,.12,w),.42,1.36)),46,math.radians(2)*w')
r('puffs("miss"','0 and puffs("miss"',"g")
r('dashes("G07_line",(SX+3,0,H+.1),(0,0,2.5),.07,170','dashes("G07_line",(SX+9,0,H+.1),(0,0,2.5),.045,330',"g")
open(p,"w",encoding="utf8").write(s); open(q,"w",encoding="utf8").write(g)
