# SET B v2: fingertip cutaway in mm. Geometry of v1 set_b (same finger, cut at y=0), new flesh with light in it, new pocket, new fluid.
EA=V((0,-3.,42.)); F1,N1=V((0,-1,.03)),V((0,0,-1)); set_hand(HP); attrf(hme,"press",np.zeros(len(HP)))
def skin(nm,unit=1.,rough=.5):
    q=skin2(nm,unit); st=q.prop("stretch"); d=q.vf("LENGTH",q.vf("MULTIPLY",q.p,(1.,.85,0.))); n_=q.f("MULTIPLY",q.f("SUBTRACT",q.n2,.5),.10); r1=q.f("ADD",d,n_); inf=q.mr(r1,.85,.22,smooth=True); wh=q.mr(r1,.125,.035,smooth=True); c=q.mix(q.f("MULTIPLY",inf,q.f("MULTIPLY",st,.92)),q.c,(.60,.018,.014)); c=q.mix(q.f("MULTIPLY",wh,q.f("MULTIPLY",st,.88)),c,(.90,.74,.50)); q.put(q.b.inputs["Base Color"],c); rg=q.mix(q.f("MULTIPLY",inf,st),q.rg,(.16,)*3); q.put(q.b.inputs["Roughness"],rg); q.put(q.b.inputs["Emission Color"],(1.,.62,.30)); q.put(q.b.inputs["Emission Strength"],q.f("MULTIPLY",wh,q.f("MULTIPLY",st,.16))); return q.m
P("stretch",0.); src=open("D:/3d shorts/splinter/scripts/set_b.py",encoding="utf-8").read()
src=src.replace('SPL=shard("SPLINTER","02_Finger_Cutaway",WOODB,L=SLEN,W=.56,seed=12,n=56,m=160,tip=.62,jag=.07,flat=.75,uvs=1.)','SPL=spl_mesh("SPLINTER","02_Finger_Cutaway",spl_wood("Splinter_B").m,0,SPL_L,1.)').replace('RB+=0;','')
old='o[:,1]=yk+3.*sstep(-r3,-tuck,-tuck*.8)*ss(Rr,.05,.4)'; assert old in src
src=src.replace(old,'o=tuckin(o,yk,r3,q,c,Ra,tuck,Rr)'); o2='k=((r3**3+Rr**3)**(1/3)/r3)[:,None]'; assert o2 in src; src=src.replace(o2,'Ra=Rr*lobf(q); k=((r3**3+Ra**3)**(1/3)/r3)[:,None]')
def lobf(q):
    """outline of the pocket: not an egg, it follows the weak spots in the flesh"""
    a=np.arctan2(q[...,2],q[...,0]); b=1+.075*np.sin(2*a+2.2)+.060*np.sin(3*a+.4)+.030*np.sin(5*a+1.)+.016*np.sin(9*a+2.); up=np.exp(-((a-pi/2)/.45)**2); return b*(1-up)+up*1.
def tuckin(o,yk,r3,q,c,Ra,tuck,Rr):
    """the part of the cut face that the pocket has pushed away lines the back of the pocket instead of hanging in the air"""
    o[:,1]=yk; t=np.clip(r3/tuck,0,1); k=(sstep(-r3,-tuck,-tuck*.97)*ss(Rr,.05,.4))[:,None]; th=t*pi/2; u=q/(r3[:,None]); b=np.stack([u[:,0]*np.sin(th),np.cos(th),u[:,2]*np.sin(th)*KZ],-1)*np.asarray(Ra)[:,None]*.985+c; return o*(1-k)+b*k
