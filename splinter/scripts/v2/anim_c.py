# C part 2: frames 194-701. Crowd, bleach, melting strands, hero, cream, camera.
gc=np.random.default_rng(21); ang=pi+gc.normal(0,.50,NR); climb=np.zeros(NR,bool); climb[:250]=True; hgt_=np.where(gc.random(NR)<.50,gc.exponential(13.,NR),gc.uniform(4,120,NR))+.8; dur=gc.uniform(28,40,NR); size=gc.uniform(.62,.86,NR); ph=gc.uniform(0,6.3,NR); sy=gc.uniform(-26,26,NR); t0=gc.uniform(212,252,NR); t0[:150]=gc.uniform(212,226,150); t0[300:380]=gc.uniform(210,222,80); sx=np.full(NR,VX+VR*.7); ring=22.+np.abs(gc.normal(0,1,NR))*5.5+1.; lane=gc.uniform(-.8,.8,NR)
die=563+gc.random(NR)**.8*38; rt_=np.concatenate([die,np.sort(560+gc.random(NC)**.75*50)]); sl_=np.argsort(np.argsort(rt_)); EX2=CXYZ[sl_]; RSZ=np.concatenate([size,bsz[sl_][NR:]]); rz=np.concatenate([np.zeros(NR),gc.uniform(38,72,NC)]); rr0=gc.uniform(0,6.3,(NCELL,3)); rv_=gc.normal(0,.09,(NCELL,3)); GRV=.06
def sepa(P_,R_,act,hc=None,hr=1.5,it=16,f=0,hv=None):
    """neighbours push each other apart instead of overlapping"""
    i=np.where(act)[0]; p=P_[i].copy(); rr=R_[i]; S2=(rr[:,None]+rr[None])*1.0
    for _ in range(it):
        d=p[:,None]-p[None]; L=np.sqrt((d**2).sum(-1))+1e-6; ov=np.clip(S2-L,0,None); np.fill_diagonal(ov,0); p=p+np.clip((d/L[...,None]*(ov*.42)[...,None]).sum(1),-.4,.4)
        if hc is not None: d=p-hc; L=np.linalg.norm(d,axis=1)[:,None]+1e-6; p=p+d/L*np.clip(hr+rr[:,None]*.95-L,0,None)
        if hv is not None: p=view_cut(p,hv,f)
        dw=wood_d(p); rad=p*np.array([1,1.2,0]); rad/=np.linalg.norm(rad,axis=1)[:,None]+1e-9; p=p+rad*np.clip(rr*.80-dw,0,None)[:,None]; p[:,2]=np.maximum(p[:,2],floor_z(p[:,0],p[:,1])+rr*.75)
    P_[i]=p; return P_
def crowd(f):
    t=np.clip((f-t0)/dur,0,1); e=t*t*(3-2*t); rx=np.cos(ang); ry=np.sin(ang)*.8; pr=tower_p(ang,np.full(NR,1.)); tx=np.where(climb,pr[:,0]+rx*.6,rx*ring*1.06); ty=np.where(climb,pr[:,1]+ry*.6,ry*ring*1.06); x=sx+(tx-sx)*e; y=sy+(ty-sy)*e+3.*lane*np.sin(pi*e); hop=.75*np.abs(np.sin(e*9+ph))*(1-np.abs(2*e-1)); z=floor_z(x,y)+.75*size+hop; z=np.where(t<.16,lerp(VZ-3.+3*np.sin(ph),z,sstep(t,0,.16)),z)
    cl=np.clip((f-(t0+dur))/72.,0,1)**.8; hz=1.+hgt_*cl+.15*np.sin(f*.12+ph); a_=ang+.06*np.sin(ph+f*.013)*cl; c_=HA+.10; d_=a_-c_; wf=1-ss(f,276,300)+ss(f,351,364); a_=c_+np.where(d_<0,-1,1)*(np.abs(d_)+np.clip(.34-np.abs(d_),0,None)*np.exp(-((hz-HZ)/3.2)**2)*wf); pw=tower_p(a_,hz); ux,uy=np.cos(a_),np.sin(a_)*.8; on=climb&(t>=1); P_=np.stack([x,y,z],-1); P_[on]=(pw+np.stack([ux,uy,ux*0],-1)*(size*.80)[:,None])[on]; sq=np.sin(f*.28+ph)*.06; S3=np.stack([size*(1+.16*(t>0)*(t<1)+sq),size*(1-.04-sq*.5),size*(1-.05-sq*.5)],-1); S3[on]=np.stack([size*.86,size*(1.05+sq),size*(1.06-sq)],-1)[on]; roll=np.stack([0*ph,e*9+ph,np.arctan2(ty-sy,tx-sx)],-1); roll[on]=np.stack([ph+.1*np.sin(f*.05+ph),ph*.7,ang],-1)[on]; S3*=sstep(f-t0,-1,4)[:,None]; return P_,roll,S3,on
