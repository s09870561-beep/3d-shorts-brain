# hero eye, 1 unit radius, at x=-400, looking towards -Y
EX=-400.; ER=empty("EYE_ROOT","05_Eye",(EX,0,0),1); from mathutils.kdtree import KDTree
bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=64,radius=1.); m=D.meshes.new("HEYE"); bm.to_mesh(m); bm.free(); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); HEYE=link(D.objects.new("HEYE",m),"05_Eye"); HEYE.parent=ER
n=NT("HERO_Eye"); g=n.tc("Object"); ex,ey,ez=n.sep(g)[0:3]; rr=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",ex,ex),n.f("MULTIPLY",ez,ez))); ang=n.f("ARCTAN2",ez,ex); front=n.f("LESS_THAN",ey,0.)
sl=n.f("ADD",.018,n.f("MULTIPLY",n.prop("pupil"),.24)); pup=n.mr(n.f("ADD",n.f("DIVIDE",n.f("ABSOLUTE",ex),sl),n.f("POWER",n.f("ABSOLUTE",n.f("DIVIDE",ez,.60)),2.6)),.86,1.04,0,1,True)
av=n.vf("NORMALIZE",n.comb(ex,ez,0.)); f1=n.noise(n.vf("ADD",n.vf("SCALE",av,sc=7.),n.comb(0.,0.,n.f("MULTIPLY",rr,1.1))),2.2,5,.65,dist=.4); f2=n.noise(n.vf("ADD",n.vf("SCALE",av,sc=20.),n.comb(0.,0.,n.f("MULTIPLY",rr,2.))),2.5,3); spot=n.noise(g,7,3)
iris=n.ramp(n.f("ADD",n.f("MULTIPLY",rr,.92),n.f("ADD",n.f("MULTIPLY",n.f("SUBTRACT",f1,.5),.75),n.f("MULTIPLY",n.f("SUBTRACT",f2,.5),.35))),[(0,(1,.74,.20)),(.30,(.95,.48,.06)),(.55,(.66,.22,.018)),(.78,(.20,.05,.008)),(1,(.015,.007,.005))]); iris=n.mix(n.f("MULTIPLY",n.mr(spot,.58,.66),.55),iris,(.16,.035,.006)); edge=n.mr(rr,.74,.86,smooth=True); c=n.mix(edge,iris,(.010,.006,.005)); c=n.mix(pup,(.0015,.0015,.002),c)
gl=n.f("MULTIPLY",n.prop("eye_glow"),n.f("ADD",n.mr(n.f("SQRT",n.f("ADD",n.f("POWER",n.f("DIVIDE",n.f("ADD",ex,.10),.30),2.),n.f("POWER",n.f("DIVIDE",n.f("ADD",ez,.30),.22),2.))),1.2,.2,smooth=True),0.)); gl=n.f("MULTIPLY",gl,n.mr(n.noise(n.vf("ADD",g,n.comb(0.,0.,n.f("MULTIPLY",n.prop("fi_t"),-.6))),6,4),.3,.65,.2,1.)); bmp=n.bump(n.f("MULTIPLY",n.f("ADD",f1,n.f("MULTIPLY",f2,.5)),pup),.5,.05)
b1=n.bsdf(col=c,rough=.35,coat=1.,coatr=.015,nrm=bmp,ec=n.mix(n.f("MINIMUM",gl,1.),c,(1,.34,.05)),es=n.f("ADD",.34,n.f("MULTIPLY",gl,3.2))); m=n.fin(b1); HEYE.data.materials.append(m)
# scales: jittered cells, denser near the rim
def scaleskin(name,pos,uvs,cells,seed,amp,quads,mat):
    """pos(u,v)->(point,normal); cells = list of (u,v,size) in the uv metric"""
    kd=KDTree(len(cells)); [kd.insert((a,b,0),i) for i,(a,b,s) in enumerate(cells)]; kd.balance(); vs=[];cr=[];gp=[]; r=random.Random(seed); rc=[r.random() for _ in cells]
    for(u,v) in uvs:
        f=kd.find_n((u,v,0),2); d1,d2=f[0][2],f[1][2]; i=f[0][1]; s=cells[i][2]; e=min(1,max(0,(d2-d1)/(s*.62))); h=(1-(1-e)**2.6); p,nr=pos(u,v); vs.append(V(p)+V(nr)*(amp*s*h*(.75+.5*rc[i])+.010*s*NZ.fractal(V((u*9,v*9,seed)),1.,2.,3))); cr.append(rc[i]); gp.append(1-min(1,max(0,(d2-d1)/(s*.20))))
    o=mesh(name,vs,quads,mat,"05_Eye"); o.parent=ER
    for nm,a in(("cell",cr),("gap",gp)): at=o.data.attributes.new(nm,"FLOAT","POINT"); at.data.foreach_set("value",np.array(a,np.float32))
    return o
