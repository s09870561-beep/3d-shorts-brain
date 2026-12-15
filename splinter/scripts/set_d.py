# SET D: deeper, different tissue with the old splinter in its scar shell. 1 unit = 2.5 mm or so (a 20 mm splinter), cut at y=0, skin on top at z=0.
DC_="04_Old_Splinter"; ZTD=lambda x:.35*np.sin(np.asarray(x)*.32+.6)-.02*np.asarray(x)**2*.35; ZBD=lambda x:np.asarray(x)*0-27.
_old=(nZ,dz); nZ=420; dz=np.linspace(0,1,nZ)**1.05
relief_keep=relief
FLESHD=flesh("Flesh_D",ridge=1.1,epi=.55,fatc=((.62,.25,.12),(.72,.37,.20)),derm=((.56,.10,.08),(.64,.18,.14)))
DF,RDF,_=face("D_cut",np.linspace(-11,11,400),ZTD,ZBD,0.,DC_,FLESHD,fat0=4.6,bone=False); attrf(DF.data,"thin",np.zeros(len(RDF)))
nZ,dz=_old
nx2,ny2=90,50; DX,DY=np.meshgrid(np.linspace(-11,11,nx2),np.linspace(0,30,ny2)); q=NT("Skin_D"); p=q.tc("Object"); n1=q.noise(p,.5,3); v=q.vor(p,2.6,"DISTANCE_TO_EDGE"); c=q.mix(q.mr(n1,.35,.65),(.50,.17,.095),(.60,.235,.14)); c=q.mix(q.mr(v,.06,.0),c,(.40,.10,.06)); q.fin(q.bsdf(col=c,rough=.55,spec=.35,nrm=q.bump(q.mr(v,.0,.14),.5,.08),ec=c,es=.04)); DS=mesh("D_skin",np.stack([DX,DY,ZTD(DX)+.25*np.sin(DY*.3)+0*DX],-1).reshape(-1,3),[(j*nx2+i,j*nx2+i+1,(j+1)*nx2+i+1,(j+1)*nx2+i) for j in range(ny2-1) for i in range(nx2-1)],q.m,DC_)
OC=V((.2,0,-14.5)); OD=V((.42,0,1)).normalized(); q=wood("Wood_Old",.10,.085,1.5,(.80,.56,.42),.34); q.fin(q.bsdf(col=q.col,rough=q.mr(q.rg,.55,.92,.35,.6),nrm=q.nn,spec=.45)); OSP=shard("OLD_SPLINTER",DC_,q.m,L=8.6,W=1.25,seed=31,n=56,m=170,tip=.5,jag=.06,flat=.7); OSP.rotation_mode="QUATERNION"; OSP.rotation_quaternion=OD.to_track_quat("Z","X"); OSP.location=OC-OD*4.3+V((0,-.62,0))
# shell: rounded fibrous lips around the wood, then a dark moist floor
nu3,nw=220,60; Us,Ws=np.meshgrid(np.linspace(0,2*pi,nu3,endpoint=False),np.linspace(0,1,nw)); wob_=1+.05*np.sin(3*Us+1)+.035*np.sin(5*Us+2)+.02*np.sin(11*Us); ea,eb=1.15+1.75*Ws,4.75+1.65*Ws; lx=ea*np.cos(Us)*wob_; lz=eb*np.sin(Us)*wob_; ly=-.55-.62*np.sqrt(np.clip(1-(2*np.clip(Ws*1.12,0,1)-1)**2,0,1))+.05*np.sin(Ws*52+2*np.sin(3*Us))*np.sin(pi*Ws); ly=np.where(Ws>.93,ly+(Ws-.93)*14,ly); ta=math.atan2(OD.x,OD.z); X3=lx*cos(ta)+lz*sin(ta)+OC.x; Z3=-lx*sin(ta)+lz*cos(ta)+OC.z
q=NT("Scar"); w3=q.attr("w"); n1=q.noise(q.tc("Object"),1.2,3); st=q.f("SINE",q.f("ADD",q.f("MULTIPLY",w3,70.),q.f("MULTIPLY",n1,9.))); c=q.mix(q.mr(st,-1,1),(.62,.40,.33),(.78,.63,.55)); c=q.mix(q.mr(w3,.25,.0),c,(.40,.12,.09)); q.fin(q.bsdf(col=c,rough=.42,spec=.45,nrm=q.bump(q.f("ADD",st,n1),.5,.10),ec=c,es=.05)); SCR_=mesh("SCAR_SHELL",np.stack([X3,ly,Z3],-1).reshape(-1,3),[(j*nu3+i,j*nu3+(i+1)%nu3,(j+1)*nu3+(i+1)%nu3,(j+1)*nu3+i) for j in range(nw-1) for i in range(nu3)],q.m,DC_); attrf(SCR_.data,"w",Ws.ravel())
q=NT("Shell_floor"); q.fin(q.bsdf(col=(.20,.035,.028),rough=.4)); k=48; t=np.linspace(0,2*pi,k,endpoint=False); fx3,fz3=1.35*np.cos(t),5.0*np.sin(t); mesh("SHELL_FLOOR",[(0+OC.x,-.50,OC.z)]+[(a*cos(ta)+b_*sin(ta)+OC.x,-.50,-a*sin(ta)+b_*cos(ta)+OC.z) for a,b_ in zip(fx3,fz3)],[(0,i+1,(i+1)%k+1) for i in range(k)],q.m,DC_)
# falling drop of pus, shared by sets B and D
dv2,df2=ico(4); dz2=dv2*2; tail=np.clip(dz2[:,2],0,1); DR=np.stack([dz2[:,0]*(1-.75*tail**1.2),dz2[:,1]*(1-.75*tail**1.2),dz2[:,2]+.9*tail**2],-1); DROP=mesh("DROP",DR,df2,PUS,"06_FX")
print("SET D ok")