def view_cut(P_,hc,f):
    """nobody stands between the lens and the hero in the close shots"""
    k=ss(f,216,224)*(1-ss(f,270,276))+ss(f,352,360)*(1-ss(f,466,478))+ss(f,538,546)*(1-ss(f,570,580))
    if k<=0: return P_
    c=np.array(RIG.location); u=hc-c; L=np.linalg.norm(u); u/=L; w=P_-c; t=w@u; off=w-t[:,None]*u; o=np.linalg.norm(off,axis=1)+1e-6; need=(.95+lerp(1.35,2.2,ss(f,240,250))*np.clip(t,0,L)/L)*(1-sstep(t,L+.2,L+1.6))*(t>-2); return P_+off/o[:,None]*(np.clip(need-o,0,None)*k)[:,None]
def cells(f,hc):
    P0,R0,S0,on=crowd(min(f,556)); act=(S0[:,0]>.05)&(t0+2<min(f,556)); P0=P0+OFFS[int(np.clip(round(min(f,556)),F0_,F1_))-F0_]; n=NCELL; pos=np.zeros((n,3)); pos[:NR]=view_cut(P0,hc,f); rot=rr0.copy(); rot[:NR]=R0; scl=np.ones((n,3))*RSZ[:,None]; scl[:NR]=S0; scl[NR:]*=(f>=rt_[NR:]-1)[:,None]; glow=np.zeros(n); dead=np.zeros(n)
    sw=ss(f,374,392)*(f<411)+(1-ss(f,411,425))*(f>=411); glow[:NR]=sw*(1.1 if f>=411 else .60+.35*np.sin(min(f,399)*.5+ph)*ss(f,388,396)); scl[:NR]*=1+.10*ss(f,372,399)*(f<411)-.06*(f>=411)*(1-ss(f,430,470)); lun=ss(f,407,411)*(1-ss(f,413,424)); dr=-pos[:NR]*np.array([1,1.4,0]); dr/=np.linalg.norm(dr,axis=1)[:,None]+1e-6; pos[:NR]+=dr*(.7*lun*(~on))[:,None]
    if f>=546:
        tt=np.maximum(f-rt_,0.); dead=sstep(f-rt_,-7,6); s0=EX2+np.array([6.,0,0]); s0[:,2]=rz; s0[:NR]=pos[:NR]; fall=np.maximum(np.sqrt(2*np.maximum(s0[:,2]+1.-EX2[:,2],1.)/GRV),9.); u=np.clip(tt/fall,0,1); p=s0+(EX2-s0)*np.stack([u,u,u*u],-1); p[:,2]+=np.where(s0[:,2]<EX2[:,2]+2.5,3.*np.sin(pi*u),0); p[:,0]-=np.sin(pi*u)*(1-u)*2.4; bn=np.clip((tt-fall)/7.,0,1); p[:,2]+=.22*np.sin(pi*bn)*(tt>fall)*(1-bn); pos=np.where((tt>0)[:,None],p,s0); rot=rot+rv_*np.minimum(tt,fall+3)[:,None]; scl[:,2]*=1-.30*np.exp(-((tt-fall-1.5)/2.)**2)*(tt>0); k=sstep(f-rt_[:NR],0,12)[:,None]; scl[:NR]=scl[:NR]*(1-k)+bsz[sl_][:NR,None]*k
    if f>=677: k=ss(f,679,692); pos[:,2]-=1.0*k; scl=scl*(1-.35*k)*(f<694)
    return pos,rot,scl,glow,dead
