"""The whole reel as a function of the frame: go(f) puts camera, people, sea, light and graphics in place for frame f (1-1117)."""
import bpy,math,numpy as np
from mathutils import Matrix,Vector,Quaternion
D=bpy.data;S=bpy.context.scene;N=1117
cl=lambda v,a=0.,b=1.:max(a,min(b,v))
def k_(f,a,b):return cl((f-a)/(b-a))
def eio(u):return u*u*(3-2*u)
def eo(u,p=3):return 1-(1-u)**p
def ei(u,p=3):return u**p
def snapk(f,a,b,o=.08):
    "0 to 1 with a small overshoot"
    u=k_(f,a,b);return eo(u,3)*(1+o*math.sin(math.pi*cl((f-a)/(1.7*(b-a)))) if f<a+1.7*(b-a) else 1.)
lp=lambda a,b,k:a+(b-a)*k
V=lambda *a:Vector(a)
def vl(a,b,k):return tuple(x+(y-x)*k for x,y in zip(a,b))
def noise(t,s=0):return math.sin(t*1.9+s)+.5*math.sin(t*4.3+s*2.1)+.25*math.sin(t*9.1+s*3.7)
def cam(loc,look,lens,roll=0.,hand=.0,f=0,shake=0.):
    t=f/30;loc=Vector(loc);look=Vector(look);d=(look-loc).length
    if hand or shake:
        j=V(noise(t,1),noise(t,5),noise(t,9))*hand*.006*d+V(math.sin(f*2.7),math.sin(f*3.9+1),math.sin(f*3.1+2))*shake*.02*d;look=look+j;loc=loc+j*.3
    camera(loc,look,lens,roll)
# ---------------------------------------------------------------- light
def day(m=0.):light((-.42,-.50,.76),8.5,(1,.955,.89),(1,1,1),(.30,.56,.80),.15) if m==0 else light(vl((-.42,-.50,.76),(-.70,-.28,.46),m),lp(8.5,8.,m),vl((1,.955,.89),(1,.84,.64),m),vl((1,1,1),(1.02,.94,.90),m),vl((.30,.56,.80),(.52,.62,.74),m),.15)
def evening():light((.62,.62,.30),8.,(1,.64,.35),(1.42,.83,.50),(1.05,.66,.40),.32)
# ---------------------------------------------------------------- baked motion for crowds
BK={}
def bake_all():
    NM=("G1","G2","G3","F1","F2","F3")
    for n in NM:
        p=PP[n];p.hide(False);c=Clip(CL+"walk.npz",p);BK["walk",n]=[bake("B_wk_%s_%d"%(n,i),p,c.at(i*31/12)[0],ratio=.6) for i in range(12)]
        BK["crawl",n]=[bake("B_cw_%s_%d"%(n,i),p,crawl(i/12),q=lay(1),drop="hip",ratio=.5) for i in range(12)]
        BK["tread",n]=[bake("B_tr_%s_%d"%(n,i),p,tread(i*.33),drop="hip",ratio=.5) for i in range(6)]
        c=Clip(CL+"idle.npz",p);BK["idle",n]=[bake("B_id_%s_%d"%(n,i),p,c.at(i*24)[0],ratio=.6) for i in range(6)]
        for j,h in enumerate((.95,1.15,1.33)):
            P=c.at(10)[0];hip=V(0,0,p.h["spine"].z*p.sc);e=GAP/2+.06
            for s,k in(("L",1),("R",-1)):P=p.reach(P,s,(k*e,-.10,h-.02*k),(k*.3,.2,-1),hip)
            BK["chain",n,j]=bake("B_ch_%s_%d"%(n,j),p,{**P,**fist(.55)},ratio=.6)
        p.hide(True)
    for i in range(110):
        if "POOL%03d"%i not in D.objects:o=D.objects.new("POOL%03d"%i,BK["walk","G1"][0]);D.collections["03_Characters"].objects.link(o);o.hide_render=True
NAMES=("G1","F1","G2","F2","G3","F3")
def pool(items):
    "items: (mesh,(x,y,z),rz[,scale])"
    for i in range(110):
        o=D.objects["POOL%03d"%i]
        if i<len(items):
            it=items[i]
            if o.data!=it[0]:o.data=it[0]
            o.location=it[1];o.rotation_euler=(0,0,it[2]);o.scale=(it[3] if len(it)>3 else 1.,)*3;o.hide_render=False
        elif not o.hide_render:o.hide_render=True
# ---------------------------------------------------------------- state shared by all shots
def crowd_on(v):
    if F.get("crowd")!=v:
        for o in D.objects:
            if o.name.startswith(("CR_","UM_","TW_")):o.hide_render=not v
        F["crowd"]=v
def clear():
    for p in PP.values():
        if not p.mesh.hide_render or not p.mesh.hide_viewport:p.hide(True)
    for n in("ARROWS","RULER","CUT_WATER","CUT_SAND","DROPS","FLECKS","UWBACK","BUOY","RING_L","RING_M","RING_R","RING_YOU","FLOOR2"):
        if n in D.objects:D.objects[n].hide_render=True
    D.objects["SEA"].visible_shadow=True;W.BOOST[0]=1.;(face("YOU") if "face" in globals() else None);ctl(DYE=0.,OUTL=0.,OUTF=0.,CUT=-9999.,ABSORB=.62);PIT.clear()
def focus(cx,cy,fx,fy,sand=None):
    q=(round(cx,2),round(cy,2),fx,fy,sand,tuple(PIT))
    if F.get("q")!=q:set_focus(cx,cy,fx,fy,sand=sand);F["q"]=q
def who(n):p=PP[n];p.hide(False);return p
def drops(ev,t):
    p,r=splash(ev,t);points("DROPS",p,r,D.materials["M_Spray"])