n=NT("HERO_Scale"); P_=n.tc("Object"); f=n.noise(P_,26,4); t=n.noise(P_,2.2,3); c=n.ramp(n.f("ADD",n.f("MULTIPLY",n.attr("cell"),.5),n.f("ADD",n.f("MULTIPLY",t,.35),n.f("MULTIPLY",f,.2))),[(.2,(.050,.030,.021)),(.5,(.165,.098,.060)),(.8,(.36,.23,.135))]); c=n.mix(n.f("MULTIPLY",n.attr("gap"),.9),c,(.016,.009,.007)); gw=n.f("MULTIPLY",n.attr("gap"),n.prop("eye_heat")); HS=n.fin(n.bsdf(col=c,rough=n.mr(f,.3,.7,.30,.60),nrm=n.bump(f,.5,.02),coat=.15,ec=(1,.14,.012),es=n.f("MULTIPLY",gw,5.)))
rs=random.Random(11)
def relax(gen,N,size,reject=None):
    out=[]; kd=[]; 
    for _ in range(N*14):
        u,v=gen(); s=size(u,v)
        if (reject and reject(u,v)) or any((u-a)**2+(v-b)**2<(.80*(s+q)/2)**2 for a,b,q in out): continue
        out.append((u,v,s))
        if len(out)>=N: break
    return out
# surrounding skin: plane with eye socket; u=x, v=z
def skin_pos(u,v):
    d=math.sqrt((u/1.28)**2+(v/.86)**2); y=-.10-.62*exp(-((d-1.22)/.34)**2)*(1.15 if v>0 else .75)+.62*max(0,1.12-d)*1.5+.10*(abs(u)**1.6)*.5+.15*NZ.noise(V((u*.5,v*.5,4))); return (u,y,v),(0,-1,0)
G=430; ext_=3.6; uvs=[];qd=[]; cells=relax(lambda:(rs.uniform(-4,4),rs.uniform(-4.2,4.2)),1500,lambda u,v:.11+.16*ss(math.sqrt((u/1.28)**2+(v/.86)**2),1.,2.4),lambda u,v:math.sqrt((u/1.28)**2+(v/.86)**2)<.80)
gx=[(-ext_+2*ext_*i/G,-ext_*1.15+2.3*ext_*j/G) for j in range(G+1) for i in range(G+1)]; keep=[math.sqrt((u/1.28)**2+(v/.86)**2)>.86 for u,v in gx]; mp_=[-1]*len(gx)
for i,(p,k) in enumerate(zip(gx,keep)):
    if k: mp_[i]=len(uvs); uvs.append(p)
for j in range(G):
    for i in range(G):
        a=j*(G+1)+i; q=[a,a+1,a+G+2,a+G+1]
        if all(keep[k] for k in q): qd.append(tuple(mp_[k] for k in q))
SKN=scaleskin("HSKIN",skin_pos,uvs,cells,2,.42,qd,HS); print("hero skin",len(uvs),len(cells))
# lids: sphere shells turning about the x axis; u = angle across, v = angle from the seam edge backwards
HLID={}
for nm,sg in(("UP",1),("LO",-1)):
    S,T_=200,110; U,Vm=R(88),R(105); uvs=[];qd=[]; cl=relax(lambda:(rs.uniform(-1.6,1.6),rs.uniform(-.1,1.9)),620,lambda u,v:.070+.07*ss(v,0,1.2))
    def pos(u,v,sg=sg): rr_=1.045+.030*exp(-(v/.07)**2); x=rr_*sin(u); c_=cos(u); p=(x,-rr_*c_*cos(v),sg*rr_*c_*sin(v)); n_=V(p).normalized(); return p,n_
    for j in range(T_+1):
        for i in range(S+1): uvs.append((-U+2*U*i/S,Vm*j/T_))
    for j in range(T_):
        for i in range(S): a=j*(S+1)+i; f=(a,a+1,a+S+2,a+S+1); qd.append(f if sg>0 else f[::-1])
    o=scaleskin("HLID_"+nm,pos,uvs,cl,5+sg,.36,qd,HS); HLID[nm]=o; e=tube("HLIDR_"+nm,[(1.03*sin(u),-1.03*cos(u)-.02*0,sg*.012) for u in[-U+2*U*k/60 for k in range(61)]],lambda t:.034,(lambda n:n.fin(n.bsdf(col=(.055,.020,.018),rough=.12,coat=1.)))(NT("HERO_LidRim")) if nm=="UP" else D.materials["HERO_LidRim"],"05_Eye",12); e.parent=o
EK=lamp("EYE_key",(-3.,-6,4.5),420,(.86,.93,1),1.8,ER,tgt=(0,0,0)); ERI=lamp("EYE_rim",(4.,-3.,-1.),110,(1,.72,.5),1.,ER,tgt=(0,0,0)); EF=lamp("EYE_fire",(-.6,-5,-4.2),0,(1,.36,.08),1.2,ER,tgt=(0,0,0))
