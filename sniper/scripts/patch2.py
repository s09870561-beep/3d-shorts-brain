p="b3_anim.py"; s=open(p,encoding="utf8").read(); q="b4_gfx.py"; g=open(q,encoding="utf8").read()
def r(a,b,t="s",n=1):
    global s,g
    src=s if t=="s" else g
    assert src.count(a)==n,(src.count(a),a[:70])
    src=src.replace(a,b)
    if t=="s": s=src
    else: g=src
r('z=V((SX-2.7,.16,H+1.05))','z=V((SX-1.80,.44,H+.82))'); r('tl=V((SX+40,0,H-3.2))','tl=z+V((40,-4.2,-4.2))')
r('lp(.45,.56,t)); return p,p+ld*5','lp(.45,.49,t)); return p,p+ld*5')
r('V((SX+1.1,-1.75,H+.42))','V((SX+.45,-2.7,H+.50))',n=2); r('V((SX+.45,0,H+.27))','V((SX+.12,0,H+.30))',n=2)
r('lp(-30,-183,q)','lp(-30,-195,q)'); r('r=lp(2.2,3.3,q); k=sm(806,846,f)','r=lp(2.5,1.65,q)+.9*math.sin(math.pi*q); k=sm(806,846,f)')
r('lp(.12,1.25,sm(780,842,f))','lp(.14,.56,sm(780,842,f))+.35*math.sin(math.pi*q)'); r('far=V((SX+70,0,H-5.5))','far=p+V((40,-4.2,-3.6))')
r('V((lp(-.85,-.42,k),lp(-.42,-.16,k),lp(.20,.06,k)))','V((lp(-.95,-.46,k),lp(-.25,-.13,k),lp(.25,.11,k)))'); r('P+V((lp(.32,.16,k),0,lp(0,.0,k)))','P+V((lp(.75,.40,k),0,lp(0,.02,k)))')
r('c.bevel_factor_mapping_end="SPLINE"','c.bevel_factor_mapping_end="RESOLUTION"',"g")
i=g.index("def star(bm):"); j=g.index("for i,f0 in enumerate((189,1157)):")
g=g[:i]+'''def star(bm):
    r=random.Random(3)
    def spike(L_,R_,M):
        b0=bmesh.new(); lathe([(0,.015),(L_*.22,R_),(L_*.6,R_*.62),(L_,0)],18)(b0); b0.transform(M); m_=D.meshes.new("t"); b0.to_mesh(m_); b0.free(); bm.from_mesh(m_); D.meshes.remove(m_)
    spike(.95,.10,Matrix()); spike(.60,.17,Matrix()); spike(.34,.22,Matrix())
    for k in range(7):
        a=k*2*math.pi/7+.3; d=V((r.uniform(.3,1),math.cos(a),math.sin(a))); spike(r.uniform(.22,.42),.035,d.to_track_quat('X','Z').to_matrix().to_4x4())
'''+g[j:]
open(p,"w",encoding="utf8").write(s); open(q,"w",encoding="utf8").write(g)