def path3(xy,t,lift):
    xy=np.asarray(xy,float);z=np.maximum(W.sea(xy[None,:,0],xy[None,:,1],t)[0][0],W.bed(xy[None,:,0],xy[None,:,1])[0]);z=np.convolve(np.pad(z,4,"edge"),np.ones(9)/9,"valid");return np.c_[xy,z+lift]
def smooth(pts,n=140):
    "Catmull-Rom through the points"
    p=np.asarray(pts,float);p=np.r_[p[:1]*2-p[1:2],p,p[-1:]*2-p[-2:-1]];u=np.linspace(0,len(p)-3-1e-6,n);i=u.astype(int);t=(u-i)[:,None];a,b,c,d=p[i],p[i+1],p[i+2],p[i+3];return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
RP=(("RING_L",-22.),("RING_M",0.),("RING_R",22.));GAP=.86
def ringmats():
    for n,x in RP:ring(n,(x,22,.6),8,.24,0,(1.,.50,.005))
    ring("RING_YOU",(0,0,.4),2.6,.20,0,(1.,.30,.01))
DIVE0=(V(0,-92,150),V(0,20,0))
# ================================================================ shots
def s01(f):
    u=k_(f,1,44);k=.35*u+.65*ei(u,2.4);loc=DIVE0[0].lerp(V(0,-34,50),k);look=DIVE0[1].lerp(V(0,24,0),k);t=9.2+f/30;day();crowd_on(True);focus(0,30,.22,.22,(0,-10,.3));sea_update(t);cam(loc,look,24,0,.35*u,f)
    for (n,x),a in zip(RP,(2,9,18)):
        s=k_(f,a-2,a+3);b=0 if f<a-1 else 1+.45*(1-s)**2;pu=.06*math.sin((f-20)*.75) if f>=20 else 0;ring(n,(x,22,.7),8.6,.24,b*(1+pu),None)
def s02(f):
    u=k_(f,43,61);t=T2+f/30;day();crowd_on(False);ya=2.7;g=ground(0,ya);d=.075*eio(k_(f,45,61));PIT.extend([(-.17,ya+.02,.17,d),(.17,ya+.02,.17,d)]);focus(0,2.5,.02,.02,(0,2.6,.012));sea_update(t,False)
    p=who("YOU");w=.03*math.sin(f*.5)+.10*ei(k_(f,57,62));P={**arms((10,24,0),(12,26,0),22,18),**legs((4+22*w,7),(-2,7),8+60*w,6),"spine":R(("x",-3-30*w)),"spine.002":R(("x",8))};p.set(P,(0,ya,g-d*.6),heading=180,feet=True)
    flecks(f/30*1.0,-1.6,1.6,.2,7.5,1500,(.12,4.2),.022,3,2.2);cam((.50-.1*u,1.22+.14*u,.50),(.0,ya+.12,.17),38,-.03,.6,f,.5*k_(f,58,61))
def yank(f):return lp(3.6,11.5,eo(k_(f,61,82),1.7))
def s03(f):
    y=yank(f);t=T2+f/30;day();crowd_on(False);focus(0,y-1,.022,.022,(0,y-1.2,.02));sea_update(t,False);z=max(surf(0,y,t)-.07,ground(0,y)+.15);p=who("YOU");a=math.sin(f*1.1)*9
    P={**arms((136+a,13,0),(136-a,15,0),14+max(0,a)*3,14+max(0,-a)*3),**legs((-2+a*.5,7),(-2-a*.5,7),4,4,44),"neck":R(("x",-30)),"head":R(("x",-26),("z",a*.6)),"spine.002":R(("x",-12)),"spine.001":R(("x",-8)),"hand.L":R(("x",24)),"hand.R":R(("x",24)),**fist(.34)}
    p.set(P,(0,y,z),q=Quaternion((0,0,1),.10*math.sin(f*.35))@lay(1));h=[p.H["hand.L"],p.H["hand.R"]];drops([(T2+g/30,(-.35 if g%2 else .35)+.1*math.sin(g),yank(g)-1.25,.05,.3*math.sin(g*2),2.2,1.5,.8,110,.0065) for g in range(60,82,2)],t)
    flecks(t,-3,3,y-4,y+8,1200,(0,3.2),.028,4,2.);cam((.42,y-2.55,.66+.05*math.sin(f*.8)),(.0,y-.55,.14),24,.05*math.sin(f*.6),1.,f,1.3*cl(1-(f-62)/6))
def s04(f):
    g=f if f<=112 else 112 if f<=124 else lp(112,82,ei(k_(f,124,138),1.6));k=eo(k_(g,82,112),2.4);y=lp(11.5,82.,k);t=17.+g/30;day();crowd_on(True);focus(1.5,y+2,.035,.035,(0,-12,.4));sea_update(t);p=who("YOU");z=surf(0,y,t);s=math.sin(g*.42)
    P={**tread(t),"upper_arm.R":R(("y",-17),("y",158+10*s),("x",-10)),"forearm.R":R(("y",-16*s)),**fist(.08,"R"),"head":R(("x",-12))};p.set(P,(0,y,z-.50),heading=-8)
    h=p.H["hand.R"];drops([(17.+q/30,h.x,y,z+.15,.6*math.sin(q),.4,3.4,1.1,130,.017) for q in(101,106,109)],t);b=eio(k_(g,84,112));cam((lp(.7,1.5,b),y+lp(2.5,6.6,b),z+lp(.75,3.1,b)),(lp(.0,-1.0,b),y-lp(1.,20,b),z+lp(.55,-2.2,b)),lp(24,33,b),0,.8,f)
def wk(p,ph):return Clip_(p,"walk").at(ph)[0]
CC={}
def Clip_(p,n):
    if (p.name,n) not in CC:CC[p.name,n]=Clip(CL+n+".npz",p)
    return CC[p.name,n]
