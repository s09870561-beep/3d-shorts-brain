import re
p="b3_anim.py"; s=open(p,encoding="utf8").read(); q="b4_gfx.py"; g=open(q,encoding="utf8").read()
def r(a,b,t="s"):
    global s,g
    src=s if t=="s" else g
    assert src.count(a)==1,(src.count(a),a[:70])
    src=src.replace(a,b)
    if t=="s": s=src
    else: g=src
# S01 framing
r('az=lp(math.radians(172),math.radians(146),t); r=lp(.50,.62,t)\n        p=P+V((r*math.cos(az),-r*math.sin(az),lp(.085,.05,t))); return p,P.lerp(V((0,0,1.25)),lp(.055,.10,t)),lp(42,52,t),0,0,0',
  'az=math.radians(lp(173,164,t)); r=lp(.46,.66,t); p=P+V((r*math.cos(az),-r*math.sin(az),lp(.10,.135,t))); Y_=V((0,YY(f),1.1))\n        ld=(P-p).normalized().lerp((Y_-p).normalized(),lp(.45,.56,t)); return p,p+ld*5,lp(40,50,t),0,0,0')
# behind-sniper pose centred
r('z=V((SX-2.5,.62,H+1.0))','z=V((SX-2.7,.16,H+1.05))'); r('lp(-30,-196,q)','lp(-30,-183,q)')
# scope / S04
r('key(cd,"dof.focus_distance",F,DL,"CONSTANT")','key(cd,"dof.use_dof",F,[1 if d<900 else 0 for d in DL],"CONSTANT"); key(cd,"dof.focus_distance",F,DL,"CONSTANT")')
# S05 closer
r('return V((lp(-116,-109,eo(526,634,f,4)),lp(-13,9,sm(526,634,f)),lp(40,34,t))),V((-36,lp(1,5,t),0)),36,0,0,0','return V((lp(-84,-66,sm(526,634,f)),lp(-9,8,sm(526,634,f)),lp(33,25,t))),V((lp(-30,-14,t),lp(1,4.6,t),0)),34,0,0,0')
# S08 end framing
r('P+V((lp(.5,.9,k),0,lp(0,-.02,k))),lp(33,44,k)','P+V((lp(.32,.16,k),0,lp(0,.0,k))),lp(33,42,k)')
# S10b slower round, less pan
r('V(((f-1066.5)*.9,0,1.28))','V(((f-1066)*.5,0,1.32))'); r('V((lp(0,1.1,w),lp(.45,.2,w),1.12)),30,math.radians(2)*w','V((lp(0,.35,w),lp(.45,.4,w),1.12)),32,math.radians(2)*w')
r('(1-.55*sm(1080,1095,f))','(1-sm(1078,1092,f))')
# S11b: camera rides the second round
i=s.index("    t=eo(1161,1185,f,6.5) if f>=1161"); j=s.index("# ============ bake YOU")
s=s[:i]+'''    kick=.03*math.exp(-(f-1158)/3)*math.cos((f-1158)*2.2) if f>=1158 else 0
    if f<1158: return z+V((.45*sm(1123,1157,f),0,-.05*sm(1123,1157,f))),z+(tl-z).normalized()*10,l0,0,0,0
    t=eo(1158,1185,f,6.5); P0=bullet(1158)[0]; P1=bullet(1185)[0]; k=sm(0,.8,(f-1158)/27); z1=z+V((.45,0,-.05))
    p=P+(z1-P0).lerp(a-P1,k)+V((0,0,kick)); ld=(tl-z).normalized().lerp((al-a).normalized(),k); return p,p+ld*10,lp(l0,l1,k),0,0,0
'''+s[j:]
# cone / trail only where supersonic and readable
r('vis(BUL,[(1,129),(190,265),(424,525),(526,634),(868,986),(1058,1088),(1158,1185)])','vis(BUL,[(1,129),(190,265),(424,525),(526,634),(868,986),(1058,1088),(1158,1185)]); vis(CON,[(190,265),(424,474)]); vis(TRL,[(1,129),(190,265),(424,474),(868,986),(1058,1088),(1158,1185)])')
# ground ripples calmer + normals
r('for n in D.materials["M_Sand"].node_tree.nodes:','''for o in D.objects:
    if o.type=="MESH" and o.name.startswith(("YOU_","SNIPER_")) and o.name!="SNIPER_ghillie" and "nrm" not in o:
        if "custom_normal" in o.data.attributes: o.data.attributes.remove(o.data.attributes["custom_normal"])
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o["nrm"]=1
        for p_ in o.data.polygons: p_.use_smooth=True
for o in [o for o in D.objects if o.name.startswith("scat_") and SX+3<o.location.x<SX+60 and abs(o.location.y)<4.5]: D.objects.remove(o)
for n in D.materials["M_Sand"].node_tree.nodes:
    if n.type=="BUMP" and n.inputs["Distance"].default_value>.2: n.inputs["Strength"].default_value=.14''')
r('[0,900,400,0]','[0,110,50,0]',"g"); r('fade("FX_Flash",(1,.50,.14),14,','fade("FX_Flash",(1,.42,.10),5,',"g")
r('dashes("G04_aimline",line04(0),line04(1),1.0,26,WHT,[(462,525)])','dashes("G04_aimline",line04(0),line04(1),1.0,26,WHT,[(483,525)])',"g")
r('ga=arrow("G04_gravity"','cu=D.objects["G04_arc"].data; fs=list(range(462,526)); key(cu,"bevel_depth",fs,[.0034*(V(PL[f-1])-V(BP[f-1])).length for f in fs]); vis(D.objects["G04_arc"],[(466,525)])\nga=arrow("G04_gravity"',"g")
r('puffs("miss",(7.5,0,.1),(.6,0,1.5),1075,14,.7,13','puffs("miss",(5.2,-1.5,.1),(.6,0,1.2),1077,14,.6,12',"g")
open(p,"w",encoding="utf8").write(s); open(q,"w",encoding="utf8").write(g)