# ---- bleach
ND_=1500; dv,df=ICO[2]; DC=D.collections.new("drop_shape"); DC.use_fake_user=True; q=NT("Bleach"); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.4; q.fin(fog(q,q.bsdf(col=(.20,.58,.10),rough=.08,spec=.7,coat=.5,coatr=.05,ec=(.22,1.,.10),es=q.mr(lw.outputs[1],0,1,.15,.60)))); BLE=q.m; o=nmesh("drop",dv,df,BLE,"08_Asset_Anchors"); unlink_to(o,DC); DRP=instancer("BLEACH",ND_,DC); di_=gc.integers(0,250,ND_); di_[:260]=-1; dspd=gc.uniform(5,12,ND_); doff=gc.normal(0,1,(ND_,3)); dsz_=.05+.20*gc.random(ND_)**2.4; dth=gc.normal(0,.10,ND_); dh=gc.normal(0,1,ND_)*2.2
def bleach(f,hc):
    DRP.hide_render=not 411<=f<=484
    if DRP.hide_render: return
    P0=np.vstack([crowd(411)[0],O_[None]+np.array([[-1.3,0,-.5]])]); aa=np.append(ang,HA)[di_]+dth; s=P0[di_]+doff*.3; zt=np.maximum(P0[di_,2]+dh,.6); tg=tower_p(aa,zt); u=np.clip((f-411)/dspd,0,1); p=s+(tg-s)*u[:,None]; p[:,2]+=np.sin(pi*u)*(1.2+.6*doff[:,2]); done=u>=1; run=np.maximum(f-411-dspd,0)**1.25*(.035+.16*dsz_); w_=tower_p(aa,np.maximum(zt-run,.1)); p=np.where(done[:,None],w_,p); sz=dsz_*(1-np.clip((f-446-80*dsz_)/12.,0,1)); S3=np.stack([sz,sz,sz],-1); S3[done]*=np.array([.45,.95,1.9]); seti(DRP,p,np.stack([aa*0,aa*0,aa],-1),S3)
# ---- flesh strands that melt (S08): pale against dark, round torn ends
MC=np.array([-14.,-34.]); NK,nr_,ns2=17,130,20; gd=np.random.default_rng(14); kx=np.sort(gd.uniform(-9,9,NK)); ky=gd.uniform(-3,9,NK); kr=gd.uniform(.40,1.05,NK); ksn=gd.uniform(.35,.6,NK); kt0=502+gd.random(NK)*20; klean=gd.uniform(-3,3,NK); kx[8],ky[8],kr[8],ksn[8],kt0[8],klean[8]=.2,-4.2,1.0,.47,496,.6; kr=kr*.62; kr[8]=.92; kph=gd.uniform(0,6.3,(NK,4)); ktop=20.
q=NT("Cord"); m=q.attr("melt"); st=q.noise(q.mp(q.attr("cuv","Vector"),sc=(3.2,.16,1)),1.6,3); c=q.mix(q.mr(st,.38,.62),(.62,.30,.24),(.86,.66,.54)); c=q.mix(m,c,q.mix(st,(.72,.36,.16),(.84,.58,.30))); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; q.fin(fog(q,q.bsdf(col=c,rough=q.mr(m,0,1,.42,.14),spec=.55,nrm=q.bump(st,q.mr(m,0,1,.8,.10),.3),ec=(1.,.52,.30),es=q.f("ADD",.03,q.f("MULTIPLY",q.f("POWER",lw.outputs[1],2.),.40)),coat=m,coatr=.06),.6))
CORD=nmesh("CORDS",np.zeros((NK*nr_*ns2,3)),np.vstack([grid_faces(nr_,ns2,True)+k*nr_*ns2 for k in range(NK)]),q.m,"03_Cells"); _s=np.linspace(0,1,nr_); _b=2*pi*np.arange(ns2)/ns2; attrf(CORD.data,"cuv",np.stack([np.broadcast_to(np.abs(_b-pi)[None,None,:],(NK,nr_,ns2))+np.arange(NK)[:,None,None]*9.,np.broadcast_to(_s[None,:,None]*34,(NK,nr_,ns2)),np.zeros((NK,nr_,ns2))],-1).reshape(-1,3),"FLOAT_VECTOR"); attrf(CORD.data,"melt",np.zeros(NK*nr_*ns2))
GD=nmesh("GREEN_DROP",ICO[4][0],ICO[4][1],BLE,"03_Cells"); _sg=ksn[8]-1.3/(ktop+1.5); NG8=np.array([-.62,-.785]); AX8=np.array([MC[0]+kx[8]+klean[8]*(_sg-.5)+.5*np.sin(_sg*5+kph[8,2]),MC[1]+ky[8]+.5*np.sin(_sg*4+kph[8,3])]); R8=kr[8]*(1+.14*np.sin(_sg*13+kph[8,0])+.07*np.sin(_sg*29+kph[8,1])); GTOP=np.array([*(AX8+NG8*(R8+.30)),ktop-_sg*(ktop+1.5)]); DA_=O_+np.array([-1.,-1.9,-1.4]); DB_=np.array([AX8[0]-6.5,AX8[1]+3.,0])
def dpos(f):
    """falls in an arc from the wood, past the open side, onto the lens side of the strand"""
    t=min(1,max(0,(f-466)/27.)); b=t**1.1; p=(1-b)**2*DA_+2*b*(1-b)*DB_+b*b*GTOP; p[2]=DA_[2]+(GTOP[2]-DA_[2])*t+5.5*sin(pi*t)*(1-.3*t); return p