def s05(f):
    u=k_(f,139,168);y=lp(-1.5,1.55,u*.5+.5*eio(u));t=T5+(f-139)/30;day();crowd_on(False);focus(0,4,.03,.03,(0,1,.02));sea_update(t);p=who("YOU");ph=(y+2.3)/1.42*31;st=eio(k_(f,163,170));P=blend(wk(p,ph),{**arms((4,10,0),(4,10,0),12,12),**legs((1,5),(-1,5),2,2)},st);g=ground(0,y);p.set(P,(0,y,g),heading=180,feet=True)
    b=eio(k_(f,156,170));cam((.02,y+lp(.40,.30,b),g+1.64),(.0,y+lp(.66,10.,b),lp(g-.1,.35,b)),24,.012*math.sin(f*.33),.5,f)
def heel(f):
    "camera low beside the heel"
    ya=1.62;d=.095*eo(k_(f,184,192),2);return ya,d
def s06(f):
    ya,d=heel(f);t=T2+2.+(f-173)/30*.6;day();crowd_on(False);fx=-.155;PIT.append((fx,ya-.095,.115,d));focus(-.2,1.8,.0075,.0075,(-.16,1.65,.0055));sea_update(t,False);p=who("YOU");g=ground(0,ya)
    P={**arms((4,10,0),(4,10,0),12,12),**legs((1+50*d,4),(-1,4),2+90*d,2),"foot.R":R(("x",0)),"foot.L":R(("x",-110*d))};p.set(P,(0,ya,g-d*.35),heading=180,feet=True);flecks(t,-1.4,1.,.6,4.5,900,(.05,.5+2.2*k_(f,184,200)),.012,6,1.6)
    u=eio(k_(f,173,199));cam((lp(-1.05,-.86,u),lp(.98,1.14,u),lp(.36,.30,u)),(fx,ya-.0,.03),65,0,.25,f,.5*cl(1-abs(f-186)/4))
def five(f):return[("G1",-1.36,0.),("F1",-.68,.06),("YOU",.0,-.03),("G2",.70,.05),("F3",1.42,0.)]
def s07(f):
    t=19.4+(f-208)/30;day();crowd_on(False);focus(0,14,.07,.07,(0,-4,.05));sea_update(t)
    for i,(n,x,dy) in enumerate(five(f)):
        p=who(n);w=0 if n=="F3" else max(0,f-(215+i*3))/30*1.75;a=eio(k_(f,213+i*3,221+i*3)) if n!="F3" else 0;P=blend(Clip_(p,"idle").at(i*50+f)[0],wk(p,6*i+w/1.42*31),a)
        if n=="F3":P={**P,"head":R(("z",-24*eio(k_(f,232,244))))}
        y=-3.+dy+w;xx=x*(1-.10*k_(f,220,262)) if n!="F3" else x+.12;p.set(P,(xx,y,ground(xx,y)),heading=180,feet=True)
    u=eio(k_(f,206,256));cam((lp(-1.3,.9,u),-13.4,2.6),(lp(.0,.1,u),6.,.70),lp(45,52,u),0,.4,f)
X8=-23.
def s08(f):
    t=SB+(f-273)/30*1.6;day();crowd_on(False);W.BOOST[0]=2.3;u=eio(k_(f,262,303));yc=lp(8.6,2.6,u);focus(X8,6,.035,.035,(X8,2,.04));sea_update(t);it=[]
    for i,dx in enumerate((.4,2.6,4.9,7.4,10.2)):
        s=eo(k_(f,281+i*2,300+i*2),2);dz=1-k_(f,303,308)
        if s>0 and dz>0:it.append(arrow_geo(path3(np.c_[np.full(60,X8+dx),np.linspace(8.5,-3.2,60)],t,.16),max(0,s*11.5-6.5),s*11.5,.80,hl=1.7,a=dz))
    arrows(it);k=ei(k_(f,294,308),2);cam((lp(X8-7.6,-38,k),yc+lp(.6,20,k),lp(2.9,9.5,k)),(lp(X8+1.,-10,k),yc-.9+lp(0,22,k),lp(.2,-1.,k)),lp(35,28,k),0,.6,f)
XC=-19.
def lanes():
    "streamlines: in over the bars, along the beach, out through the gap"
    L=[]
    for x,yb,s in((-17.,11.,-1),(-14.6,15.,-1),(14.6,15.,1),(18.,11.,1),(22.5,8.5,1)):
        i=[(x,80),(x,60),(x,45),(x*.99,30),(x*.97,yb+5)];o=[(x*.80,yb),(x*.45,yb+.5),(s*abs(x)*.12,yb+9),(s*abs(x)*.10,yb+24),(s*abs(x)*.10+1.2,64),(s*abs(x)*.10,96)];L.append((smooth(i+o,260),s))
    return L
LN=None
def flow(f,t,f0=308):
    "arrows ride the lanes: they come in over the bars, pile up at the beach (f319-364), turn (f365) and pour out (f371 on)"
    global LN
    LN=LN or lanes();it=[]
    for i,(p,sd) in enumerate(LN):
        q=path3(p,t,.30);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];stop=d[int(np.argmin(np.abs(p[:,1]-11.5)+(np.arange(len(p))>len(p)*.55)*99))];tot=d[-1]
        for j in range(3):
            def pos(g):
                h=52-j*18+(g-f0)*1.1+i*2.1;lim=stop-j*8.2;return h if h<lim-8 else lim-8*math.exp(-(h-lim+8)/8)
            h=pos(min(f,363))+(max(0,f-363)**1.5*.42);l=7.6*cl(1-.28*k_(f,322,345)+.28*k_(f,364,376));out=cl((h-stop)/12)
            if 2<h<tot+5:it.append(arrow_geo(q,h-l,min(h,tot-.5),lp(2.05,2.1,out),head=2.1,hl=1.4,a=cl((tot+2-h)/12)*(k_(f,346,360) if i<2 else 1.)))
    if f<362:
        # side-on arrows along the cut face: they run in and stack up at the beach
        al=cl((f-307)/4)*cl((360-f)/8);q=np.c_[np.full(80,XC-.35),np.linspace(44,4,80),np.full(80,1.15)]
        for j in range(4):
            h=min(26+(f-308)*1.5-j*7.4,33.2-j*5.6+.25*math.sin(f*.35+j)*k_(f,322,330))
            if h>1:it.append(arrow_geo(q,h-4.6,h,.95,head=2.1,hl=1.5,a=al,ref=(-1,0,0)))
    arrows(it)
