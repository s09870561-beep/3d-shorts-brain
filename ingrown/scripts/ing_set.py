"""Giant-skin world for the ingrown hair reel. Reuses the material helpers of skintag/scripts/macro_set.py + animlib.py.
1 unit = about 1 mm of skin, hair drawn about 2x too thick on purpose. Section plane y=0, camera on -y. No keyframes: pose(frame) sets everything."""
import bpy,math,random,numpy as np
from mathutils import Vector,noise,kdtree
HERE=r"D:\3d shorts\ingrown\scripts"
R=r"D:\3d shorts\skintag\scripts"
mx={"__name__":"macro"};exec(compile(open(R+r"\macro_set.py",encoding="utf8").read(),"macro_set.py","exec"),mx)
al={"__name__":"animlib"};exec(compile(open(R+r"\animlib.py",encoding="utf8").read(),"animlib.py","exec"),al)
N,ramp,mixc,bump,obc,at,lin,mat,obj,grid,attr,coll,nz=[mx[k] for k in "N ramp mixc bump obc at lin mat obj grid attr coll nz".split()]
curve,ss,ease_in,ease_out,rig,project,co,setco,setattr_f,vis,math_=[al[k] for k in "curve ss ease_in ease_out rig project co setco setattr_f vis math_".split()]
SC=bpy.context.scene;D=bpy.data;G={};LOOK="candy"
smooth=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
# ---------- hero hair path (x,z): root in the fat, out of the follicle, over, and back into the skin ----------
HP=np.array([(-.80,-1.95),(-.72,-1.45),(-.61,-.85),(-.50,-.30),(-.42,.05),(-.30,.50),(-.04,.90),(.34,.98),(.66,.66),(.80,.16),(.80,-.28),(.66,-.64),(.40,-.80),(.16,-.70)])
def spline(P,n):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.linspace(0,d[-1],n);h=np.diff(d);m=np.zeros_like(P);s=np.diff(P,axis=0)/h[:,None]
    m[1:-1]=(s[:-1]*h[1:,None]+s[1:]*h[:-1,None])/(h[1:]+h[:-1])[:,None];m[0],m[-1]=s[0],s[-1]
    i=np.clip(np.searchsorted(d,t)-1,0,len(h)-1);u=((t-d[i])/h[i])[:,None];H=h[i][:,None]
    return (2*u**3-3*u*u+1)*P[i]+(u**3-2*u*u+u)*H*m[i]+(-2*u**3+3*u*u)*P[i+1]+(u**3-u*u)*H*m[i+1]
PATH=spline(HP,900);ARC=np.r_[0,np.cumsum(np.hypot(*np.diff(PATH,axis=0).T))];LTOT=ARC[-1]
def s_at(x=None,z=None,after=0.):
    """arc length where the path first crosses height z after arc length `after`"""
    k=np.where(ARC>=after)[0];q=PATH[k,1]-z;c=np.where(np.diff(np.sign(q))!=0)[0][0];return ARC[k[c]]
