def rep(p,L):
    s=open(p,encoding="utf8").read()
    for a,b in L:
        assert s.count(a)==1,(p,a[:60],s.count(a));s=s.replace(a,b)
    open(p,"w",encoding="utf8",newline="").write(s)
rep("bs_extra.py",[
 ("CX1=curve({646:(30.,),655:(24.,),666:(8.,)","CX1=curve({646:(75.,),652:(44.,),657:(24.,),666:(8.,)"),
 ('    o=G["card"];on=False\n','    o=G["card"];on=False;W=G.get("cardw")\n    if W is None: W=G["cardw"]=o.copy();bpy.context.scene.collection.objects.link(W)      # the wipe has its own card, so the resting card is already there when it clears\n    vis(W,False)\n'),
 ("((734.5,743.5,1),(904,913,-1))","((734.5,743.5,1),(WA,913,-1))"),
 ('o.matrix_world=G["cam"].matrix_world@Matrix.Translation((x,-12.,-5.))','W.matrix_world=G["cam"].matrix_world@Matrix.Translation((x,-12.,-5.))'),
 ("vis(o,True);return\n","vis(W,True)\n"),
 ("    elif 913<f<946:\n","    elif 908.5<=f<946:\n"),
 ("def set_cardpose(f):\n","WA=903.5\ndef set_cardpose(f):\n"),
])
rep("bs_anim.py",[("q_=pop(f,595+3*k,8)*(1+.10*math.sin(f*.55-k*1.2))","q_=max(.001,pop(f,595+3*k,8)*(1+.10*math.sin(f*.55-k*1.2))*(1-ss(623+2*k,631+k,f)))")])