def s09(f):
    t=SB+(308-273)/30*1.6+(f-308)/30;day();crowd_on(False);W.BOOST[0]=2.3;c=lp(lp(-60,XC,eo(k_(f,308,317),2)),-420.,ei(k_(f,352,372),3));focus(-6,26,.09,.09,(-10,15,.14));sea_update(t);ctl(CUT=c,ABSORB=lp(.62,.34,k_(f,308,320)));(cutface(c,t,.62) if f<368 else None);flow(f,t)
    K=[(308,(-38,22.6,9.5),(-10,23.7,-1.),28),(320,(-41,15.5,7.2),(-14,14.5,-1.0),28),(334,(-40,13.5,7.6),(-13,14.5,-1.0),28),(352,(-33,-3,13),(-5,18,-1.3),28),(367,(-17,-15,18),(0,24,-1.),28),(381,(0,-17,14),(0,28,-.5),28),(396,(0,-4.2,3.3),(0,12,.5),28)]
    for a,b in zip(K,K[1:]):
        if f<=b[0]:break
    i=K.index(a);P=np.array([x[1]+x[2] for x in K],float);T_=np.array([x[0] for x in K],float);v=hermite(T_,P,f);cam(v[:3],v[3:],28,0,.15,f)
def hermite(T_,P,f):
    "smooth path through keys without overshoot"
    i=int(np.clip(np.searchsorted(T_,f)-1,0,len(T_)-2));h=T_[i+1]-T_[i];u=cl((f-T_[i])/h);d=np.diff(P,axis=0)/np.diff(T_)[:,None];m=np.zeros_like(P);m[1:-1]=np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12),0);m[-1]=d[-1];return (2*u**3-3*u*u+1)*P[i]+(u**3-2*u*u+u)*h*m[i]+(-2*u**3+3*u*u)*P[i+1]+(u**3-u*u)*h*m[i+1]
def s10(f):
    t=SB+(308-273)/30*1.6+(f-308)/30;day();crowd_on(False);W.BOOST[0]=2.3;focus(0,12,.07,.07,(0,0,.09));k=snapk(f,409,417,.15);ctl(OUTL=cl(k),OUTW=.55,OUTF=0.);sea_update(t);p=who("YOU");y=3.4;P={**Clip_(p,"idle").at(60+f*.8)[0]};P["head"]=R(("z",-26*math.sin((f-396)*.12)),("x",6));p.set(P,(0,y,ground(0,y)),heading=180,feet=True)
    u=eo(k_(f,394,416),2.6);flow(f,t);cam((lp(0,.0,u),lp(-4.2,-15.5,u),lp(3.3,11.2,u)),(0,lp(12,21,u),lp(.5,-1.4,u)),lp(28,29,u),0,.2,f)
YD=45.72
def ypos(f):
    "distance out: 50 yards at f443, 52 at f533, 60 at f632, 80 at f706"
    return float(np.interp(f,[434,443,533,534,632,706],[44.6,45.72,47.5,47.5,54.9,73.1]))
def s11(f):
    y=ypos(f);t=30.+(f-434)/30;day();crowd_on(True);focus(0,y-4,.03,.03,(0,-12,.4));sea_update(t);p=who("YOU");z=surf(0,y,t);b=snapk(f,434,441,.10);p.set({**tread(t),"head":R(("z",16*math.sin(f*.2)))},(0,y,z-.36),heading=lp(60,0,b));cam((lp(1.0,.34,b),y+lp(1.7,2.6,b),z+.95),(lp(-1.2,-.1,b),y-lp(8,20,b),lp(.6,1.2,b)),35,.0,.8,f)
def swim(p,f,x,y,t,yaw=0.,rate=1/34,sink=.02):
    z=surf(x,y,t);p.set(crawl(f*rate),(x,y,z-sink),q=Quaternion((0,0,1),math.radians(yaw))@lay(1)@Quaternion((0,0,1),math.radians(math.sin(2*math.pi*f*rate)*16)));return z
def strokes(f,x,y0,t,rate=1/34):
    "a splash every time a hand goes in"
    ev=[]
    for n in range(int((f-40)*rate*2),int(f*rate*2)+1):
        g=n/(2*rate);a=(f-g)/30
        if 0<=a<1.2:ev.append((t-a,x+(.24 if n%2 else -.24),y0-1.15,surf(x,y0-1.1,t-a)+.02,.2*(1 if n%2 else -1),-.5,1.5,.55,130,.011))
    return ev
def s12(f):
    y=ypos(f);t=32.+(f-466)/30;day();crowd_on(True);focus(0,y-2,.028,.028,(0,-12,.4));sea_update(t);z=swim(who("YOU"),f,0,y,t);drops(strokes(f,0,y,t),t);flecks(t,-5,5,y-8,y+6,700,(0,1.52),.03,8);cam((-1.75+.25*k_(f,466,498),y+1.75,max(surf(-1.7,y+1.7,t),z)+.66),(.62,y-1.5,z+.10),35,.03*math.sin(f*.09),.9,f)