S_OUT=s_at(z=0.);S_IN=s_at(z=0.,after=S_OUT+.5)
TIPX=float(np.interp(S_IN,ARC,PATH[:,0]));OUTX=float(np.interp(S_OUT,ARC,PATH[:,0]));HR=.085;YH=-.075
# ---------- time curves ----------
hairlen=curve({1:(S_OUT+.10,),164:(S_OUT+.16,),186:(S_OUT+.75,),210:(S_IN-.34,),219:(S_IN-.26,),222:(S_IN-.30,),225:(S_IN+.17,),228:(S_IN+.40,),258:(S_IN+.62,),300:(LTOT-.22,),338:(LTOT,),925:(LTOT,)})
dent=lambda f:.20*ss(220.5,225.6,f)*(1-.82*ss(225.8,231,f))
opening=lambda f:ss(241,266,f)
swell=curve({1:(0.,),240:(0.,),262:(.06,),345:(.10,),349:(.12,),362:(.78,),367:(.74,),400:(.76,),412:(1.,),418:(.97,),925:(.97,)})
red=curve({1:(0.,),226:(0.,),262:(.30,),345:(.38,),380:(.42,),396:(1.,),925:(1.,)})
squash=lambda f:1-.34*ss(400,414,f)           # skin closing over presses the loop down
def bumpf(x,y,A): return A*1.02*np.exp(-(((x-.17)/1.08)**2+(y/1.02)**2)**1.45)
def infl(x,y,z): return np.exp(-((x-.28)/1.05)**2-(y/1.05)**2-((np.minimum(z,0)+.25)/.80)**2*(z<-.25))
def depthw(z): return smooth((z+1.75)/1.55)
def sceneat(nt,n): a=nt.nodes.new("ShaderNodeAttribute");a.attribute_type="VIEW_LAYER";a.attribute_name=n;return a.outputs["Fac"]
def redden(m,col,k=1.,glow=0.):
    """mix the inflamed colour in by the per-vertex mask times the scene value ing_red"""
    nt=m.node_tree;b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED");s=b.inputs["Base Color"];src=s.links[0].from_socket if s.links else tuple(s.default_value)
    f=math_(nt,"MULTIPLY",math_(nt,"MULTIPLY",at(nt,"inf"),sceneat(nt,"ing_red")),k);c=mixc(nt,f,src,lin(col));nt.links.new(c,s)
    if glow: b.inputs["Emission Color"].default_value=lin(col);nt.links.new(math_(nt,"MULTIPLY",f,glow),b.inputs["Emission Strength"])
exec(compile(open(__import__("os").path.join(HERE,"ing_sky.py"),encoding="utf8").read(),"ing_sky.py","exec"),globals())
# ---------- materials ----------
def hair_b(nt,b):
    """cuticle: overlapping scales, ragged edges, brown-black with a soft sheen"""
    n=N(nt,"ShaderNodeTexNoise",Scale=11,Detail=5,Roughness=.62);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"])
    s=math_(nt,"ADD",math_(nt,"MULTIPLY",at(nt,"s"),21.),math_(nt,"MULTIPLY",n.outputs[0],4.2));fr=math_(nt,"FRACT",s)
    c=ramp(nt,fr,[(0.,"#3A281F"),(.10,"#50392D"),(.80,"#64493A"),(1.,"#7D5E4B")]);nt.links.new(c,b.inputs["Base Color"])
    g=N(nt,"ShaderNodeTexNoise",Scale=34,Detail=4);nt.links.new(obc(nt,(1,1,1)),g.inputs["Vector"]);q=bump(nt,b,g.outputs[0],.20,.02);bump(nt,b,fr,.34,.018,q)
    nt.links.new(ramp(nt,n.outputs[0],[(.3,.30),(.7,.48)]),b.inputs["Roughness"])