CA_=O_+np.array([-7.9,-11.2,1.]); CB_=GTOP+np.array([-4.2,-17.,.8]); _gp=np.random.default_rng(5)
def _clear(x,y):
    """no strand in the way of the drop, the lens or the line between them"""
    for f in range(466,512,2):
        c=(CA_+(CB_-CA_)*ss(f,462,500))[:2]; d=dpos(f)[:2]; q=np.array([x,y]); u=d-c; t=np.clip((q-c)@u/(u@u),0,1)
        if np.linalg.norm(q-c-t*u)<(2.5 if f<494 else lerp(2.8,1.9,t)): return False
    return True
for k in range(NK):
    if k==8: continue
    for _ in range(4000):
        x,y=MC[0]+_gp.uniform(-11,13),MC[1]+_gp.uniform(-2.5,13)
        if _clear(x,y) and all(np.hypot(x-MC[0]-kx[m],y-MC[1]-ky[m])>1.7 for m in [8,*range(k)] if m<k or m==8): kx[k],ky[k]=x-MC[0],y-MC[1]; break
    else: print("strand",k,"has no free place"); ky[k]=40.; kx[k]=k
klean[[k for k in range(NK) if k!=8]]*=.55
def cords(f):
    CORD.hide_render=not 462<=f<=562
    if CORD.hide_render: return
    s=_s[None,:]; g=np.clip((f-kt0)/26.,0,2.)[:,None]; sn=ksn[:,None]; G_=lambda c,w:np.exp(-((s-c)/w)**2); lump=1+.14*np.sin(s*13+kph[:,:1])+.07*np.sin(s*29+kph[:,1:2]); waist=np.clip(g*1.08,0,1)**1.5; snap=np.clip((g-.92)/.30,0,1); cut=sn+.06*np.minimum(g,1); d=s-cut; rad=lump*(1-.90*waist*G_(cut,.11))+.55*waist*G_(cut-.085,.040)+.65*waist*G_(cut+.10,.050); rad=np.where(snap>0,rad*np.clip(np.abs(d)/(.035+.02*snap),0,1)**.5,rad); rad=np.maximum(rad,.012)*kr[:,None]
    z=ktop-s*(ktop+1.5); z=z-g*1.2*np.sin(pi*s)-np.where(d<0,1.6*snap*np.clip(s/cut,0,1)**3,0)-np.where(d>=0,5.5*snap*(1+.6*np.clip(g-1.2,0,1))*(1-(s-cut)/(1-cut)),0); z=np.maximum(z,-1.3)-24*ss(f,534,554)**1.6; z[:,0]+=30.; cx_=MC[0]+kx[:,None]+klean[:,None]*(s-.5)+.5*np.sin(s*5+kph[:,2:3]); cy_=MC[1]+ky[:,None]+.5*np.sin(s*4+kph[:,3:4]); ob=1+.10*np.cos(2*_b+kph[:,:1,None])
    setv(CORD,np.stack([cx_[...,None]+rad[...,None]*ob*np.cos(_b),cy_[...,None]+rad[...,None]*ob*np.sin(_b),np.broadcast_to(z[...,None],(NK,nr_,ns2))],-1).reshape(-1,3)); attrf(CORD.data,"melt",np.repeat(np.clip(g*(.25+1.2*G_(cut,.22)),0,1),ns2,axis=1).ravel())
