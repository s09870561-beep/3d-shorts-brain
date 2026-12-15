"""Intact panes before the smash, feathered map edges, calmer town brightness."""
src=open(r"D:\3d shorts\freefall\scripts\f13_assets.py").read(); exec(src[:src.index('# ---- goggles')])
s6=open(r"D:\3d shorts\freefall\scripts\f6_station.py").read(); kill('ST_Intact')
HW,EZ,RZ,HL=11.0,7.5,13.0,30.0; SL=math.hypot(HW,RZ-EZ); ca,sa=HW/SL,(RZ-EZ)/SL
def slope(s,u,y,off=0): return Vector((s*(HW-u*ca)+s*sa*off,y,EZ+u*sa+ca*off))
NC,NR=80,7; cw=2*HL/NC; rh=SL/NR; iu=(HW-2.9)/ca; ci,ri=int((2.0+HL)/cw),int(iu/rh); V_=[]; F=[]
for c in range(ci-2,ci+3):
    for r_ in range(ri-1,ri+2):
        n=len(V_); V_+=[slope(1,r_*rh+.01,-HL+c*cw+.016,.02),slope(1,(r_+1)*rh+.02,-HL+c*cw+.016,.02),slope(1,(r_+1)*rh+.02,-HL+(c+1)*cw-.016,.02),slope(1,r_*rh+.01,-HL+(c+1)*cw-.016,.02)]; F.append((n,n+1,n+2,n+3))
me=D.meshes.new('ST_Intact'); me.from_pydata(V_,[],F); me.materials.append(D.materials['M_RoofGlass']); o=D.objects.new('ST_Intact',me); D.collections['05_Station'].objects.link(o); o.parent=W; o.visible_shadow=False
bs=[]
for c in range(ci-1,ci+3): bs.append((slope(1,(ri-1)*rh,-HL+c*cw),slope(1,(ri+2)*rh,-HL+c*cw)))
bm=bmesh.new()
for a,b in bs:
    d=(b-a).normalized(); x=Vector((0,1,0))*.016; z=d.cross(Vector((0,1,0)))*.0275; P=[[bm.verts.new(p+x*i+z*j) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))] for p in(a,b)]
    for i in range(4): bm.faces.new((P[0][i],P[0][(i+1)%4],P[1][(i+1)%4],P[1][i]))
me=D.meshes.new('ST_IntactBars'); bm.to_mesh(me); bm.free(); me.materials.append(D.materials['green_metal_rust']); o=D.objects.new('ST_IntactBars',me); D.collections['05_Station'].objects.link(o); o.parent=W
for n,fe in(('W_Near',.05),('W_Town',.07)):
    nt=D.materials['M_'+n].node_tree; o=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL')
    if 'EDGE' in nt.nodes: continue
    N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['UV'],sp.inputs[0]); dd=M(nt,'MAXIMUM',M(nt,'ABSOLUTE',M(nt,'SUBTRACT',sp.outputs[0],.5)),M(nt,'ABSOLUTE',M(nt,'SUBTRACT',sp.outputs[1],.5))); t=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader'); mx.name='EDGE'; L(mr(nt,dd,.5-fe,.495,1.,0.),mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(o.inputs[0].links[0].from_socket,mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); D.materials['M_'+n].surface_render_method='BLENDED'
    if n=='W_Town': b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); L(mixc(nt,1.,b.inputs['Base Color'].links[0].from_socket,(.74,.74,.76,1),'MULTIPLY'),b.inputs['Base Color'])
w=D.worlds[sc.world.name].node_tree.nodes['SKYROT']; print([i.name for i in w.inputs])
for i in range(4): p=D.objects[f'B17_Prop{i}']; V=np.array([v.co[:] for v in p.data.vertices]); print(p.name,len(V),V.min(0).round(1),V.max(0).round(1),[m.name for m in p.data.materials])
print('scale',D.objects['B17_Body'].scale[:],'fix ok')