def cap_b(nt,b):
    """cut face: cream fibres, dark outer skin of the hair at the rim, darker core. Attribute cr: 1 rim, 2 centre, missing (0) = plain cream for the background hairs"""
    K=nt.links.new;cr=math_(nt,"MULTIPLY",mx["at"](nt,"cr"),.5);v=obc(nt,(1,1,.10));n=N(nt,"ShaderNodeTexNoise",Scale=34,Detail=6,Roughness=.62);K(v,n.inputs["Vector"]);n2=N(nt,"ShaderNodeTexNoise",Scale=9,Detail=4);K(obc(nt,(1,1,.35)),n2.inputs["Vector"])
    w=math_(nt,"ADD",cr,math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",n2.outputs[0],.5),math_(nt,"MULTIPLY",ramp(nt,cr,[(.2,0.),(.5,1.)]),.10)))
    f=ramp(nt,n.outputs[0],[(.30,"#C79A62"),(.46,"#E9CB98"),(.60,"#F6E3BE"),(.75,"#FFF3DA")])
    c=mixc(nt,ramp(nt,w,[(.40,0.),(.47,1.),(.535,1.),(.575,.30),(.64,0.)]),f,lin("#5A3A22"))
    c=mixc(nt,ramp(nt,w,[(.86,0.),(.95,.62)]),c,lin("#9A6A3C"))
    K(c,b.inputs["Base Color"]);K(ramp(nt,n.outputs[0],[(.3,.55),(.7,.34)]),b.inputs["Roughness"]);bump(nt,b,n.outputs[0],.35,.02)
def fat_b(nt,b):
    c=ramp(nt,at(nt,"hue"),[(0.,"#E9B04A"),(.5,"#F0C262"),(1.,"#F6D58A")]);c=mixc(nt,ramp(nt,at(nt,"gap"),[(.25,0.),(1.,.85)]),c,lin("#C06A3A"));nt.links.new(c,b.inputs["Base Color"])
    f=N(nt,"ShaderNodeTexNoise",Scale=7,Detail=4);nt.links.new(obc(nt,(1,1,1)),f.inputs["Vector"]);bump(nt,b,f.outputs[0],.10,.03)
def sheath_b(nt,b):
    c=ramp(nt,at(nt,"u"),[(.0,"#F0B4A6"),(.16,"#E28C86"),(.30,"#C65E62"),(.42,"#8E2F38"),(.5,"#6E2029"),(.58,"#8E2F38"),(.70,"#C65E62"),(.84,"#E28C86"),(1.,"#F0B4A6")])
    nt.links.new(c,b.inputs["Base Color"]);n=N(nt,"ShaderNodeTexNoise",Scale=14,Detail=4);nt.links.new(obc(nt,(1,1,.4)),n.inputs["Vector"]);bump(nt,b,n.outputs[0],.2,.03)
# ---------- geometry ----------
def fatcells(X,Z,rng):
    """rounded fat lobules: jittered hexagonal packing, distance to the cell edge turned into a soft dome"""
    P=[];h=.30
    for j,z in enumerate(np.arange(-5.4,-.5,h*.82)):
        for x in np.arange(-7,7,h): P.append((x+(h/2 if j%2 else 0)+rng.uniform(-.085,.085),z+rng.uniform(-.075,.075)))
    P=np.array(P);hu=rng.random(len(P));kd=kdtree.KDTree(len(P));[kd.insert((p[0],p[1],0),i) for i,p in enumerate(P)];kd.balance();E=np.empty(X.size);H=E.copy()
    for i,(x,z) in enumerate(zip(X.ravel(),Z.ravel())):
        x+=.035*math.sin(z*11+x*3);z+=.030*math.sin(x*9);q=kd.find_n((x,z,0),4);p0=P[q[0][1]];m=1e9;w=0.
        ds=[]
        for r in q[1:]:
            p=P[r[1]];d=((p[0]-p0[0])**2+(p[1]-p0[1])**2)**.5;ds.append(((x-(p[0]+p0[0])/2)*(p0[0]-p[0])+(z-(p[1]+p0[1])/2)*(p0[1]-p[1]))/d)
        E[i]=-.022*math.log(sum(math.exp(-v/.022) for v in ds));H[i]=hu[q[0][1]]
    e=np.clip(E/.135,0,1);return np.sqrt(np.clip(1-(1-e)**2.2,0,1)),1-np.clip(E/.045,0,1),H
def tubemesh(name,m,col,nr=26):
    o=obj(name,[(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)],m,col);return o
def hairgeo(L,sq=1.,r=HR,bevel=.72,n=230,nr=28,snap=None):
    """tube along the path up to arc length L; slanted spear cut at the end. Returns verts, s, cap verts"""
    S=np.linspace(0,1,n)**.93;a=np.linspace(0,2*math.pi,nr,endpoint=False);k=((1-np.cos(a-1.05))/2)**.62     # long side away from the lens, so the pale cut shows
    s=S[:,None]*(L-bevel*k[None,:]);P=np.stack([np.interp(s,ARC,PATH[:,0]),np.interp(s,ARC,PATH[:,1])],-1)
    up=np.clip(P[...,1],0,None);P[...,1]=np.where(P[...,1]>0,up*sq,P[...,1])
    q=.02;T=np.stack([np.interp(s+q,ARC,PATH[:,0])-np.interp(s-q,ARC,PATH[:,0]),np.interp(s+q,ARC,PATH[:,1])-np.interp(s-q,ARC,PATH[:,1])],-1);T/=np.linalg.norm(T,axis=-1,keepdims=True)
    root=np.exp(-((s-.10)/.13)**2);rr=r*(1+1.15*root)*np.clip(s/.07+.35,0,1)*(1-.12*smooth((s-L+1.2)/1.2))*(1+.035*np.sin(s*31+a)+.03*np.sin(s*13+2*a))
    nx,nz_=-T[...,1],T[...,0];c,si=np.cos(a),np.sin(a)
    V=np.stack([P[...,0]+nx*c*rr,YH+si*rr-.02*root,P[...,1]+nz_*c*rr],-1);return V,s,V[-1]
def put(o,V,F,**att):
    me=o.data;V=np.asarray(V)
    if len(me.vertices)!=len(V) or len(me.polygons)!=len(F): me.clear_geometry();me.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]);me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.update()
    else: setco(me,V)
    for k,v in att.items(): setattr_f(me,k,v)