def gdrop(f,hc):
    """one green drop: from the wood down to the pale strand"""
    GD.hide_render=not 458<=f<=513
    if GD.hide_render: return
    p=dpos(f); k=ss(f,493,504); s=.50*ss(f,458,465); ab=ss(f,501,513); vl=dpos(f+.5)-dpos(f-.5); L_=np.linalg.norm(vl); u=vl/(L_+1e-9) if L_>.01 else np.array([0,0,-1.]); v0=ICO[4][0]; ax=-(v0@u); tl=np.clip(ax,0,1); m=min(1.,L_*1.1)*ss(f,466,470)*(1-ss(f,491,494)); wb=1+.06*sin(f*1.1)*m; al=np.outer(v0@u,u); q_=(v0-al)*((1-.38*m*tl**2)*wb)[:,None]+al*(1+.50*m*tl)[:,None]; q_=q_*(1+.05*ns(v0,1.6,f*.05))[:,None]          # falls as a real drop with a tail, lands, flattens against the strand and soaks in
    e1=np.array([-NG8[1],NG8[0],0]); e2=np.array([NG8[0],NG8[1],0]); z_=q_[:,2]; w_=1-.42*k*np.clip(z_,0,1.2); q_=np.outer((q_@e1)*s*(1+.12*k)*(1-.30*ab)*w_,e1)+np.outer((q_@e2)*s*(1-.50*k)*(1-.80*ab)*w_,e2)+np.outer(z_*s*(1+.95*k+.5*k*np.clip(z_,0,1))*(1-.2*ab),[0,0,1.]); setv(GD,q_+p-e2*(.14*k+.22*ab)+np.array([0,0,-.75*k-.5*ab]))
# ---- cream: the bodies run together
npf=240; gx_=np.linspace(-1,1,npf); Hx,Hy=np.meshgrid(PX+27*gx_,PY+27*gx_); H0=floor_z(Hx,Hy)-.4; st_=54./(npf-1)
for (x,y,z),r_ in zip(CXYZ,bsz):
    i0,i1=int(max(0,(x-PX+27-r_)/st_)),int(min(npf,(x-PX+27+r_)/st_+2)); j0,j1=int(max(0,(y-PY+27-r_)/st_)),int(min(npf,(y-PY+27+r_)/st_+2)); d2=(Hx[j0:j1,i0:i1]-x)**2+(Hy[j0:j1,i0:i1]-y)**2; H0[j0:j1,i0:i1]=np.maximum(H0[j0:j1,i0:i1],np.where(d2<r_*r_,z+np.sqrt(np.maximum(r_*r_-d2,0)*.9),-9))
def blur(a,n):
    for _ in range(n): p=np.pad(a,1,mode="edge"); a=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+2*a)/6
    return a
HL=[H0,blur(H0,4),blur(H0,18),blur(H0,70),blur(H0,260)]; q=NT("Cream_C"); p=q.tc("Object"); n1=q.noise(p,.30,3,dist=.6); v=q.mr(q.vor(p,.9,"SMOOTH_F1"),.15,.6); c=q.mix(q.mr(n1,.35,.68),(.84,.67,.32),(.77,.51,.16)); b=q.n("ShaderNodeBsdfPrincipled"); b.subsurface_method="BURLEY"
for k_,v_ in(("Base Color",c),("Roughness",.17),("Coat Weight",.6),("Coat Roughness",.06),("Subsurface Weight",.8),("Subsurface Radius",(1.,.62,.26)),("Subsurface Scale",.8),("Normal",q.bump(q.f("ADD",q.f("MULTIPLY",v,-1.),n1),.25,.3))): q.put(b.inputs[k_],v_)
q.fin(fog(q,b.outputs[0],.4)); PIL=nmesh("CREAM",np.stack([Hx,Hy,H0],-1).reshape(-1,3),grid_faces(npf,npf),q.m,"03_Cells"); BUB=((-3,-3,1.3,1.,6),(-5.5,1.,.9,.7,9),(-1.5,-5,1.1,.8,11),(-6.5,-3.,.7,.5,7))
def cream(f):
    PIL.hide_render=f<676; u=max(0.,f-677); P("creamy",ss(f,676,683))
    if f<676: return
    L=min(3.99,u/5.); i=int(L); H=HL[i]*(1-(L-i))+HL[i+1]*(L-i); rim=sstep(np.hypot(Hx-PX,Hy-PY),26,17); up=.55*ss(f,677,684)+1.9*ss(f,684,705); wav=min(1,u/8.)*.35*np.sin(Hx*.55-u*.18)*np.sin(Hy*.5+u*.15); bb=0.
    for bx,by,r_,h_,d_ in BUB:
        g=min(1.,max(0.,(u-d_)/7.))
        if 0<g and u<d_+13: bb=bb+h_*g*np.sqrt(np.clip(1-((Hx-HTOP[0]-bx)**2+(Hy-HTOP[1]-by)**2)/(r_*g)**2,0,1))
    setv(PIL,np.stack([Hx,Hy,H-.30*(1-ss(f,677,681))+(up+wav)*rim*.8+bb],-1).reshape(-1,3))
