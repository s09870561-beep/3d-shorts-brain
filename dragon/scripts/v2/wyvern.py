# look work for the new dragon (runs after rlib.py; WY = objects from the wyvern file, W_ = by name)
for k,v in dict(wy_heat=0.,wy_head=0.,wy_open=0.,wy_mouth=0.,soot=0.,headless=0.,eye_lit=1.5).items():
    sc[k]=v
def prep():
    for o in W_.values():
        if o.get("prep"): continue
        o["prep"]=1; m=o.data
        bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(m); bm.free()
        for a in("custom_normal","sharp_edge","sharp_face"):
            if a in m.attributes: m.attributes.remove(m.attributes[a])
        m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); m.attributes.new("wrest","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.array([o.matrix_world@v.co for v in m.vertices],"f").ravel())
        if "Eyes" not in o.name: x=o.modifiers.new("SUB","SUBSURF"); x.levels=x.render_levels=2 if("head" in o.name or "Body" in o.name) else 1
prep()
def texs(o):
    """original images by role"""
    r={}
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type=="TEX_IMAGE" and n.image:
                k="nor" if "normal" in n.image.name else("mr" if "metallicRough" in n.image.name else "col"); r[k]=n.image
    return r
TX=globals().get('TX') or {k:({q:D.images[o["tx_"+q]] for q in("col","nor")} if "tx_col" in o else texs(o)) for k,o in W_.items() if k!="WY_Eyes"}
for k_,t_ in TX.items(): W_[k_]["tx_col"]=t_["col"].name; W_[k_]["tx_nor"]=t_["nor"].name
def skin(name,tx,wing=False):
    """original paint, regraded dark; its painted cracks become the light leaks"""
    n=NT(name); uv=n.tc("UV"); c0=n.img(tx["col"],uv); hs=n.n("ShaderNodeSeparateColor",mode="HSV"); n.put(hs.inputs[0],c0); val=hs.outputs[2]; sat=hs.outputs[1]
    P_=n.attr("wrest","Vector"); px,py,pz=n.sep(P_)[0:3]; big=n.noise(P_,1.6,4); fine=n.noise(P_,38,4,.6); mic=n.vor(P_,70,"F1")
    g=n.f("ADD",val,n.f("MULTIPLY",n.f("SUBTRACT",big,.5),.35))
    if wing:
        c=n.ramp(g,[(.25,(.030,.011,.010)),(.6,(.115,.036,.026)),(.95,(.21,.078,.050))])
    else:
        c=n.ramp(g,[(.10,(.007,.006,.006)),(.36,(.035,.028,.026)),(.68,(.105,.082,.070)),(.95,(.27,.215,.165))])
        c=n.mix(n.f("MULTIPLY",n.mr(sat,.45,.8),.45),c,(.085,.034,.020)); c=n.mix(n.mr(fine,.35,.65,0,.22),c,(.02,.016,.015))
    kw={}
    heat_c=n.prop("wy_heat"); heat_h=n.prop("wy_head")
    d=lambda q,s:n.vf("LENGTH",n.vf("MULTIPLY",n.vf("SUBTRACT",P_,n.comb(*[float(x) for x in q])),n.comb(*[float(1/x) for x in s])))
    near=n.f("MAXIMUM",n.f("MULTIPLY",heat_c,n.mr(d(*HEATC),1.,.25,smooth=True)),n.f("MAXIMUM",n.f("MULTIPLY",heat_c,n.f("MULTIPLY",n.mr(d(*HEATN),1.,.2,smooth=True),.8)),n.f("MULTIPLY",heat_h,n.mr(d(*HEATH),1.,.3,smooth=True))))
    if not wing:
        if "Membres" in name: near=n.f("MULTIPLY",near,n.mr(d((0,0,4.4),(1,1,1)),1.35,.6))
        ck,csoft,blob=n.rgb(n.img(AST+f"tex/{name[3:]}_crack.png",uv,True))[0:3]; ht=n.f("MULTIPLY",near,n.mr(big,.3,.7,.55,1.15)); crack=n.f("MULTIPLY",n.f("POWER",ck,.75),n.f("SUBTRACT",1.,n.f("MULTIPLY",blob,.9)))
        es=n.f("MULTIPLY",n.f("ADD",n.f("MULTIPLY",n.f("POWER",ht,1.3),n.f("ADD",n.f("MULTIPLY",crack,HK_),n.f("MULTIPLY",csoft,.35))),n.f("MULTIPLY",n.f("POWER",ht,3.),.10)),n.f("SUBTRACT",1.,n.f("MULTIPLY",blob,.85))); ec=n.ramp(n.f("MULTIPLY",ht,n.mr(crack,0,.8,.40,1.)),[(0,(1,.035,.0)),(.4,(1,.12,.002)),(.8,(1,.30,.015)),(1,(1,.52,.08))]); kw=dict(ec=ec,es=es)
    if "head" in name or "Body" in name:   # soot after a misfire
        so=n.f("MULTIPLY",n.prop("soot"),n.f("MULTIPLY",n.mr(d((0,-1.25,5.35),(1,1,1)),1.15,.55,smooth=True),n.mr(n.noise(P_,5.,4,.6),.22,.50,.45,1.))); c=n.mix(so,c,(.0045,.0042,.0042))
    if "head" in name:   # soot after a misfire
        so=n.f("MULTIPLY",n.prop("soot"),n.f("MULTIPLY",n.mr(d((0,-1.25,5.35),(1,1,1)),1.15,.55,smooth=True),n.mr(n.noise(P_,5.,4,.6),.22,.50,.45,1.))); c=n.mix(so,c,(.0045,.0042,.0042))
    nm=n.nmap(n.img(tx["nor"],uv,True),1.25); h=n.f("ADD",n.f("MULTIPLY",fine,.6),n.f("MULTIPLY",n.mr(mic,0,.6),.5)); nrm=n.bump(h,.30,.012,nm)
    ro=n.mr(n.f("ADD",n.f("MULTIPLY",fine,.6),n.f("MULTIPLY",big,.4)),.3,.7,.36,.66)
    if "head" in name:   # wet lining of the mouth, lit from the throat by wy_mouth
        mo=n.attr("mouth","Fac"); fl=n.ramp(n.f("ADD",n.f("MULTIPLY",val,.6),n.f("MULTIPLY",big,.4)),[(.2,(.030,.006,.006)),(.5,(.13,.028,.024)),(.8,(.30,.085,.070))]); c=n.mix(mo,c,fl); ro=n.f('ADD',n.f('MULTIPLY',ro,n.f('SUBTRACT',1.,mo)),n.f('MULTIPLY',mo,.40))
        dp=n.mr(d((0,-1.05,5.60),(1,1,1)),.62,.02,0,1); mg=n.f("MULTIPLY",n.f("MULTIPLY",mo,n.prop("wy_mouth")),n.f("ADD",n.f("POWER",dp,3.),n.f("MULTIPLY",n.f("POWER",dp,1.2),.06)))
        kw=dict(es=n.f("ADD",n.f("MULTIPLY",es,n.f("SUBTRACT",1.,mo)),mg),ec=n.mix(mo,ec,n.ramp(dp,[(.2,(1,.03,.0)),(.6,(1,.10,.002)),(.95,(1,.34,.03))])))
    if "head" in name: kw["es"]=n.f("MULTIPLY",kw["es"],n.f("SUBTRACT",1.,n.f("MULTIPLY",so,.85))); ro=n.f("ADD",n.f("MULTIPLY",ro,n.f("SUBTRACT",1.,so)),n.f("MULTIPLY",so,.92))
    b=n.bsdf(col=c,rough=ro,nrm=nrm,spec=.5,**kw)
    if "head" in name:   # the head can be blown away: everything past a ragged line on the neck
        g_=n.f("MULTIPLY",n.prop("headless"),n.f("LESS_THAN",n.f("ADD",py,n.f("MULTIPLY",n.f("SUBTRACT",n.noise(P_,9.,3),.5),.35)),-.62)); m_=n.fin(n.mixs(g_,b,n.transp())); m_.surface_render_method="DITHERED"; return m_
    if wing:
        wp=n.vf("ADD",P_,n.vf("SCALE",n.noise(P_,1.1,3,out="Color"),sc=.55)); lines=lambda sc_,w:n.mr(n.f("ABSOLUTE",n.f("SUBTRACT",n.noise(n.vf("MULTIPLY",wp,(1.,1.,.45)),sc_,2,.5),.5)),w,.0,smooth=True); vein=n.f("MAXIMUM",n.f("MULTIPLY",lines(1.3,.012),.8),n.f("MULTIPLY",lines(3.6,.016),.45))
        t=n.n("ShaderNodeBsdfTranslucent"); tc_=n.ramp(n.f("ADD",g,n.f("MULTIPLY",n.f("SUBTRACT",n.noise(P_,.55,3),.5),.62)),[(.10,(.10,.022,.012)),(.5,(.30,.092,.038)),(.95,(.70,.33,.16))]); n.put(t.inputs[0],n.mix(n.f("MULTIPLY",vein,.85),tc_,(.035,.006,.004))); n.put(t.inputs["Normal"],nrm); s=n.mixs(.65,b,t.outputs[0]); return n.fin(s)
    return n.fin(b)
HEATC=((0,.35,4.62),(.80,1.0,.86)); HEATN=((0,-.1,5.2),(.75,1.0,1.2)); HEATH=((0,-1.40,4.86),(.36,.42,.30)); HK_=5.5
for k,w in(("WY_Body",0),("WY_head",0),("WY_Membres",0),("WY_Wings",1)):
    m=skin("V2_"+k,TX[k],bool(w)); W_[k].data.materials.clear(); W_[k].data.materials.append(m)
# eyes: amber slit pupils painted from each eyeball's own frame
ey=W_["WY_Eyes"]
from mathutils.bvhtree import BVHTree as _BT
_h=W_["WY_head"]; _b=_BT.FromPolygons([_h.matrix_world@v.co for v in _h.data.vertices],[tuple(p.vertices) for p in _h.data.polygons])
def aperture(pts,c):
    """average direction of the part of the eyeball the lids leave open"""
    o_=[]
    for p in pts:
        d=V((p-c).tolist()).normalized()
        if _b.ray_cast(V(p.tolist())+d*.016,d,.5)[0] is None and (p-c)@np.array([0,-1,0])>-.03: o_.append(np.array(d))
    return np.mean(o_,0)/np.linalg.norm(np.mean(o_,0)) if o_ else np.array([0,-1,0])
co=np.array([ey.matrix_world@v.co for v in ey.data.vertices]); q=np.zeros((len(co),3),np.float32); EYES={}; PAINT=not ey.get('big')   # painted once; after that the eye bones aim the gaze
for s in(-1,1) if PAINT else ():
    m=co[:,0]*s>0; c_=(co[m].max(0)+co[m].min(0))/2; e=co[m].max(0)-co[m].min(0); EYES[s]=(c_,e); fr=aperture(co[m],c_); print('open part of eye',s,fr.round(2)); g_=np.array(GAZE)-c_; fr=fr*.80+.20*g_/np.linalg.norm(g_); fr/=np.linalg.norm(fr); up=np.array([s*.15,-.25,1.]); up-=fr*(up@fr); up/=np.linalg.norm(up); ax=np.array([np.cross(up,fr),up,fr]); lng=ax[0]; mid=ax[1]; p=co[m]-c_; q[m,0]=p@lng; q[m,1]=p@mid; q[m,2]=p@ax[2]; print("eye",s,c_.round(3),e.round(3),"axes",ax.round(2).tolist(),[float(np.abs(p@a).max().round(3)) for a in ax])
if PAINT: at=ey.data.attributes.get("ef") or ey.data.attributes.new("ef","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",q.ravel())

if not ey.get("big"):
    ey["big"]=1; MI_=ey.matrix_world.inverted()
    for v_,p_ in zip(ey.data.vertices,co): s_=1 if p_[0]>0 else -1; c_=EYES[s_][0]; v_.co=MI_@V((c_+(p_-c_)*1.22+np.array([s_*.010,-.010,0])).tolist())
n=NT("V2_Eye"); u_,v_,w__=n.sep(n.attr("ef","Vector"))[0:3]; LU=LV=.040; uu=n.f("DIVIDE",u_,LU); vv=n.f("DIVIDE",v_,LV); sl=n.f("ADD",n.f("DIVIDE",n.f("ABSOLUTE",uu),.13),n.f("POWER",n.f("ABSOLUTE",n.f("DIVIDE",vv,.95)),2.5)); pup=n.mr(sl,.8,1.1,0,1,True); rr=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",uu,uu),n.f("MULTIPLY",vv,vv))); fb=n.noise(n.vf("SCALE",n.vf("NORMALIZE",n.comb(uu,vv,0.)),sc=5.),3,3)
ir=n.ramp(n.f("ADD",rr,n.f("MULTIPLY",n.f("SUBTRACT",fb,.5),.5)),[(0,(1,.48,.035)),(.45,(1,.25,.008)),(.8,(.5,.06,.004)),(1,(.05,.01,.004))]); c=n.mix(pup,(.002,.002,.002),ir); em=n.fin(n.bsdf(col=c,rough=.12,coat=1.,coatr=.02,ec=c,es=n.prop("eye_lit"))); ey.data.materials.clear(); ey.data.materials.append(em)
print("WYVERN look ok")
