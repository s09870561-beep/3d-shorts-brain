"""Samples f12_shots.py: show(f) sets one frame without keys, bake() writes every frame as fcurves (cut-safe for motion blur)."""
exec(open(r"D:\3d shorts\freefall\scripts\f12_shots.py").read())
A_=('AIRMAN','HELMET','NECK','RB_'); GND=('W_Far','W_Near','W_Town','W_Sl'); ONE=('RB_StrapL','RB_StrapR')
GR=[o for o in D.objects if o.name.startswith(('W_','ST_','AIR_','AIRMAN','HELMET','NECK','RB_','B17','PUFF_','WATER','SNOW','SPRIG','PINE','SUNDISC','SHAFT','TORN','L_StFill')) and o.type not in('EMPTY','ARMATURE')]
def visible(s):
    if s==28: return (*A_,*GND),('RB_Hose',)
    if s==73: return ('AIRMAN',*ONE,*GND,'W_Glint','ST_'),('HELMET','NECK','ST_Shards','ST_Teeth','ST_Spray','ST_Web','ST_Bed','ST_Rails','ST_Sleepers','ST_CutIron')
    if s==102: return (*A_,'ST_'),('ST_Shards','ST_Teeth','ST_Sheen','RB_Scarf','ST_CutIron')
    if s in(1,1091): return ('AIRMAN',*ONE,*GND,'W_Glint'),('HELMET','NECK')
    if s==1072: return (*A_,*GND,'W_Glint'),('RB_Hose',)
    if s==128: return (*A_,*GND,'B17_Body','PUFF_'),()
    if s==173: return (*A_,*GND,'TORN_PACK'),()
    if s in(337,764): return (*A_,*GND),('RB_Hose',)
    if s==433: return (*A_,*GND,'AIR_Motes'),()
    if s in(240,289,400): return (*A_,*GND,'AIR_Flow'),()
    if s in(479,536): return (*A_,*GND,'AIR_Flow','AIR_Bow'),()
    if s==584: return ('AIRMAN',*GND,'W_Outline'),('HELMET',)
    if s==619: return (*A_,'WATER','PUFF_'),()
    if s in(695,742): return (*A_,'SNOW','PINE_TREE','SPRIG','PUFF_'),()
    if s==750: return (*GND,'W_Glint','PUFF_'),()
    if s in(800,839): return (*A_,*GND,'W_Glint'),('RB_Scarf',)
    if s==894: return (*A_,'ST_','SUNDISC','PUFF_','L_StFill'),('RB_Scarf','ST_CutIron','ST_Shards','ST_Teeth','ST_Sheen','ST_Spray','ST_Web')
    if s==917: return (*A_,'ST_','SUNDISC','SHAFT','PUFF_','L_StFill'),('RB_Scarf','ST_Iron','ST_Intact','ST_Sheen','ST_Spray','ST_Web')
    if s in(950,980): return ('AIRMAN','HELMET','NECK','ST_','SUNDISC','SHAFT','PUFF_','L_StFill'),('ST_Iron','ST_Intact','ST_Sheen','ST_Spray','ST_Web')
    if s==1043: return (*A_,'ST_','SUNDISC','SHAFT','PUFF_','L_StFill'),('ST_Iron','ST_Intact','RB_Hose','ST_Sheen','ST_Spray','ST_Web')
def shown(s): on,off=visible(s); return {o.name:(o.name.startswith(on) and not (off and o.name.startswith(off))) for o in GR}
def shot(f): return next((s for s in SH if s[0]-.5<=f<s[1]+.5),SH[-1] if f>1 else SH[0])
DEF=dict(glint=0.,flow=0.,bow=0.,motes=0.,draw=0.,rad=0.,glow=0.,sat=1.,shaft=0.,fill=0.,lens=35.,focus=5.,fstop=16.,amb=.42,sky=1.,key=7.5,rime=3.,wind=1.,lg=1.05)
def st(f):
    C.clear(); C.update(DEF); s=shot(f); s[2](f); C['wind']=0. if 949.6<f<1042.5 else 1.; C['tt']=C['tt'] if 'tt' in C else 917/30+T_(f) if 916.6<=f<949.6 else (f-1096 if f>1042.5 else f)/30; C['ghost']=1. if s[0] in(619,695,742) else 0.; return s