# ---- hero through the story
def hero(f):
    P("hero_dead",ss(f,550,556)); P("hero_glow",ss(f,367,391)*(1-ss(f,411,420))); P("hero_dim",ss(f,411,430)); onw=250<=f<566; HB.hide_render=onw; HN.hide_render=HG.hide_render=False
    if D.objects.get("HERO"): D.objects["HERO"].hide_render=not onw
    if f<250:
        wx=VX+VR; k=ss(f,196,208); st=np.array([wx-1.3+2.6*k,-.2,VZ-1.0]); e=0.
        if f<208: c=st; q_=np.array([1.30-.2*k,.55+.40*k**2,.55+.40*k**2])
        else:
            pop=min(1,(f-208)/9.); g0=np.array([wx+3.4,-.4,fz1(wx+3.4,-.4)+1.0]); c=st*(1-pop)+g0*pop; c[2]=lerp(st[2],g0[2],pop**2)+.8*sin(pi*pop); e=ss(f,221,250); tg=O_+np.array([-1.25,0,.05]); c=c+(tg-c)*e
            if e>0: c[2]=lerp(fz1(c[0],c[1])+1.0+.9*abs(sin(e*11)),tg[2],ss(f,240,250))
            b=.16*exp(-(f-217)/5.)*cos((f-217)*.9) if f>=217 else 0.; s_2=.18*sin(pi*e); q_=np.array([1+s_2-b*.4+.15*(1-pop),1-.5*s_2-b*.4,1-.5*s_2+b])
        ball(c,q_,f); hero_inside(c,q_,0.,f,spin=e*5.); return c
    if onw:
        op=.25+.80*ss(f,250,256)-.05*ss(f,258,262)+.06*sin(f*.55)*(256<f<270)-.45*ss(f,262,276); op=op if f<556 else lerp(op,.15,ss(f,556,566)); ga=ss(f,367,391)*(1-ss(f,411,416)); bu=1.2*ga-1.0*ss(f,410,412)*(1-ss(f,412,424)); c=hero_mesh(op,.55*ss(f,262,276),399 if 399<=f<=406 else f,bu,ss(f,425,445)); hero_inside(c,(1+.06*bu,)*3,ga,399 if 399<=f<=406 else f); D.objects["HERO"].hide_render=False; return c
    if f<612: u=min(1.,(f-566)/26.); c=O_+np.array([-1.3,0,-.85])+np.array([-4.*u,-.6*u,-9.*u*u]); q_=np.array([1,1,1.]); sp=u*2
    else: u=min(1.,max(0,(f-624)/19.)); c=HTOP+np.array([5.5*(1-u),1.5*(1-u),15.*(1-u*u)]); b=ss(f,643,645)*(1-ss(f,645,655)); q_=np.array([1.05+.10*b,1.05+.10*b,.82-.22*b]); sp=(1-u)*3          # it lands last, on top of the others
    m=ss(f,675,686); c=c-np.array([0,0,1.9*m]); ball(c,q_*(1-.2*m),566,1.3); hero_inside(c,q_*.95,0.,566,sp); HB.hide_render=HN.hide_render=HG.hide_render=(592<f<624) or f>=687; return c if f>=624 else HTOP if f>=612 else c