def s13(f):
    u=k_(f,499,533);y=47.9+lp(-.75,.75,u);t=34.+(f-499)/30;day();crowd_on(False);focus(0,47.5,.022,.022,(0,47,.3));sea_update(t);swim(who("YOU"),f,.6,y,t);drops(strokes(f,.6,y,t),t);b=D.objects["BUOY"];b.hide_render=False;zb=surf(-1.4,48.35,t);b.location=(-1.4,48.35,zb-.30);b.rotation_euler=(-.20,.05*math.sin(t*2),.4);b.scale=(1,1,1)
    s=eo(k_(f,501,511),2);sh=(f-503)/30*1.52;q=np.c_[np.full(50,.2),np.linspace(45.4,52.,50),np.full(50,surf(.2,47.5,t)*.3+1.0)];arrows([arrow_geo(q,max(0,sh),lp(0,2.5,s)+sh*.5,.36,head=2.3,hl=1.6,ref=(-1,0,0))] if s>0 else []);flecks(t,-5,6,42,54,900,(0,1.52),.032,9);cam((-9.6,47.6,max(1.15,surf(-9.6,47.6,t)+.7)),(0,47.95,.36),lp(55,57,u),0,.25,f)
def s14(f):
    "So stop.: panting, eyes on the rip, then a blink, he lets go and looks at us"
    y=48.;t=36.+(f-534)/30;day();crowd_on(False);focus(0,y-1.2,.014,.014,(0,47,.4));sea_update(t,False);z=surf(0,y,t);q=lp(.05,0,k_(f,534,542))+.055;p=who("YOU");nod=-7*math.sin(math.pi*k_(f,543,556))
    p.set({**arms((20,50,0),(20,50,0),20,20),**legs((10,8),(6,8),20,14,30),"head":R(("x",2+nod))},(0,y,z*.6-.01-.60+q),heading=0)
    calm=eio(k_(f,541,552));pant=.5+.5*math.sin((f-534)*.95);bl=cl(1-abs(f-543.5)/2.5)
    face("YOU",blink=bl,jaw=lp(.25+.75*pant,.08,calm),brow=lp(1.,.2,calm),look=lp(.75,0,eio(k_(f,537,543))))
    u=eio(k_(f,534,561));cam((.45,y-lp(4.3,3.2,u),z*.3+.20),(.02,y,.12+.04*u),85,0,.12,f)
def backdrop(x,y,z0=-.04,z1=-6.):
    o=D.objects.get("UWBACK")
    if not o:
        me=D.meshes.new("UWBACK");me.from_pydata([(0,-90,0),(0,90,0),(0,90,-1),(0,-90,-1)],[],[(0,1,2,3)]);m=D.materials.new("M_UW");m.use_nodes=True;n=NT(m.node_tree);z=n.n("ShaderNodeSeparateXYZ",(n.n("ShaderNodeTexCoord").outputs["Object"],)).outputs[2];n.n("ShaderNodeOutputMaterial",(n.n("ShaderNodeEmission",{"Color":n.ramp(n.m("MULTIPLY",z,-1.),[(0.,(.14,.66,.66)),(.25,(.04,.42,.48)),(1.,(.01,.16,.24))]),"Strength":1.}).outputs[0],));me.materials.append(m);o=obj("UWBACK",me,"05_Cutaway");o.visible_shadow=False
    o.hide_render=False;o.location=(x,y,z0);o.scale=(1,1,z0-z1)
def s15(f):
    y=ypos(f);t=37.+(f-562)/30;day();crowd_on(False);focus(3,y,.06,.06,(0,y,.06));sea_update(t,False);ctl(CUT=-2.6,ABSORB=.30);D.objects["SEA"].visible_shadow=False;cutface(-2.6,t,.46,y0=y-16,y1=y+16);backdrop(7.5,y);p=who("YOU");z=surf(0,y,t);p.set(tread(t*.6,1.),(0,y,z-.60),heading=-62);it=[]
    s=eo(k_(f,574,582),2)
    for i,(x,dz,o) in enumerate(((-1.6,-.45,0.),(.9,-1.0,2.6),(-1.2,-1.55,1.1),(1.2,-.5,4.4),(.3,-2.0,3.4),(-1.4,-1.1,5.2),(1.,-1.6,6.4))):
        h=(o+(f-562)/30*1.52*1.6)%8.6;q=np.c_[np.full(40,x),np.linspace(y-4.6,y+5.4,40),np.full(40,dz)]
        g=arrow_geo(q,h-1.9,h,.20,head=2.5,hl=1.7,a=s*cl(h/1.5)*cl((9.2-h)/1.5),ref=(-1,0,0))
        if g and s>0:it.append(g)
    arrows(it);k=eio(k_(f,562,592));cam((-8.6,y+.15,lp(1.30,.12,k)),(0,y+.15,lp(.15,-.42,k)),lp(40,47,k),0,.3,f)
def s16(f):
    y=ypos(f);t=39.+(f-605)/30;day();crowd_on(False);focus(0,y,.03,.03,(0,y,.3));sea_update(t);z=surf(0,y,t);p=who("YOU");a=snapk(f,603,612,.06);s=math.sin(t*1.6)*4;P={**arms((0,lp(12,84,a)+s,0),(0,lp(12,84,a)-s,0),8,8),**legs((5+s*.4,lp(4,15,a)),(5-s*.4,lp(4,15,a)),10,12,26),"head":R(("x",8))};p.set(P,(0,y,z-.03),q=Quaternion((0,0,1),math.pi+.12*k_(f,631,606)+.05*math.sin(t)*k_(f,631,615))@lay(-1));flecks(t,-5,5,y-8,y+8,500,(0,1.52),.03,8);k=eo(k_(f,603,631),2);cam((.25,y+.5,lp(6.2,8.4,k)),(.1,y-.1,0),40,-.10+.1*k,.3,f)