RB=[o for o in D.objects if o.name.startswith('RB_')]; AM=D.objects['AIRMAN']; MD,SHD=D.objects['AIR_Motes'],D.objects['ST_Shards']
def mpath(o,mn,n): md=o.modifiers[mn]; i=next(i.identifier for i in md.node_group.interface.items_tree if getattr(i,'in_out','')=='INPUT' and i.name==n); return f'modifiers["{mn}"].properties.inputs.{i}.value'
MP_={**{o.name:mpath(o,'RB','Time') for o in RB},'wt':mpath(AM,'WIND','Time'),'wa':mpath(AM,'WIND','Amount'),'mz':mpath(MD,'M','Z'),'T':mpath(SHD,'Shards','T')}
WN=sc.world.node_tree; CG=D.node_groups['COMP_FF']; HN=D.objects['HELMET'].data.materials[0].node_tree; SUNL,RIML=D.objects['L_Sun'],D.objects['L_Rim']; SUNL.rotation_mode=RIML.rotation_mode='QUATERNION'; FILL=D.objects['L_StFill']
if 'e0' not in FILL: FILL['e0']=FILL.data.energy
MATS=[D.materials[m].node_tree for m in('M_AirFlow','M_AirBow','M_Outline','M_Water','M_Shaft')]
def chans(f):
    """[(id, path, index, value)] for everything that moves"""
    L=[]; a=L.append
    def vec(i,p,v): [a((i,p,k,float(x))) for k,x in enumerate(v)]
    for i in(rig,root): vec(i,'location',i.location); vec(i,'rotation_quaternion',i.rotation_quaternion)
    vec(W,'location',W.location); vec(W,'rotation_euler',W.rotation_euler)
    a((cam.data,'lens',0,C['lens'])); a((cam.data,'dof.focus_distance',0,C['focus'])); a((cam.data,'dof.aperture_fstop',0,C['fstop']))
    vec(SUNL,'rotation_quaternion',C['sund'].to_track_quat('-Z','Y')); vec(RIML,'rotation_quaternion',C['rim'].to_track_quat('-Z','Y')); a((SUNL.data,'energy',0,C['key'])); a((RIML.data,'energy',0,C['rime'])); a((FILL.data,'energy',0,FILL['e0']*C['fill']))
    a((WN,'nodes["SKY_BG"].inputs[1].default_value',0,C['sky'])); a((WN,'nodes["SKY_AMB"].inputs[1].default_value',0,C['amb'])); a((WN,'nodes["SKYROT"].inputs[2].default_value',2,0.)); a((sc,'["glint"]',0,C['glint'])); a((sc,'["ghost"]',0,C['ghost'])); a((CG,'nodes["SAT"].inputs[2].default_value',0,C['sat']))
    for m,n,v in(('M_AirFlow','TIME',f/30*1.9),('M_AirFlow','STRENGTH',C['flow']*.62),('M_AirBow','TIME',f/30*2.6),('M_AirBow','STRENGTH',C['bow']),('M_Outline','DRAW',C['draw']),('M_Water','RAD',C['rad']),('M_Water','GLOW',C['glow']),('M_Shaft','STRENGTH',C['shaft'])): a((D.materials[m].node_tree,f'nodes["{n}"].outputs[0].default_value',0,v))
    for n,v in(('WALT',-W.location.z),('WX',W.location.x),('WY',W.location.y),('WROT',W.rotation_euler.z),('SX',-C['sund'].x),('SY',-C['sund'].y),('SZ',-C['sund'].z),('LENSGAIN',C['lg'])): a((HN,f'nodes["{n}"].outputs[0].default_value',0,v))
    a((AM,MP_['wt'],0,C['tt'])); a((AM,MP_['wa'],0,C['wind'])); [a((o,MP_[o.name],0,C['tt'])) for o in RB]; a((MD,MP_['mz'],0,C['motes'])); a((SHD,MP_['T'],0,C.get('T',T_(f))))
    s=shot(f)[0]
    if s==102: vec(SPR,'scale',SPR.scale); vec(WEB,'scale',WEB.scale)
    if s==128: vec(BOMB,'location',BOMB.location); vec(BOMB,'rotation_quaternion',BOMB.rotation_quaternion)
    if s==173: vec(PK,'location',PK.location); vec(PK,'rotation_quaternion',PK.rotation_quaternion)
    if s==619: vec(WA,'location',WA.location)
    if s in(695,742):
        for o in(PT,SNW): vec(o,'location',o.location)
        vec(PT,'rotation_euler',PT.rotation_euler); [a((o,'location',2,o.location.z)) for o in TRB]
        for o in SPG: vec(o,'location',o.location); vec(o,'rotation_euler',o.rotation_euler); vec(o,'scale',o.scale)
    if s in(894,917,950,980,1043): vec(SDI,'location',SDI.location); vec(SDI,'rotation_quaternion',SDI.rotation_quaternion); vec(SDI,'scale',SDI.scale)
    if s in(128,619,695,742,750,894,917,950,980,1043):
        for o in PUF: vec(o,'location',o.location); vec(o,'scale',o.scale); vec(o,'rotation_quaternion',o.rotation_quaternion); vec(o,'color',o.color)
    for n in ALLB: vec(r,f'pose.bones["{n}"].rotation_quaternion',r.pose.bones[n].rotation_quaternion)
    return L
