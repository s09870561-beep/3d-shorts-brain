p='freefall/scripts/f20_cloudgaps.py'; s=open(p,encoding='utf-8').read()
def R(o,n):
    global s; assert s.count(o)==1,o; s=s.replace(o,n)
R("L(c.outputs[0],off.inputs[1])\n","""
    # outline shifts with height, so thin clouds are puffs and not upright columns
    h=M('MULTIPLY',M('ADD',j,float(k)),DZ); tc=off.inputs[0].links[0].from_socket; sx=N('ShaderNodeSeparateXYZ'); L(tc,sx.inputs[0]); pz=N('ShaderNodeCombineXYZ'); L(sx.outputs[0],pz.inputs[0]); L(sx.outputs[1],pz.inputs[1]); L(h,pz.inputs[2])
    nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1/150.; nz.inputs['Detail'].default_value=2; L(pz.outputs[0],nz.inputs['Vector']); w=N('ShaderNodeVectorMath','SUBTRACT'); L(nz.outputs['Color'],w.inputs[0]); w.inputs[1].default_value=(.5,.5,.5); w2=N('ShaderNodeVectorMath','MULTIPLY'); L(w.outputs[0],w2.inputs[0]); w2.inputs[1].default_value=(WARP,WARP,0); w3=N('ShaderNodeVectorMath','ADD'); L(w2.outputs[0],w3.inputs[0]); L(c.outputs[0],w3.inputs[1]); L(w3.outputs[0],off.inputs[1])
""")
R("DZ=300./(NS-1)","DZ=300./(NS-1); WARP=230.; EXP=1.45")
R("mr=[n for n in nt.nodes if n.type=='MAP_RANGE' and abs(","mr=[n for n in nt.nodes if n.get('cut')] or [n for n in nt.nodes if n.type=='MAP_RANGE' and abs(")
R("mr=mr[0];","mr=mr[0]; mr['cut']=1; t2=.10+.50*q**EXP; mr.inputs[1].default_value=t2; mr.inputs[2].default_value=t2+.26;")
R(".5*2.4*(max(q,.02)**1.4)",".5*EXP*(max(q,.02)**(EXP-1))")
open(p,'w',encoding='utf-8').write(s)
