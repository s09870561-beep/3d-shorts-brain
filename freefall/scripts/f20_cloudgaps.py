"""Clouds are 13 slices; seen at a low angle the gaps between them showed as vertical stripes.
Each sample now looks the cloud up at a random height inside its slice (along the view ray), so the slab reads as solid. Rerunnable."""
import bpy
NS=13; DZ=300./(NS-1); WARP=230.; EXP=1.45
for k in range(NS):
    nt=bpy.data.materials[f'M_W_Sl{k:02d}'].node_tree; q=k/(NS-1); th=.10+.50*q**2.4; L=nt.links.new
    for n in [n for n in nt.nodes if n.name.startswith('GAP_')]: nt.nodes.remove(n)
    def N(t,op=None,**v):
        n=nt.nodes.new(t); n.name='GAP_'+t
        if op: n.operation=op
        return n
    def M(op,a,b):
        n=N('ShaderNodeMath',op)
        for i,x in enumerate((a,b)):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L(x,n.inputs[i])
        return n.outputs[0]
    off=next(n for n in nt.nodes if n.type=='VECT_MATH' and n.operation=='ADD' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type=='TEX_COORD' and n.outputs[0].links and any(l.to_node.type=='MAPPING' for l in n.outputs[0].links))
    g=N('ShaderNodeNewGeometry'); wn=N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='3D'; L(g.outputs['Position'],wn.inputs['Vector']); j=M('SUBTRACT',wn.outputs['Value'],.5)
    vt=N('ShaderNodeVectorTransform'); vt.vector_type='VECTOR'; vt.convert_from='WORLD'; vt.convert_to='OBJECT'; L(g.outputs['Incoming'],vt.inputs[0]); s=N('ShaderNodeSeparateXYZ'); L(vt.outputs[0],s.inputs[0])
    az=M('MAXIMUM',M('ABSOLUTE',s.outputs[2],0.),.06); sg=M('SIGN',s.outputs[2],0.); kz=M('MULTIPLY',M('DIVIDE',M('MULTIPLY',j,DZ),az),sg)
    c=N('ShaderNodeCombineXYZ'); L(M('MULTIPLY',s.outputs[0],kz),c.inputs[0]); L(M('MULTIPLY',s.outputs[1],kz),c.inputs[1]); 
    # outline shifts with height, so thin clouds are puffs and not upright columns
    h=M('MULTIPLY',M('ADD',j,float(k)),DZ); tc=off.inputs[0].links[0].from_socket; sx=N('ShaderNodeSeparateXYZ'); L(tc,sx.inputs[0]); pz=N('ShaderNodeCombineXYZ'); L(sx.outputs[0],pz.inputs[0]); L(sx.outputs[1],pz.inputs[1]); L(h,pz.inputs[2])
    nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1/150.; nz.inputs['Detail'].default_value=2; L(pz.outputs[0],nz.inputs['Vector']); w=N('ShaderNodeVectorMath','SUBTRACT'); L(nz.outputs['Color'],w.inputs[0]); w.inputs[1].default_value=(.5,.5,.5); w2=N('ShaderNodeVectorMath','MULTIPLY'); L(w.outputs[0],w2.inputs[0]); w2.inputs[1].default_value=(WARP,WARP,0); w3=N('ShaderNodeVectorMath','ADD'); L(w2.outputs[0],w3.inputs[0]); L(c.outputs[0],w3.inputs[1]); L(w3.outputs[0],off.inputs[1])
    # the cut height follows the same jitter, so steps between slices disappear too
    mr=[n for n in nt.nodes if n.get('cut')] or [n for n in nt.nodes if n.type=='MAP_RANGE' and abs(n.inputs[1].default_value-th)<2e-3 and abs(n.inputs[2].default_value-th-.26)<2e-3]
    assert len(mr)==1,(k,len(mr)); mr=mr[0]; mr['cut']=1; t2=.10+.50*q**EXP; mr.inputs[1].default_value=t2; mr.inputs[2].default_value=t2+.26; src=nt.nodes.get(mr.get('gap_src','')) ; l=mr.inputs[0].links[0] if mr.inputs[0].links else None
    if l: mr['gap_src']=l.from_node.name; o=l.from_socket
    else: o=src.outputs[0]
    L(M('SUBTRACT',o,M('MULTIPLY',j,.5*EXP*(max(q,.02)**(EXP-1))/(NS-1))),mr.inputs[0])
print('ok')