def tubefaces(n,nr): i=np.arange((n-1)*nr);a=i;b=(i//nr)*nr+(i+1)%nr;return np.stack([a,b,b+nr,a+nr],-1)
def stump(x,y,z0,h,r,lean,rnd,nr=14,n=9):
    a=np.linspace(0,2*math.pi,nr,endpoint=False);V=[];ph=rnd.uniform(0,6.28)
    for i in range(n):
        t=i/(n-1);L=h*t-(.20*r/.05)*.55*(1-np.cos(a-ph))/2*t;rr=r*(1.15-.30*t)
        V.append(np.c_[x+lean[0]*t*t*h+np.cos(a)*rr,y+lean[1]*t*t*h+np.sin(a)*rr,z0-.06+L])
    V=np.vstack(V);F=tubefaces(n,nr).tolist();V=np.vstack([V,V[-nr:].mean(0)]);k=len(V)-1;F+= [((n-1)*nr+j,(n-1)*nr+(j+1)%nr,k,k) for j in range(nr)];F=[f if f[2]!=f[3] else f[:3] for f in F];return V,F,np.r_[np.repeat(np.linspace(0,h,n),nr),h]
def build():
    mx["wipe"]();rnd=random.Random(7);rng=np.random.default_rng(5);sss=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
    M=dict(skin=mat("skin",mx["skin_b"],**sss(.15,.15)),epi=mat("epi",mx["epi_b"],Roughness=.42,**sss(.3,.12)),derm=mat("derm",mx["derm_b"],Roughness=.20,**sss(.12,.08),**{"Coat Weight":1.,"Coat Roughness":.05}),
      fat=mat("fat",fat_b,Roughness=.24,**sss(.30,.16),**{"Coat Weight":.7,"Coat Roughness":.09}),hair=mat("hair",hair_b,**{"Coat Weight":.20,"Coat Roughness":.25}),cap=mat("cap",cap_b,Roughness=.45),
      sheath=mat("sheath",sheath_b,Roughness=.30,**sss(.2,.1),**{"Coat Weight":.6,"Coat Roughness":.08}),art=mat("artery",None,**{"Base Color":lin("#C2161C"),"Roughness":.22,"Coat Weight":.6}),vein=mat("vein",None,**{"Base Color":lin("#2F5FA8"),"Roughness":.24,"Coat Weight":.6}),
      gland=mat("gland",None,**{"Base Color":lin("#F2D9A0"),"Roughness":.25,"Coat Weight":.6},**sss(.35,.12)))
    redden(M["skin"],"#D2232B",.88,.06);redden(M["epi"],"#E8323C",.80,.05);redden(M["derm"],"#D40F1E",.62,.05)
    # --- top skin, both halves from one height function
    nx,ny=420,300;X=np.linspace(-7,7,nx);Yb=np.concatenate([[0],np.cumsum(np.geomspace(.018,.13,ny-1))]);Yb=Yb*(15/Yb[-1]);Yf=-Yb[:215:1]*1.0
    pr=np.random.default_rng(3);P=np.c_[pr.uniform(-7.6,7.6,1000),pr.uniform(-9.,15.6,1000)];kd=kdtree.KDTree(len(P));[kd.insert((p[0]*.72,p[1]*1.25,0),i) for i,p in enumerate(P)];kd.balance()
    def top(x,y):
        wx=x+.22*nz(x,y,0,.9,2);wy=y+.16*nz(x+9,y,3,.9,2);q=kd.find_n((wx*.72,wy*1.25,0),2);e=min(1,(q[1][2]-q[0][2])/.50);e=e*e*(3-2*e);b=.16*nz(x,y,7,.33,2);r=min(math.hypot(x-OUTX,y),math.hypot(x-TIPX,y));k=min(1,max(0,(r-.25)/.6))
        ro=math.hypot(x-OUTX,y);return (.062*e-.045)*(.35+.65*k)+b*k+.055*math.exp(-((ro-.17)/.07)**2)-.05*math.exp(-(ro/.11)**2),e
    def sheet(name,Ys,flip):
        Q=[(x,y,*top(x,y)) for y in Ys for x in X];Q=np.array(Q);o=obj(name,Q[:,:3],grid(nx,len(Ys),flip),M["skin"],"01_Terrain");attr(o,"h",Q[:,3]);attr(o,"inf",infl(Q[:,0],Q[:,1],0*Q[:,0]));return o,Q[:,:3].copy()
    G["back"],G["V_back"]=sheet("MX_Skin",Yb,False);G["front"],G["V_front"]=sheet("MX_SkinFront",Yf,True)
    tp=G["V_back"][:nx,2];srf=lambda x:np.interp(x,X,tp)
    # --- cut face: epidermis, dermis, fat
    w1=np.array([.17+.035*nz(x,0,1,1.1,2) for x in X]);w2=np.array([1.30+.09*math.sin(x*2.1+.6)+.10*nz(x,2,1,.8,2) for x in X])
    nv=14;T_=np.linspace(0,1,nv)[:,None];Z=tp-w1*T_;Xg=np.broadcast_to(X,Z.shape);Y=-.035*np.sin(np.pi*np.clip(T_,0,1))**.5*np.ones_like(Z);V=np.c_[Xg.ravel(),Y.ravel(),Z.ravel()]
    o=obj("MX_Epidermis",V,grid(nx,nv,True),M["epi"],"02_Cutters");attr(o,"inf",infl(V[:,0],0*V[:,0],V[:,2]));G["epi"],G["V_epi"]=o,V
    Xd=np.linspace(-7,7,1300);nd=200;zt=np.interp(Xd,X,tp-w1);zb=np.interp(Xd,X,-w2-.12);T_=np.linspace(0,1,nd)[:,None];Zd=zt+(zb-zt)*T_;Xg=np.broadcast_to(Xd,Zd.shape);rel,gap,hue=mx["cells"](Xg,Zd);Yd=.050-.058*rel*np.clip(T_/.03,0,1);V=np.c_[Xg.ravel(),Yd.ravel(),Zd.ravel()]
    o=obj("MX_Dermis",V,grid(1300,nd,True),M["derm"],"02_Cutters");attr(o,"gap",gap.ravel());attr(o,"hue",hue.ravel());attr(o,"inf",infl(V[:,0],0*V[:,0],V[:,2]));G["derm"],G["V_derm"]=o,V
    Xf=np.linspace(-6,6,620);nf=200;T_=np.linspace(0,1,nf)[:,None];zt=-np.interp(Xf,X,w2);Zf=zt+(-4.9-zt)*T_;Xg=np.broadcast_to(Xf,Zf.shape);e,gp,hu=fatcells(Xg,Zf,rng);Yf_=.13-.20*e.reshape(Zf.shape)*np.clip(T_/.02,0,1)-.10*smooth(T_/.15)
    o=obj("MX_Fat",np.c_[Xg.ravel(),Yf_.ravel(),Zf.ravel()],grid(620,nf,True),M["fat"],"02_Cutters");attr(o,"gap",gp);attr(o,"hue",hu)
    # --- follicle sheath: a strip along the buried shaft with a rounded bulb
    ns,nu=120,25;S=np.linspace(-.16,S_OUT+.10,ns);c=np.stack([np.interp(S,ARC,PATH[:,0]),np.interp(S,ARC,PATH[:,1])],-1);t0=(PATH[8]-PATH[0])/np.linalg.norm(PATH[8]-PATH[0]);c[S<0]=PATH[0]+S[S<0,None]*t0
    t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);bl=np.exp(-((S-.08)/.17)**2);wd=(.155+.17*bl)*np.sqrt(np.clip((S+.16)/.16,0,1))*(1+.05*np.sin(S*9))*(1+.45*smooth((S-S_OUT+.22)/.30)**2);U=np.linspace(-1,1,nu);V=[];A=[]
    for i in range(ns):
        for u in U: V.append((c[i,0]-t[i,1]*u*wd[i],-.045-.045*(1-u*u)**.5-.03*bl[i],c[i,1]+t[i,0]*u*wd[i]));A.append((u+1)/2)
    V=np.array(V);o=obj("MX_Sheath",V,grid(nu,ns),M["sheath"],"02_Cutters");attr(o,"u",A);G["sheath"],G["V_sheath"]=o,V
    # --- oil gland beside the shaft
    V=[];F=[];gx,gz=-.86,-.66
    for k in range(24*3): rnd.random()   # keep the sequence behind it (approved cell layout)
    rg=random.Random(3)
    for k in range(40):
        a=rg.uniform(0,6.28);q=rg.random()**.5;cx,cz,r=gx+.10*q*math.cos(a)+.06*q*q*abs(math.sin(a)),gz+.25*q*math.sin(a),rg.uniform(.062,.100);b=len(V)
        for i in range(9):
            for j in range(14): th=math.pi*i/8;ph=2*math.pi*j/14;V.append((cx+r*math.sin(th)*math.cos(ph),-.055+.55*r*math.sin(th)*math.sin(ph),cz+r*math.cos(th)))
        F+=[(b+i*14+j,b+i*14+(j+1)%14,b+(i+1)*14+(j+1)%14,b+(i+1)*14+j) for i in range(8) for j in range(14)]
    gl=obj("MX_Gland",V,F,M["gland"],"02_Cutters");m_=gl.modifiers.new("R","REMESH");m_.mode="VOXEL";m_.voxel_size=.014;m_.use_smooth_shade=True;m_=gl.modifiers.new("S","SMOOTH");m_.factor=.5;m_.iterations=7
    # --- small vessels on the cut face
    def tube(name,paths,m):
        cu=D.curves.new(name,"CURVE");cu.dimensions="3D";cu.bevel_depth=1.;cu.bevel_resolution=3;cu.resolution_u=6;cu.use_fill_caps=True
        for pts,rad in paths:
            s=cu.splines.new("BEZIER");s.bezier_points.add(len(pts)-1)
            for p,q,r in zip(s.bezier_points,pts,rad): p.co=q;p.radius=r;p.handle_left_type=p.handle_right_type="AUTO"
        o=D.objects.new(name,cu);cu.materials.append(m);coll("02_Cutters").objects.link(o);return o
    def wander(x,z,a,L,r,n,y=-.055):
        P=[];Q=[]
        for i in range(n+1): P.append((x,y,z));Q.append(r*(1-.72*i/n));a+=rnd.uniform(-.42,.42);x+=math.sin(a)*L/n;z=min(z+math.cos(a)*L/n,float(srf(x))-.30)
        return P,Q
    line=lambda z0,am,ph,r: ([(x,-.17,z0+am*math.sin(x*1.1+ph)+.05*math.sin(x*3.1+ph)) for x in np.linspace(-4.6,4.6,14)],[r*(1+.12*math.sin(i*1.7+ph)) for i in range(14)])
    AR=[line(-2.34,.10,.4,.050),([(-1.25,-.17,-2.36),(-1.05,-.20,-2.20),(-.90,-.21,-2.10),(-.83,-.21,-1.99)],[.034,.030,.026,.016])]
    VE=[line(-2.62,.09,1.5,.058),([(-.35,-.17,-2.60),(-.55,-.20,-2.38),(-.72,-.21,-2.18),(-.77,-.21,-2.01)],[.036,.032,.026,.016])]
    for x0 in(-2.3,-1.6,1.15,1.75,2.45): AR.append(wander(x0,-1.45,rnd.uniform(-.3,.3),1.15,.024,9))
    for x0 in(-2.75,-1.95,1.45,2.15): VE.append(wander(x0,-1.45,rnd.uniform(-.3,.3),1.05,.024,9))
    tube("MX_Arteries",AR,M["art"]);tube("MX_Veins",VE,M["vein"])
    # --- other hairs: straight, slanted cut ends
    H=[];spots=[]
    for k in range(400):
        x,y=rnd.uniform(-5.5,5.5),rnd.uniform(-7,13)
        if abs(y)<.5 or math.hypot(x-.2,y)<1.7 or (-3.4<y<0 and abs(x)<1.3) or any(math.hypot(x-a,y-b)<1.05 for a,b in spots): continue
        spots.append((x,y))
    for side in("back","front"):
        V=[];F=[];S_=[]
        for x,y in spots:
            if (y>0)!=(side=="back"): continue
            q=G["V_"+side];z0=float(q[np.argmin((q[:,0]-x)**2+(q[:,1]-y)**2),2]);v,f,s=stump(x,y,z0,rnd.uniform(.75,1.35),rnd.uniform(.055,.072),(rnd.uniform(-.05,.20),rnd.uniform(-.06,.06)),rnd);b=len(V);V+=v.tolist();F+=[tuple(i+b for i in t) for t in f];S_+=s.tolist()
        o=obj("MX_Stubble_"+side,V,F,M["hair"],"03_Props");attr(o,"s",S_);G["st_"+side]=o;G["V_st_"+side]=np.array(V)
    cm=mat("cell",None,Roughness=.28,**sss(.5,.10),**{"Coat Weight":.5,"Coat Roughness":.1});nt=cm.node_tree;pb=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    lw=N(nt,"ShaderNodeLayerWeight",Blend=.35);n1=N(nt,"ShaderNodeTexNoise",Scale=1.5,Detail=2);nt.links.new(obc(nt,(1,1,1)),n1.inputs["Vector"]);c=ramp(nt,n1.outputs[0],[(.34,"#9C8CD2"),(.50,"#CFC8EE"),(.66,"#EFECFB")]);c=mixc(nt,lw.outputs["Facing"],c,lin("#FFFFFF"));nt.links.new(c,pb.inputs["Base Color"]);n2=N(nt,"ShaderNodeTexNoise",Scale=7,Detail=2);nt.links.new(obc(nt,(1,1,1)),n2.inputs["Vector"]);bump(nt,pb,n2.outputs[0],.12,.04)
    G["cells"]=[];VV=[]
    for v in range(5):
        V=[];F=[]
        for i in range(23):
            for j in range(36):
                th=math.pi*i/22;ph=2*math.pi*(j%36)/36;p=Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)));k=1+.34*noise.noise(p*1.5+Vector((v*7,0,0)))+.05*noise.noise(p*3.4+Vector((0,v*5,0)));V.append(tuple(p*k))
        F=[(i*36+j,i*36+(j+1)%36,(i+1)*36+(j+1)%36,(i+1)*36+j) for i in range(22) for j in range(36)];VV.append(obj(f"MX_CellSrc{v}",V,F,cm,"03_Props"))
    S_B=np.linspace(S_IN+.28,LTOT+.10,12)
    for k in range(30):
        o=VV[k] if k<5 else D.objects.new(f"MX_Cell{k}",VV[k%5].data)
        if k>=5: coll("03_Props").objects.link(o)
        sb=rnd.choice(S_B);px=float(np.interp(sb,ARC,PATH[:,0]));pz=float(np.interp(sb,ARC,PATH[:,1]));r_=rnd.uniform(.070,.118);side=rnd.choice((-1,1));H_=PATH[ARC>S_IN]
        for _ in range(200):
            a=rnd.uniform(0,6.28);q=rnd.uniform(.20,.44);ex,ez=px+q*math.cos(a),pz+q*.9*math.sin(a)
            if np.min(np.hypot(H_[:,0]-ex,H_[:,1]-ez))>HR+r_*.80 and all(math.hypot(ex-c["e"][0],ez-c["e"][2])>.80*(r_+c["r"]) for c in G["cells"]): break
        G["cells"].append(dict(o=o,e=(ex,-.10-.10*rnd.random(),ez),s=(side*rnd.uniform(2.2,3.4)+.3,-.15-.2*rnd.random(),rnd.uniform(-1.5,-.35)),r=r_,t0=rnd.uniform(283,300),t1=rnd.uniform(306,330),w=rnd.uniform(.05,.14),p=rnd.uniform(0,6.28),rot=(rnd.uniform(0,6),rnd.uniform(0,6),rnd.uniform(0,6))))
    G["hair"]=tubemesh("MX_HeroHair",M["hair"],"03_Props");G["hcap"]=tubemesh("MX_HeroCap",M["cap"],"03_Props")
    G["cam"]=mx["cam"]((0,-7,1),(0,0,0),40);mx["lights"]();SC["ing_sun"]=0.;sky(LOOK);return len(spots)
