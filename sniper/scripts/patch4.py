p="b3_anim.py"; s=open(p,encoding="utf8").read(); q="b4_gfx.py"; g=open(q,encoding="utf8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
r('V(((f-1069)*.17,0,1.40))','V(((f-1069)*.42,0,1.40))')
r('return V((1.75-.1*w,2.75,1.48)),V((lp(-.05,.12,w),.42,1.36)),46,math.radians(2)*w','return V((3.05-.12*w,.70,1.50)),V((0,lp(.44,.50,w),1.34)),38,math.radians(2.5)*w')
g=g.replace("# ============ audio + markers + render",'''# ============ scatter: visible only where seen, shadows only near the hero spots
def near(o,x,rad): return math.hypot(o.location.x-x,o.location.y)<rad
for o in D.objects:
    if not o.name.startswith("scat_"): continue
    x=o.location.x; o.visible_shadow=(near(o,0,13) or near(o,SX,11)) ; 
    if x<SX+25: vis(o,[(150,265),(746,867),(1123,1172)])
    elif x<-95: vis(o,[(130,265),(424,525),(746,867),(1123,1185)])
    else: vis(o,[(1,160),(266,360),(526,634),(868,1122),(1172,1185)])
vis(D.objects["YOU_ROOT"],[(1,160),(266,423),(526,634),(868,1122),(1172,1185)]); vis(root,[(150,265),(746,867),(1123,1170)])
# ============ audio + markers + render''') if "scatter: visible" not in g else g
open(p,"w",encoding="utf8").write(s); open(q,"w",encoding="utf8").write(g)