def vessel_c(f):
    VES.hide_render=f>345
    if f>345: return
    rad=VR+.25*np.sin(f*.35-Yv*.12)+.35*ns(np.stack([Th*VR,Yv,Yv*0],-1).reshape(-1,3),.35).reshape(Th.shape); x=VX+rad*np.cos(Th); z=VZ+rad*np.sin(Th); k=ss(f,194,206)*(1-ss(f,210,221)); d=np.hypot(Yv+.2,z-(VZ-1.)); x=x+sstep(np.cos(Th),.5,.9)*k*(1.1*np.exp(-((d-.95)/.45)**2)+.5*np.exp(-(d/2.)**2)); setv(VES,np.stack([x,Yv,z],-1).reshape(-1,3))
HCP=np.array([-4.9,-7.2,.9]); hx,hy,hz=O_; TT=lambda *a:tuple(float(x) for x in a); AT=lambda b,*d:tuple((np.array(b)+np.array(d)).tolist())
def hpos(f): e=ss(f,221,250); g0=np.array([VX+VR+3.4,-.4,fz1(VX+VR+3.4,-.4)+1.]); c=g0+(O_+np.array([-1.25,0,.05])-g0)*e; c[2]=fz1(c[0],c[1])+1.3; return c
KC=[(194,(-42.6,-8.2,7.6),(-48.9,-.2,6.2),38),(211,(-42.6,-8.2,7.6),(-48.5,-.2,5.95),38),(219,(-42.9,-8.4,7.2),AT(hpos(221),-.1,0,.5),38)]+[(f_,AT(hpos(f_),-x_,-7.4,2.6),AT(hpos(f_),o_,0,.6),38) for f_,x_,o_ in((225,-1.9,-.1),(230,1.,.35),(236,4.5,.6),(243,6.,.8))]+[(250,AT(O_+HCP,0,0,0),AT(O_,-.55,0,.15),40),(270,AT(O_+HCP,0,0,0),AT(O_,-.55,0,-.05),40),(296,(hx-9.5,-7.5,1.9),(hx+1.,-.4,8.),22),(328,(hx-10.,-8.2,1.7),(-11,-.5,24.5),18),(351,(hx-10.,-8.2,1.7),(-11,-.5,24.5),18),(366,AT(O_,-7.9,-11.2,1.),AT(O_,-.75,0,-.6),62),(462,AT(O_,-7.9,-11.2,1.),AT(O_,-.75,0,-.75),62),*[(f_,AT(O_+np.array([-7.9,-11.2,1.])+(GTOP+np.array([-4.2,-17.,.8])-O_-np.array([-7.9,-11.2,1.]))*ss(f_,462,500),0,0,0),AT(dpos(f_),.3,0,-.6),62) for f_ in(474,482,490)],(500,AT(GTOP,-4.2,-17.,.8),AT(GTOP,.4,0,-1.2),62),(533,AT(GTOP,-4.2,-17.,.8),AT(GTOP,.4,0,-1.4),62),(549,AT(O_,-9.5,-13.5,.6),AT(O_,-.75,0,-.8),62),(569,AT(O_,-9.5,-13.5,.6),AT(O_,-.75,0,-.8),62),(600,(-73,-31,9.),(-27,-1.5,17.),28),(613,(-73,-31,9.),(-27,-1.5,17.),28),(655,AT(HTOP,-12.5,-11.5,4.2),AT(HTOP,0,0,-.9),50),(690,AT(HTOP,-12.5,-11.5,4.2),AT(HTOP,0,0,-.9),50),(701,AT(HTOP,-2.2,-2.0,2.2),AT(HTOP,-.9,-.8,-2.4),50)]
def view_c(f):
    show("03_Cells"); sh=shake(f,411,.22,10)+shake(f,252,.06,7)+shake(f,208,.08,6); v=spline(f,[(k[0],(*k[1],*k[2],k[3])) for k in KC]); p,t=V(v[:3])+sh,V(v[3:6])+sh*.6; RIG.location=p; fz=399 if 399<=f<=406 else f
    wobble(fz); hc=hero(f); seti(CEL,*cells(fz,hc)); bleach(f,hc); cords(f); gdrop(f,hc); cream(f); vessel_c(f); P("wet",ss(f,413,418)*(1-ss(f,444,466)))
    sky=ss(f,276,310)*(1-ss(f,351,364)); P("win",.95*(ss(f,284,320)*(1-ss(f,352,366))+ss(f,566,585)*(f<660))); gk=ss(f,409,413)*(1-ss(f,418,452)); dk=ss(f,470,498)*(1-ss(f,536,548)); pit=ss(f,590,650); cr=ss(f,677,690); a=V((.20,.016,.018)).lerp(V((.34,.050,.045)),sky).lerp(V((.035,.005,.010)),.85*dk).lerp(V((.085,.014,.022)),pit).lerp(V((.05,.16,.035)),.75*gk); P("fr",a[0]); P("fg",a[1]); P("fb",a[2]); wide=ss(f,272,296)*(1-ss(f,352,364))+ss(f,570,600)*(1-ss(f,614,655)); P("fd",lerp(22.,70.,wide)); P("f0",lerp(9.,14.,wide)+8*dk+6*pit+5*ss(f,352,366)*(f<470)); world(tuple(a),lerp(.24,.30,cr)*(1-.72*dk),(1.,.62,.60))
    sun("KEY",(-.80,-.05 if f<470 else -.25,.80),lerp(lerp(2.9,1.1,dk),2.2,pit)+.9*cr,(1,.84,.72),6); sun("FILL",(-.2,-.9,.1),(.35+.3*pit)*(1-.8*dk),(.7,.8,1),30,False); sun("RIM",(-.35,.90,.25),4.2*(1-.4*pit)+3.*dk,(1.,.55,.42) if pit<.5 else (.75,.65,.85),8,False)
    plight("HEROGLOW",hc+np.array([.4,-.2,-.2]),34*(1-ss(f,550,556))*(1-.5*ss(f,411,430)),(.06,.38,1.),.5); plight("GREEN",O_+np.array([-2.5,-1.5,0]),220*gk+60*ss(f,374,391)*(f<411),(.25,1.,.12),1.)
    fo=22. if 276<f<352 or 575<=f<612 else (p-(V(GTOP) if 480<f<540 else V(hc))).length-.5; cam(p,t,float(v[6]),fo,float(np.interp(f,[194,221,250,270,296,351,366,570,600,613,655],[4,4,1.8,1.8,12,12,2.6,2.6,12,12,3.])))