def side_x(f):return float(np.interp(f,[632,645,669,706,726],[0,.35,2.2,12.6,14.5]))
def s17(f):
    y=lp(54.9,56.4,k_(f,632,669));x=side_x(f);t=41.+(f-632)/30;day();crowd_on(True);focus(x,y+1,.03,.03,(0,-12,.4));sea_update(t);p=who("YOU");z=surf(x,y,t);r=eio(k_(f,632,642));a=snapk(f,640,648,.12);q0=Quaternion((0,0,1),math.pi)@lay(-1);q1=lay(1);q2=Quaternion((0,0,1),math.radians(90*a))@lay(1);q=q0.slerp(q1,r) if r<1 else q2;q=q if r<1 else q2;P=blend({**arms((0,84,0),(0,84,0),8,8),**legs((5,15),(5,15),10,12,26)},crawl(f/26),eio(k_(f,633,646)));p.set(P,(x,y,z+.02),q=q)
    an=math.radians(-90+90*a);s=eo(k_(f,634,640),2);d=np.linspace(1.05,3.2,30);arrows([arrow_geo(np.c_[x+np.cos(an)*d,y+np.sin(an)*d,np.full(30,z+.40+.35*k_(f,634,645))],0,2.1*s,.50,head=2.2,hl=1.4,ref=(0,.80*k_(f,634,645),1-.40*k_(f,634,645)))] if s>0 else [])
    if f>646:drops([(t-aa,x+1.1,y+.2*(-1)**i,z,.4,0,1.6,.6,110,.012) for i,aa in enumerate(((f%13)/30,((f+6)%13)/30+.2))],t)
    k=eio(k_(f,632,645));cam(vl((.25,y+.5,8.4),(x+1.25,y+7.0,z+2.4),k),vl((.1,y-.1,0),(x+1.25,y-1.2,z+.12),k),lp(40,35,k),0,.6*k,f)
def s18(f):
    "the camera goes on from S17 (beach at the top of the picture) straight up"
    y=lp(56.4,73.1,k_(f,669,706)) if f<=706 else lp(73.1,62.,ei(k_(f,706,727),1.6));x=side_x(f);t=43.+(f-670)/30;day();crowd_on(True);k=1-(1-k_(f,669,706)**1.7)**2.6;h=0;focus(0,50,lp(.05,.2,k),lp(.05,.2,k),(0,-10,.3));ctl(DYE=.85*eio(k_(f,670,690)));sea_update(t);p=who("YOU");z=surf(x,y,t);p.set(crawl(f/26),(x,y,z+.03),q=Quaternion((0,0,1),math.radians(90 if f<707 else lp(90,0,k_(f,707,713))))@lay(1))
    rk=eo(k_(f,674,684),2);ring("RING_YOU",(x,y,z+.5),lp(1.6,3.4,k)*(1+(.35*math.sin(math.pi*k_(f,704,714)))),.16,rk,None);ruler(52.,-12.2+.8,12.2+.8,snapk(f,689,698,.06),1.6);cam((lp(x+1.25,0,k),lp(y+7.0,62.,min(1,k*1.0)),lp(2.5,104.,k)),(lp(x+1.25,0,k),lp(y-1.2,47.,k),0),lp(35,28,k),0,.2,f)