assert 'flatXX' not in src; src=src.replace('deform(v,S_,s,True,.80)','deform(v,S_,s,True,.28)')
src=src.replace('(0,-.03-.5*ss(front,0,1.5),-front)','(0,-.5*ss(front,0,1.5),-front)').replace('(1+.13*np.sin(3*a+1.)+.09*np.sin(5*a+2.6)+.05*np.sin(9*a))','(1+.08*np.sin(3*a+1.)+.05*np.sin(5*a+2.6))')
exec(compile(src,"set_b","exec"))
for o in(BACK,FRONT): attrf(o.data,"press",np.zeros(len(o.data.vertices)))
# ---- flesh: soft, wet, light goes in. Rebuild the v1 colours with subsurface and gloss
def soften(mat,scale=.35,rough=None,coat=.35,wt=.8,radius=(1.,.28,.18),emk=.3):
    """turns a v1 material into living tissue: subsurface, wet coat, weaker self-glow"""
    b=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.subsurface_method="BURLEY"; b.inputs["Subsurface Weight"].default_value=wt; b.inputs["Subsurface Radius"].default_value=radius; b.inputs["Subsurface Scale"].default_value=scale; b.inputs["Coat Weight"].default_value=coat; b.inputs["Coat Roughness"].default_value=.12
    t=mat.node_tree; s=b.inputs["Emission Strength"]
    if s.is_linked: m=t.nodes.new("ShaderNodeMath"); m.operation="MULTIPLY"; t.links.new(s.links[0].from_socket,m.inputs[0]); m.inputs[1].default_value=emk; t.links.new(m.outputs[0],s)
    else: s.default_value*=emk
    return b
b=soften(FLESH,.45); sat=FLESH.node_tree.nodes.new("ShaderNodeHueSaturation"); sat.inputs["Saturation"].default_value=1.12; sat.inputs["Value"].default_value=1.0; l=b.inputs["Base Color"].links[0].from_socket; FLESH.node_tree.links.new(l,sat.inputs["Color"]); FLESH.node_tree.links.new(sat.outputs[0],b.inputs["Base Color"])
for m_ in(ART,VEI): soften(m_,.12,coat=.8,wt=.5)
# ---- pus: thick cream with soft dead cells in it
q=NT("Pus2"); p=q.tc("Object"); n1=q.noise(p,1.1,3,dist=.8); n2=q.noise(p,2.2,2,dist=.5); lum=q.mr(q.vor(p,6.5,"SMOOTH_F1"),.10,.55); lu2=q.mr(q.vor(p,14.,"SMOOTH_F1"),.10,.5); c=q.mix(q.mr(n1,.35,.68),(.84,.67,.32),(.77,.51,.16)); c=q.mix(q.f("MULTIPLY",q.mr(n2,.50,.78),.30),c,(.87,.79,.56)); c=q.mix(q.f("MULTIPLY",q.mr(n2,.40,.28),.45),c,(.62,.38,.13)); dc=q.mr(q.vor(p,3.1),.20,.07); c=q.mix(q.f("MULTIPLY",dc,q.f("MULTIPLY",q.mr(q.noise(p,.9,1),.42,.58),.55)),c,(.46,.34,.40))
b=q.n("ShaderNodeBsdfPrincipled"); b.subsurface_method="BURLEY"
for k_,v_ in(("Base Color",c),("Roughness",.17),("Specular IOR Level",.5),("Coat Weight",.6),("Coat Roughness",.06),("Subsurface Weight",1.),("Subsurface Radius",(1.,.62,.26)),("Subsurface Scale",.35),("Normal",q.bump(q.f("ADD",q.f("MULTIPLY",lum,-1.),q.f("MULTIPLY",lu2,-.35)),.35,.07))): q.put(b.inputs[k_],v_)
q.fin(b.outputs[0]); PUS2=q.m; PB1.hide_render=PB2.hide_render=True
q=NT("Pocket_Wall"); p=q.tc("Object"); n1=q.noise(p,1.6,3); v_=q.vor(q.vf("ADD",p,q.vf("SCALE",q.noise(p,1.2,2,out=1),sc=.8)),1.3,"DISTANCE_TO_EDGE"); c=q.mix(q.mr(n1,.35,.65),(.46,.030,.028),(.70,.14,.09)); c=q.mix(q.mr(v_,.04,.0),c,(.30,.008,.012)); q.fin(q.bsdf(col=c,rough=.25,spec=.5,sss=.6,sssr=.3,coat=.5,coatr=.1,nrm=q.bump(n1,.5,.1))); WALLM=q.m
print("SET B2 ok")
