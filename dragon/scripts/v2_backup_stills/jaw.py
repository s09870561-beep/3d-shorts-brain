# real jaw of the wyvern: jaw(deg). Run after wyvern.py. Teeth sit on the modelled gum lines.
def _mk():
    d={"W_":W_}; me=W_["WY_head"].data
    if "rest" not in me.attributes:
        a=me.attributes.new("rest","FLOAT_VECTOR","POINT"); b=np.empty(len(me.vertices)*3,"f"); me.vertices.foreach_get("co",b); a.data.foreach_set("vector",b)
    b=np.empty(len(me.vertices)*3,"f"); me.attributes["rest"].data.foreach_get("vector",b); me.vertices.foreach_set("co",b); me.update()
    exec(open(ROOT+"dragon/scripts/v2/jaw_w.py").read(),d)
    at=me.attributes.get("mouth") or me.attributes.new("mouth","FLOAT","POINT"); at.data.foreach_set("value",d["MO"].astype("f")); return d
JW=_mk()
def jaw(deg):
    P0,w,H,M_=JW["P0"],JW["W1"],JW["H"],JW["M"]; a=w*np.radians(deg); c,s=np.cos(a),np.sin(a); r_=P0-H; q=P0.copy()   # each vertex turns by its own share, so lips keep their length
    q[:,1]=H[1]+c*r_[:,1]-s*r_[:,2]; q[:,2]=H[2]+s*r_[:,1]+c*r_[:,2]; mi=np.array(M_.inverted()); me=W_["WY_head"].data
    me.vertices.foreach_set("co",(q@mi[:3,:3].T+mi[:3,3]).astype("f").ravel()); me.update()
    if "WY_TeethLo" in O:   # the fangs sit down into the gums as the mouth shuts, so no tip pierces a lip
        k=1-ss(deg,0,14); z=-JW["nn"]; b=JW["H"]+0*z; sk=.055*k; v=z*sk; a=R(deg); v=np.array((0,cos(a)*v[1]-sin(a)*v[2],sin(a)*v[1]+cos(a)*v[2]))
        O["WY_TeethLo"].rotation_euler=(a,0,0); O["WY_TeethLo"].location=b+v; O["WY_TeethUp"].location=JW["H"]+JW["nn"]*.030*k
def _teeth(nm,rim,sg,lens,seed,seat):
    """rim: gum line (x,t,n); sg +1 lower teeth, -1 upper; lens(u) tooth length round the mouth, u=-1..1"""
    if nm in O: D.objects.remove(O[nm])
    rg=random.Random(seed); A0=np.array((0,-1.15,5.6)); ax=JW["a"]; nx=JW["nn"]; W3=lambda p:np.array((p[0],0,0))+A0+ax*p[1]+nx*p[2]
    k=np.ones(5)/5; pad=np.pad(rim,((2,2),(0,0)),"edge"); rs=np.stack([np.convolve(pad[:,i],k,"valid") for i in range(3)],1); rs=(rs+rs[::-1]*np.array((-1,1,1)))/2
    seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rs,axis=0),axis=1))]; tot=seg[-1]; at=lambda s:np.array([np.interp(s,seg,rs[:,i]) for i in range(3)])
    vs=[];fs=[];tv=[]; s=tot*.035; NS,NR=10,9
    while s<tot*.965:
        u=2*s/tot-1; L=lens(u)*rg.uniform(.78,1.15); rad=.0095+L*.135; p=at(s); tan=at(min(s+.01,tot))-at(max(s-.01,0)); tan/=np.linalg.norm(tan)
        inw=np.array((-p[0],.28-p[1],0)); inw/=np.linalg.norm(inw)+1e-9; base=p+inw*(rad*.9+seat)-np.array((0,0,sg))*.022; d0=np.array((0,-.10,sg))+inw*-.10+tan*rg.uniform(-.12,.12); d0/=np.linalg.norm(d0); cv=np.array((0,-1.,0))*L*rg.uniform(.28,.42)   # hooked back to the throat
        e1=tan-d0*(tan@d0); e1/=np.linalg.norm(e1); e2=np.cross(d0,e1); b0=len(vs); LL=L+.022
        for i in range(NR+1):
            f=i/NR; c=base+d0*LL*f+cv*f*f; w_=rad*(1-f**1.6)**.8*(1+.10*sin(f*9))+.0006
            for j in range(NS): q=2*pi*j/NS; vs.append(W3(c+e1*cos(q)*w_*1.12+e2*sin(q)*w_*.86)); tv.append(f)
        for i in range(NR):
            for j in range(NS): fs.append((b0+i*NS+j,b0+i*NS+(j+1)%NS,b0+(i+1)*NS+(j+1)%NS,b0+(i+1)*NS+j))
        fs.append(tuple(b0+NR*NS+j for j in range(NS))); s+=rad*2*rg.uniform(1.12,1.55)
    H=JW["H"]; m=D.meshes.new(nm); m.from_pydata([tuple(v-H) for v in vs],[],fs); m.polygons.foreach_set("use_smooth",[True]*len(fs)); m.attributes.new("tf","FLOAT","POINT").data.foreach_set("value",np.array(tv,"f")); o=D.objects.new(nm,m); o.location=H; D.collections["03_Wyvern"].objects.link(o)
    bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(m); bm.free(); m.materials.append(D.materials["V2_Tooth"]); return o
n=NT("V2_Tooth"); f_=n.attr("tf","Fac"); P_=n.n("ShaderNodeNewGeometry").outputs["Position"]; g_=n.noise(n.vf("MULTIPLY",P_,(1.,1.,1.)),60,4,.6)
c_=n.ramp(n.f("ADD",f_,n.f("MULTIPLY",n.f("SUBTRACT",g_,.5),.35)),[(.10,(.045,.020,.012)),(.32,(.20,.125,.065)),(.60,(.46,.37,.24)),(.95,(.62,.55,.42))]); n.fin(n.bsdf(col=c_,rough=n.mr(g_,.3,.7,.22,.45),nrm=n.bump(g_,.25,.004),spec=.5,coat=.35,coatr=.15))
def _ln(big,small): return lambda u:(small+(big-small)*max(exp(-((abs(u)-.30)/.11)**2),.45*exp(-((abs(u)-.62)/.10)**2)))*(1-.35*max(0,abs(u)-.7)/.3)
_teeth("WY_TeethLo",JW["RL"],1,_ln(.105,.040),4,.004); _teeth("WY_TeethUp",JW["RU"],-1,_ln(.120,.042),9,.006)
print("JAW ok; rims",len(JW["RL"]),len(JW["RU"]))
