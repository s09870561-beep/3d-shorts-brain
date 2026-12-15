for n_,v_ in(("fr",.20),("fg",.016),("fb",.018),("fd",22.),("f0",8.)): P(n_,v_)
# hero cell (f256): opened wide on the wood, stretched, cannot close
HA=pi+.02; HZ=9.; wp=tower_p(np.array([HA]),np.array([HZ]))[0]; wp[0]=-(tower_r(np.array([HA]),np.array([HZ]))[0]); O_=np.array([wp[0],wp[1],HZ])
def hero_sdf(p,seed=3,open_=1.):
    """round body, and a thin film that creeps over every ridge of the wood (height above the wood = dw)"""
    q=p-O_; dw=wood_d(p); body=sd_ell(q,(-1.20,.0,.05),(1.06,.98,1.06)); neck=sd_ell(q,(-.40,0,0),(.78,1.12,1.22)); d=smin(body,neck,.35); rg=np.random.default_rng(seed); y,z=q[...,1],q[...,2]; s2=np.sqrt((y/1.0)**2+(z/1.12)**2)-1.42; P2=np.stack([y,z],-1)
    for i in range(12):
        a=2*pi*(i+.5)/12+rg.normal(0,.14); L_=open_*rg.uniform(1.75,2.45); L_=1.45+(L_-1.45)*abs(cos(a))**.7; w0=rg.uniform(.28,.42); bd=rg.normal(0,.35); pr=None
        for k in range(8):
            t=k/7; ang_=a+bd*t*t; c_=np.array([cos(ang_),sin(ang_)*1.08])*(.7+(L_-.7)*t)
            if pr is not None:
                wa=w0*(1-.86*(t-.07))+.07*exp(-((t-1.)/.10)**2); dd=c_-pr; u=np.clip(((P2-pr)@dd)/(dd@dd),0,1); s2=smin(s2,np.sqrt(((P2-pr-u[...,None]*dd)**2).sum(-1))-wa,.40)
            pr=c_
    th_=.17*np.clip(-s2/.50,0,1)**.6+.085*np.exp(-((s2+.10)/.07)**2)+.015; film=smax(s2,dw-th_,.07); d=smin(d,film,.38); w=ns(q.reshape(-1,3),2.6,1.).reshape(d.shape)*.045+ns(q.reshape(-1,3),6.,4.).reshape(d.shape)*.016*sstep(dw,.25,.7); d=d+w; cup=sd_ell(q,(-.05,0,0),(.50,.55,.62)); d=smax(d,-cup,.12); return smax(d,.02-dw,.05)
h_=.030; lo=O_+np.array([-2.5,-3.1,-3.3]); hi=O_+np.array([1.2,3.1,3.3]); G3=grid3(lo,hi,h_); Fh=hero_sdf(G3); v,f=surface_nets(Fh,lo,h_); v=relax(v,f,18); HER=remesh_obj("HERO",v,f,JELH,"03_Cells"); attrf(HER.data,"rp",(v-O_)*.5,"FLOAT_VECTOR"); print("hero",len(v),"normal check",HER.data.polygons[0].normal[:])
HC=O_+np.array([-1.22,0,.05]); nuclei("HERO_nuc",HC[None],np.array([1.0]),rotm(np.random.default_rng(2),1),NUCH,5,1.05); grains("HERO_gr",HC[None],np.array([1.0]),90,GRNH,4,.35,.88,.034)
# crowd on the wood and below, all pressing on each other
rg=np.random.default_rng(12); C=[];Rr=[]
ex=[(HC,1.25),(O_+np.array([-.3,0,0]),2.05)]
CP=O_+np.array([-4.9,-7.2,.9])
def tryadd(c,r,gap=.86):
    u=(HC-CP); L2=np.linalg.norm(u); u=u/L2; w=c-CP; t=w@u; off=np.linalg.norm(w-t*u)
    if t<L2+.6 and off<(1.0+.42*max(t,0)*.62) : return
    if t<3.2: return
    for c2,r2 in ex:
        if np.linalg.norm(c-c2)<(r+r2)*.98: return
    for c2,r2 in zip(C,Rr):
        if np.linalg.norm(c-c2)<(r+r2)*gap: return
    C.append(c); Rr.append(r)
for _ in range(5000):
    if len(C)>190: break
    a=pi+rg.normal(0,.30); z=rg.uniform(0,26) if rg.random()<.6 else abs(rg.normal(0,3.6)); r=rg.uniform(.62,.86); s=tower_p(np.array([a]),np.array([z]))[0]; o=np.array([cos(a),sin(a)*.8,0]); dens=np.clip(1.1-z/22,.12,1)*(.35 if abs(z-HZ)<4.5 and a>pi else 1.)
    if rg.random()<dens: tryadd(s+o*(r*.80+(rg.random()<.22)*1.25*(z<8)),r)
C=np.array(C); Rr=np.array(Rr); RT=crowd_mesh("CROWD",C,Rr,4,5); nuclei("CROWD_nuc",C,Rr,RT,NUC,3); grains("CROWD_gr",C,Rr,16,GRN,9); print("crowd",len(C))
for i in range(26):
    g=np.random.default_rng(200+i); t=np.linspace(-.5,.5,70); y0=g.uniform(6,46); x0=g.uniform(-34,-2); z0=g.uniform(-6,30); a=g.uniform(0,pi); L_=g.uniform(30,70); b=g.normal(0,.5); strand(f"str{i}",np.stack([x0+cos(a)*L_*t+1.5*np.sin(t*9+i),y0+.35*sin(a)*L_*t,z0+sin(b)*L_*t+2.*np.sin(t*7+2*i)+8*t*t],-1),g.uniform(.35,1.5))
x_,y_=np.meshgrid(np.linspace(-60,30,300),np.linspace(-30,60,300)); zf=1.1*ns(np.stack([x_,y_,x_*0],-1).reshape(-1,3),.16).reshape(x_.shape)+.5*ns(np.stack([x_,y_,x_*0],-1).reshape(-1,3),.55,2.).reshape(x_.shape)-.3; FLO=nmesh("FLOOR2",np.stack([x_,y_,zf],-1).reshape(-1,3),grid_faces(300,300),STR,"03_Cells"); attrf(FLO.data,"cuv",np.stack([x_*.25,y_,x_*0],-1).reshape(-1,3),"FLOAT_VECTOR")
def plight(nm,loc,e,col_,rad):
    o=D.objects.get(nm)
    if not o: l=D.lights.new(nm,"POINT"); o=D.objects.new(nm,l); link(o,"07_Camera_Light")
    o.location=loc; o.data.energy=e; o.data.color=col_; o.data.shadow_soft_size=rad; return o
for n_ in("CROWD","HERO","HERO_gr","CROWD_gr"): D.objects[n_].visible_shadow=False
for s_ in("KEY","RIM"): pass
show("03_Cells"); world((.20,.016,.018),.24,(1.,.62,.60)); P("bgk",1.); sun("KEY",(-.80,-.05,.80),2.9,(1,.84,.72),6); sun("FILL",(-.2,-.9,.1),.35,(.7,.8,1),30,False); sun("RIM",(-.35,.90,.25),4.2,(1.,.55,.42),8,True)
plight("HEROGLOW",HC+np.array([.4,-.2,-.2]),34,(.06,.38,1.),.5)
cp=V(O_)+V((-4.9,-7.2,.9)); tg=V(O_)+V((-.55,0,.15)); cam(cp,tg,40,(cp-V(HC)).length-.5,1.8)