HEADS=[(-1.0,48.),(1.1,50.5)]
def s19(f):
    t=60.+(f-727)/30;evening();crowd_on(False);focus(0,46,.05,.05,(0,-4,.10));sea_update(t);it=[]
    for i,(x,y) in enumerate(((1.0,24.),(2.15,25.5))):z=surf(x,y,t);it.append((BK["tread",("G1","G3")[i]][int(t*3+i*2)%6],(x,y,z-.30+.05*math.sin(t*2+i)),.2,.95))
    it.append((BK["idle","F3"][int(f//6)%6],(-.52,-1.6,ground(-.52,-1.6)),math.pi-.15));pool(it);u=eio(k_(f,727,790));cam((.1,lp(-14.5,-12.2,u),2.75),(.75,24,lp(.35,.15,u)),85,0,.4,f)
def s20(f):
    t=62.+(f-787)/30;evening();crowd_on(True);focus(0,34,.14,.14,(0,-6,.2));ctl(DYE=.32);sea_update(t);it=[]
    for i,(x,y) in enumerate(HEADS):z=surf(x,y,t);it.append((BK["tread",("G1","G3")[i]][int(t*3+i*2)%6],(x,y,z-.40),.2,.9))
    for i in range(7):
        s=k_(f,783+i*5,783+i*5+62)*1.0;x0=(-9.,8.,-5.,10.5,4.,-11.5,0.5)[i]
        if f<783+i*5:continue
        d=s*52;y=1+d;g=eio(cl((d-6)/22));x=lp(x0,x0*.28,g)+1.2*math.sin(d/9+i);y2=1+(d+1)*1.0;x2=lp(x0,x0*.28,eio(cl((d+1-6)/22)))+1.2*math.sin((d+1)/9+i);yaw=math.atan2(x-x2,1.)+math.pi;z=surf(x,y,t);it.append((BK["crawl",NAMES[i%6]][int(f*.42+i*5)%12],(x,y,z+.02),yaw+math.pi,1.3))
    pool(it);u=k_(f,787,849);cam((lp(-3,3,u),lp(-13,-8,u),lp(27,25,u)),(lp(-.5,.5,u),lp(19,25,u),0),30,0,.3,f)
ROW=[(-2.35,.1),(-1.55,-.5),(-.95,.25),(-.2,-.2),(.62,.3),(1.15,-.45),(1.95,.1),(2.6,-.3)]
NINE=[(-2.1,52),(-1.45,55),(-.9,51),(-.35,57),(.2,53),(.7,56),(1.2,52),(1.75,55),(2.3,53)]
def s21(f):
    t=64.+(f-850)/30*.55;evening();crowd_on(False);focus(0,42,.05,.05,(0,-2,.1));sea_update(t);it=[(BK["idle",NAMES[i%6]][0],(x,y-2.2,ground(x,y-2.2)),math.pi+.12*math.sin(i*2.4)) for i,(x,y) in enumerate(ROW)]
    for i,(x,y) in enumerate(NINE):z=surf(x*1.3,y,t);it.append((BK["tread",NAMES[i%6]][int(t*2.5+i)%6],(x*1.3,y,z-.36),.3*math.sin(i),1.))
    pool(it);cam((.15,-33.,3.6),(.15,12,.55),lp(118,122,k_(f,850,899)),0,.05,f)
def s22(f):
    t=66.+(f-900)/30;evening();crowd_on(False);focus(0,8,.05,.05,(0,-7.2,.02));sea_update(t);it=[];r=np.random.default_rng(8)
    for i in range(52):
        x=r.uniform(-2.6,2.6);x+=.45*(1 if x>0 else -1) if abs(x)<.45 else 0;y0=-13.5+r.uniform(0,14.);sp=r.uniform(1.75,2.15);y=y0+(f-893)/30*sp;n=NAMES[i%6];ph=int((y/1.5*12)+r.integers(12))%12;it.append((BK["walk",n][ph],(x,y,ground(x,y)),math.pi))
    pool(it);ev=[(t-a,s*.7,-6.6+s*.2,ground(0,-6.6)+.03,.2*s,1.2,1.3,.5,60,.006) for a,s in(((f%9)/30,1),((f+4)%9/30,-1))];cam((0,-8.3,ground(0,-8.3)+.17),(.05,-2.,.95),20,.02,.5,f,.25)
# ------------------------------------------------ the chain
def chain_path():
    p=smooth([(13.5,-9),(13.5,6),(13.2,22),(12.4,38),(9.5,50),(5.5,59),(2.6,65.5)],500);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return p,d
CP=None
def link_at(s):
    global CP
    CP=CP or chain_path();p,d=CP;x,y=np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1]);x2,y2=np.interp(s+.4,d,p[:,0]),np.interp(s+.4,d,p[:,1]);return x,y,math.atan2(y2-y,x2-x)
NL=80;S0=lambda i:CP[1][-1]-.9-i*GAP          # person 0 is the last one out
def chain(f,t,shift,skip=()):
    it=[]
    for i in range(NL):
        s=S0(i)-shift
        if i in skip:continue
        if s<.5:s=.5+(i%9)*.01;continue
        x,y,a=link_at(s);g=ground(x,y);z=surf(x,y,t) if y>-3 else g;fz=max(g,z-1.40+.03*math.sin(t*2+i));dep=z-fz;j=0 if dep<.85 else 1 if dep<1.08 else 2;it.append((BK["chain",NAMES[i%6],j],(x+.05*math.sin(i*5.),y,fz),a+(0 if i%2 else math.pi)))
    return it
def s23(f):
    "six real people close up; the camera runs along their arms"
    global CP
    CP=CP or chain_path();t=68.+(f-934)/30;evening();crowd_on(False);focus(13,11,.028,.028,(13,11,.06));sea_update(t,False);y0=8.6;liv=("G1","F1","G2","F2","G3","F3")
    wr=[]
    for i in range(7):y=y0-GAP*1.22/2+i*GAP*1.22;wr.append(V(13.28-(.03 if i%2 else 0),y,surf(13.3,y,t)*.5+.60))
    for i,n in enumerate(liv):
        p=who(n);y=y0+i*GAP*1.22;g=ground(13.5,y);face=-90 if i%2==0 else -90;hip=V(13.5,y,g+p.h["spine"].z*p.sc);P=Clip_(p,"idle").at(i*40+f)[0];gr=eo(k_(f,(931,940)[min(max(i-1,0),1)] if i in(1,2) else 900,(935,944)[min(max(i-1,0),1)] if i in(1,2) else 901),2)
        # facing -x: their left is -y... right hand reaches the next person out to sea
        for s,w,sg in(("L",wr[i],-1),("R",wr[i+1],1)):
            T_=w+V(0,-.055*sg*(1 if s=="R" else 1),.0)+V(-.02*sg,0,.015*sg)
            if i==1 and s=="L":T_=T_+V(-.10,.34,.16)*(1-gr)
            if i==2 and s=="L":T_=T_+V(-.10,.34,.16)*(1-gr)
            P=p.reach(P,s,T_,(.3,.1*sg,-1),hip,heading=-90)
        P={**P,**fist(.25+.5*gr,"L"),**fist(.62,"R")};p.set(P,hip,heading=-90)
    ya=wr[1].y;yb=wr[2].y;k=eio(k_(f,937,945));k2=ei(k_(f,947,960),1.8);yy=ya+(yb-ya)*k+2.1*k2;cam((11.75-.2*k2,yy-.18,.86+.5*k2),(13.28,yy+.1,.60),lp(65,50,k2),0,.5,f,.35*cl(1-abs(f-935)/4)+.3*cl(1-abs(f-944)/4))
def s24(f):
    t=68.+(f-934)/30;global CP;CP=CP or chain_path();evening();crowd_on(False);k=eo(k_(f,958,990),2.3);focus(lp(12,6,k),lp(14,34,k),lp(.04,.13,k),lp(.04,.13,k),(10,-4,.15));ctl(DYE=.22*k);sea_update(t);it=chain(f,t,7.*(1-eio(k_(f,957,979))))
    for i,(x,y) in enumerate(NINE):xx=1.4+x*.9-(1.1 if i!=6 else 0);yy=y+14.;z=surf(xx,yy,t);it.append((BK["tread",NAMES[i%6]][int(t*2.5+i)%6],(xx,yy,z-.36),.3*math.sin(i)))
    pool(it);cam(vl((11.5,14.5,1.45),(5.5,-19.,15.5),k),vl((13.3,16.8,.6),(9.2,24.,0),k),lp(44,27,k),0,.25,f)
def s25(f):
    t=72.+(f-1001)/30;evening();crowd_on(False);focus(1,30,.016,.016,(1,30,.3));sea_update(t,False);a=who("G3");b=who("F2");m=V(1,30,.34);gr=eo(k_(f,1011,1015),2);ap=eio(k_(f,999,1012))
    a.o.scale=(1.06,)*3;a.sc=1.06;b.sc=.62;b.o.scale=(.62,)*3
    ta=m+V(.0,-.055-.24*(1-ap),.022+.08*(1-ap));tb=m+V(0,.015+.10*(1-ap),-.005-.03*(1-ap));hA=ta+V(.16,-.62,-.42);hB=tb+V(.12,.40,-.24)
    PA=a.reach({**legs((0,5),(0,5)),**DOWN},"R",ta,(.3,0,-1),hA,heading=-90);PB=b.reach({**legs((0,5),(0,5)),**DOWN},"L",tb,(.3,0,-1),hB,heading=-90);PA={**PA,**fist(.10+.70*gr,"R")};PB={**PB,**fist(.10+.45*gr,"L")};a.set(PA,hA,heading=-90);b.set(PB,hB,heading=-90)
    r=np.random.default_rng(5);drops([(t-((f+i*7)%23)/30,1+r.uniform(-.05,.05),30+r.uniform(-.3,.2),.33,0,0,0,.12,6,.006) for i in range(7)],t);u=eio(k_(f,1001,1030));cam((-.50+.10*u,29.84,.62),(1,30+.0,.34),lp(66,72,u),0,.5,f,.2*cl(1-abs(f-1014)/4))
    for p,s_ in((a,1.02),(b,1.0)):pass
def s26(f):
    u=eio(k_(f,1034,1096));t=19.4+(f-1036)/30;day(1.);crowd_on(False);focus(0,16,.07,.07,(0,-4,.06));sea_update(t);cam((lp(-8.5,0,u),lp(-15,-8.5,u),lp(2.0,2.6,u)),(lp(-1.5,0,u),lp(26,24,u),lp(1.8,.4,u)),28,0,.25,f)
def s27(f):
    u=k_(f,1099,1117);k=ei(u,1.7);t=lp(19.4+64/30,9.2+1117/30-1116/30,1.) if 0 else 9.2+(f-1116)/30;day(1-u);crowd_on(f>=1105);focus(0,lp(16,30,k),lp(.07,.22,k),lp(.07,.22,k),(0,lp(-4,-10,k),lp(.06,.3,k)));sea_update(t if f>1103 else 19.4+(f-1036)/30);a=V(0,-8.5,2.6);b=DIVE0[0];loc=V(0,lp(a.y,b.y,k),lp(a.z,b.z,u**2.1));look=V(0,24,.4).lerp(DIVE0[1],k);cam(loc,look,lp(28,24,k),0,0,f)
SHOTS=[(1,42,s01),(43,61,s02),(62,81,s03),(82,138,s04),(139,172,s05),(173,207,s06),(208,264,s07),(265,307,s08),(308,395,s09),(396,433,s10),(434,465,s11),(466,498,s12),(499,533,s13),(534,561,s14),(562,604,s15),(605,631,s16),(632,669,s17),(670,726,s18),(727,786,s19),(787,849,s20),(850,899,s21),(900,933,s22),(934,958,s23),(959,1000,s24),(1001,1035,s25),(1036,1099,s26),(1100,1117,s27)]
SB=0.
T2=T5=0.
def find_break():
    """sea times: SB = a crest breaks at the beach on the left bar (f273); T2 = the shallows in front of you are clear of foam; T5 = crests break on both bars while the gap stays flat"""
    global SB,T2,T5
    W.BOOST[0]=2.3;ts=np.arange(20,20+W.T,.05);SB=float(ts[int(np.argmax([surf(X8,7.5,t) for t in ts]))]);W.BOOST[0]=1.
    x,y=np.meshgrid(np.linspace(-1.5,1.5,25),np.linspace(.8,9,60));c=[]
    for t in ts:
        v=0
        for d in(1.5,2.0,2.5,3.0):q=W.sea(x,y,t+d);v+=q[1].mean()+np.clip(.6-q[2],0,1).mean()
        c.append(v)
    T2=float(ts[int(np.argmin(c))])
    x,y=np.meshgrid(np.r_[np.linspace(-26,-13,20),np.linspace(13,26,20)],np.linspace(36,54,60));x3,y3=np.meshgrid(np.linspace(-4,4,20),np.linspace(1,14,60));T5=float(ts[int(np.argmax([W.sea(x,y,t+.9)[1].mean()-1.6*sum(W.sea(x3,y3,t+d)[1].mean()+.5*np.clip(.6-W.sea(x3,y3,t+d)[2],0,1).mean() for d in(.3,.8,1.1)) for t in ts]))]);return SB,T2,T5
def go(f):
    clear();fn=next(s[2] for s in SHOTS if s[0]-.5<=f<s[1]+.5)
    if fn not in(s19,s20,s21,s22,s24):pool([])
    for n,s_ in(("G3",1.02),("F2",1.0)):
        if fn is not s25 and abs(PP[n].sc-s_)>1e-6:PP[n].sc=s_;PP[n].o.scale=(s_,)*3
    fn(f);F["f"]=f