def setp(i,p,k,v):
    if p.startswith('["'): i[p[2:-2]]=v; return
    b,at=p.rsplit('.',1) if '.' in p else ('',p); o=i.path_resolve(b) if b else i; q=getattr(o,at)
    if hasattr(q,'__len__'): q[k]=v
    else: setattr(o,at,v)
def show(f):
    s=st(f); v=shown(s[0])
    for o in GR: o.hide_render=o.hide_viewport=not v[o.name]
    for c in chans(f): setp(*c)
    cam.data.dof.use_dof=True; bpy.context.view_layer.update(); return s
def noanim():
    for i in [r,root,rig,W,cam,cam.data,SUNL,RIML,SUNL.data,RIML.data,FILL.data,WN,sc,CG,HN,AM,MD,SHD,SPR,WEB,BOMB,PK,WA,PT,SNW,SDI,*RB,*PUF,*SPG,*TRB,*GR,*MATS]:
        if i.animation_data: i.animation_data_clear()
def bake():
    t0=time.time(); noanim(); K={}; VK=[]
    for o in GR: o.hide_viewport=True
    for a,b,_ in SH:
        fs=[a-.3]+list(range(a,b+1))+([b+.3] if b<1097 else [1097.3])
        if a>1: rig.rotation_quaternion=Q1
        for f in fs:
            st(f)
            if f==1: Q1=rig.rotation_quaternion.copy()
            for i,p,k,v in chans(f): K.setdefault((i,p,k),[]).append((f,v))
        VK.append((a,shown(a)))
    def fcu(i,p,k,pts,it):
        if not i.animation_data: i.animation_data_create()
        if not i.animation_data.action: i.animation_data.action=D.actions.new('ACT_'+i.name)
        fc=i.animation_data.action.fcurve_ensure_for_datablock(i,p,index=k); kp=fc.keyframe_points; kp.add(len(pts)); kp.foreach_set('co',[x for q in pts for x in q]); kp.foreach_set('interpolation',[it]*len(pts)); fc.update()
    for (i,p,k),pts in K.items():
        vs=[v for _,v in pts]; fcu(i,p,k,pts[:1] if max(vs)-min(vs)<1e-7 else pts,1)
    for o in GR:
        pts=[]; last=None
        for a,v in VK:
            x=0. if v[o.name] else 1.
            if x!=last: pts.append((float(a)-.45 if a>1 else 1.,x)); last=x
        for p in('hide_render','hide_viewport'): fcu(o,p,-1,pts,0)
    cam.data.dof.use_dof=True; return round(time.time()-t0,1),len(K)
print('bake lib ok')