# ---- crowd baked as one continuous simulation: every cell keeps its push from the frame before, so nobody overlaps and nobody jitters
F0_,F1_=208,556
def bake():
    import hashlib; h=hashlib.md5(open(S2_+"anim_c.py","rb").read()+open(S2_+"cells_c.py","rb").read()).hexdigest()[:10]; pth=TMP+f"v2/crowd_{h}.npy"
    if os.path.exists(pth): return np.load(pth)
    O2=np.zeros((F1_-F0_+1,NR,3)); o=np.zeros((NR,3)); ks=[(k[0],(*k[1],*k[2],k[3])) for k in KC]
    for f in range(F0_,F1_+1):
        fz=399 if 399<=f<=406 else f; P0,_,S0,_=crowd(fz); act=(S0[:,0]>.05)&(t0+1<f); RIG.location=V(spline(f,ks)[:3]); hc=np.array(hpos(f)) if f<250 else O_+np.array([-1.22,0,0])
        p=P0+o*.92
        if act.sum()>1: p=sepa(p,size*1.04,act,hc if f>211 else None,lerp(1.25,1.75,ss(f,244,252)),it=10,f=f,hv=hc)
        n=p-P0; st=n-o; L=np.linalg.norm(st,axis=1)[:,None]+1e-9; o=np.where(act[:,None],o+st*np.minimum(1,.85/L),0); O2[f-F0_]=o
    w=np.exp(-.5*(np.arange(-4,5)/1.6)**2); w/=w.sum(); pd=np.pad(O2,((4,4),(0,0),(0,0)),mode="edge"); O2=sum(w[i]*pd[i:i+len(O2)] for i in range(9)); np.save(pth,O2); return O2
S2_="D:/3d shorts/splinter/scripts/v2/"; _t=time.time(); OFFS=bake(); print("crowd baked",round(time.time()-_t,1),"s")
print("ANIM C ok")
