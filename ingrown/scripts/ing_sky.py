"""Colourful sky for the ingrown hair reel: elevation gradient in world direction (so it moves with the camera), sun glow, thin cloud streaks, soft out-of-focus light spots.
Scene value ing_sun (0..1) fades it to golden hour. Needs N, ramp, mixc, lin, math_, sceneat from ing_set."""
LOOKS=dict(
 morning=dict(g=[(0.,"#FFE9BE"),(.07,"#FFD9C4"),(.15,"#D5EEF2"),(.30,"#8FD9F2"),(.52,"#4FB0E6"),(.80,"#5E86DA")],glow="#FFF3C9",b=("#FFF6D8","#FFD9B8","#FFFFFF","#C8F4FF"),rl="#FFD2A0",rr="#9FC8FF"),
 candy=dict(g=[(0.,"#FFD89A"),(.06,"#FFB7A6"),(.13,"#F3A9D6"),(.24,"#A9B4F7"),(.40,"#4FB6F4"),(.62,"#2F8FE6"),(.85,"#5A5FD6")],glow="#FFEDBE",b=("#FFE3F0","#FFF4D0","#FFFFFF","#D9D4FF"),rl="#FFB9D0",rr="#A9B8FF"),
 mint=dict(g=[(0.,"#FFF2C2"),(.07,"#FFE2B4"),(.15,"#DDF3D6"),(.28,"#8FE3DC"),(.50,"#3DBFD6"),(.80,"#3C86D0")],glow="#FFF8D8",b=("#FFFBE0","#FFE6B0","#FFFFFF","#BFFFEF"),rl="#FFE0A0",rr="#8FE8FF"))
GOLD=[(0.,"#FFD27A"),(.07,"#FFB27C"),(.15,"#FFA5A0"),(.30,"#E9A0D0"),(.52,"#9C8FE0"),(.80,"#5C6CC8")]
def sky(look="morning",glow_az=.10):
    L=LOOKS[look];w=SC.world or D.worlds.new("W");SC.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();K=nt.links.new
    tc=N(nt,"ShaderNodeTexCoord");sp=nt.nodes.new("ShaderNodeSeparateXYZ");K(tc.outputs["Generated"],sp.inputs[0]);x,y,z=sp.outputs;az=math_(nt,"ARCTAN2",x,y);el=math_(nt,"ARCSINE",z)
    e01=math_(nt,"MULTIPLY",math_(nt,"ADD",el,.02),1/.62)
    cx=nt.nodes.new("ShaderNodeCombineXYZ");K(az,cx.inputs[0]);K(math_(nt,"MULTIPLY",el,3.6),cx.inputs[1])
    n=N(nt,"ShaderNodeTexNoise",Scale=2.4,Detail=5,Roughness=.52,Distortion=.5);K(cx.outputs[0],n.inputs["Vector"])
    e2=math_(nt,"ADD",e01,math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",n.outputs[0],.5),.16))
    c=mixc(nt,sceneat(nt,"ing_sun"),ramp(nt,e2,L["g"]),ramp(nt,e2,GOLD))
    cl=ramp(nt,n.outputs[0],[(.54,0.),(.76,1.)]);c=mixc(nt,math_(nt,"MULTIPLY",cl,.42),c,lin("#FFF8F0"))
    da=math_(nt,"SUBTRACT",az,glow_az);r=math_(nt,"SQRT",math_(nt,"ADD",math_(nt,"MULTIPLY",da,da),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",el,.10),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",el,.10),1.6))))
    c=mixc(nt,math_(nt,"MULTIPLY",ramp(nt,r,[(0.,1.),(.09,.55),(.27,0.)]),.80),c,lin(L["glow"]))
    for sc_,off,size,amt in((7.5,0.,.30,.46),(13.,7.3,.28,.36)):
        v=N(nt,"ShaderNodeTexVoronoi",Scale=sc_,Randomness=.55);v.voronoi_dimensions="2D";cy=nt.nodes.new("ShaderNodeCombineXYZ");K(math_(nt,"ADD",az,off),cy.inputs[0]);K(el,cy.inputs[1]);K(cy.outputs[0],v.inputs["Vector"])
        s2=nt.nodes.new("ShaderNodeSeparateColor");K(v.outputs["Color"],s2.inputs[0]);rad=math_(nt,"MULTIPLY",math_(nt,"ADD",math_(nt,"MULTIPLY",s2.outputs[1],.6),.4),size)
        d=math_(nt,"DIVIDE",v.outputs["Distance"],rad);disc=ramp(nt,d,[(0.,.70),(.62,.80),(.80,.92),(1.,0.)]);on=math_(nt,"GREATER_THAN",s2.outputs[0],.58);fade=ramp(nt,el,[(.02,0.),(.07,1.),(.26,.85),(.42,0.)])
        bc=ramp(nt,s2.outputs[2],[(0.,L["b"][0]),(.34,L["b"][1]),(.62,L["b"][2]),(.9,L["b"][3])]);f=math_(nt,"MULTIPLY",math_(nt,"MULTIPLY",disc,on),math_(nt,"MULTIPLY",fade,amt));c=mixc(nt,f,c,bc)
    a=N(nt,"ShaderNodeBackground",Strength=1.08);K(c,a.inputs[0]);b=N(nt,"ShaderNodeBackground",Color=lin("#D6E8F5"),Strength=.55);lp=N(nt,"ShaderNodeLightPath")
    # what metal sees: the same sky but mostly neutral, with a dark band and a bright overhead panel, so chrome reads as steel and not as blue plastic
    hs=N(nt,"ShaderNodeHueSaturation",Saturation=.30,Value=1.);K(c,hs.inputs["Color"]);st=ramp(nt,math_(nt,"ADD",el,.0),[(0.,.55),(.10,.95),(.22,.22),(.42,.30),(.60,1.25),(1.,.85)]);g=N(nt,"ShaderNodeBackground");K(hs.outputs[0],g.inputs[0]);K(st,g.inputs[1])
    m0=N(nt,"ShaderNodeMixShader");K(lp.outputs["Is Glossy Ray"],m0.inputs[0]);K(b.outputs[0],m0.inputs[1]);K(g.outputs[0],m0.inputs[2]);m=N(nt,"ShaderNodeMixShader");K(lp.outputs["Is Camera Ray"],m.inputs[0]);K(m0.outputs[0],m.inputs[1]);K(a.outputs[0],m.inputs[2]);K(m.outputs[0],N(nt,"ShaderNodeOutputWorld").inputs[0])
    for nm in("MX_RimL","MX_RimR"):
        if D.objects.get(nm): D.objects.remove(D.objects[nm],do_unlink=True)
    for nm,loc,col,e in(("RimL",(-5.5,4.5,3.2),L["rl"],260),("RimR",(6.,4.,2.6),L["rr"],230)): o=mx["light"](nm,"AREA",loc,(0,0,.5),e,col,(3.5,3.5));o.data.specular_factor=.6