CAM=curve({164:(.05,.40,3.6,-14,9,50),196:(.15,.62,3.9,-4,8,50),214:(.22,.50,4.2,5,10,50),225:(.22,.42,4.15,7,11,50),240:(.28,.28,4.1,7,9,48),262:(.22,-.10,5.0,2,7,42),281:(.30,-.15,4.4,0,6,42),325:(.42,-.22,3.9,-4,6,46),338:(.42,-.15,4.0,-4,6,46),362:(.20,.05,5.2,-6,8,42),400:(.15,.05,5.4,-4,9,42),414:(.12,.0,5.5,-2,9,41),459:(-.12,-.30,6.6,6,10,38),492:(-.12,-.30,6.5,12,10,38)})
HITS=[(225,4,.010)]
def camera(f):
    ax,az_,d,az,el,lens=CAM(f);rig(G["cam"],(ax,0,az_),d,az,el,lens,0.,f,HITS,dof=(d-.1,max(2.2,.55*d)))
NT=230;NR=96;TF=tubefaces(NT,NR)
def pose(f):
    A=float(swell(f));SC["ing_red"]=float(red(f));SC.update_tag();dn=dent(f);op=opening(f);q=squash(f)
    for k in("back","front","epi","derm"):
        V=G["V_"+k].copy();w=depthw(V[:,2]);r2=(V[:,0]-TIPX)**2+np.where(k in("epi","derm"),0,V[:,1]**2);rim=.5*dn*np.exp(-((np.sqrt(r2)-.30)/.12)**2);V[:,2]+=bumpf(V[:,0],V[:,1] if k in("back","front") else 0*V[:,0],A)*w-(1.0*dn*(.62*np.exp(-r2/.13**2)+.38*np.exp(-r2/.42**2))-rim*.22)*w
        if k=="front": V[:,1]-=1.6*op;V[:,2]-=7.5*op**1.6
        setco(G[k].data,V)
    for k in("st_back","st_front"):
        V=G["V_"+k].copy();V[:,2]+=bumpf(V[:,0],V[:,1],A)
        if k=="st_front": V[:,1]-=1.6*op;V[:,2]-=7.5*op**1.6
        setco(G[k].data,V)
    vis(G["sheath"],op>.02);vis(G["front"],op<.999);vis(G["st_front"],op<.999)
    V,s,C=hairgeo(float(hairlen(f)),q,n=NT,nr=NR);put(G["hair"],V.reshape(-1,3),TF,s=s.ravel());c=C.mean(0);put(G["hcap"],np.vstack([C,c]),[(j,(j+1)%NR,NR) for j in range(NR)]);G["tip"]=C[int(round(1.05/(2*math.pi)*NR))]
    for c in G["cells"]:
        u=min(1,max(0,(f-c["t0"])/(c["t1"]-c["t0"])));k=1-(1-u)**2.2;o=c["o"];vis(o,f>c["t0"]);s0,e0=np.array(c["s"]),np.array(c["e"]);p=s0+(e0-s0)*k;p[2]+=c["w"]*math.sin(u*9+c["p"])*(1-u)+.010*math.sin(f*.23+c["p"]);p[0]+=.010*math.cos(f*.19+c["p"])
        o.location=p;o.rotation_euler=(c["rot"][0]+f*.02,c["rot"][1]+k*3,c["rot"][2]);sq=.16*math.sin(f*.3+c["p"])*(1-.6*u);o.scale=(c["r"]*(1+sq),c["r"],c["r"]*(1-sq))
    camera(f)
