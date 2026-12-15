p='freefall/audio/mix_ff.py'; s=open(p,encoding='utf-8').read()
t="# ---------------------------------------------------------------- wrap tails"
assert s.count(t)==1
s=s.replace(t,'''# ---------------------------------------------------------------- hierarchy: hero moments keep their size, everything else steps back (levels measured against the sniper master)
TRIM=dict(hit=-5.,fx=1.,foley=-6.,air=-6.5,wh=-7.); HERO={28:3,40:3,103:5,119:4,289:3,483:4,665:5,721:4.5,742:3.5,802:3.5,917:8.5,1072:4}; HOOKUP=1.5
gain=np.zeros(X)
for f_,g_ in HERO.items(): i_=at(f_)-int(.02*SR); j_=at(f_)+int((.9 if f_==917 else .4)*SR); gain[i_:j_]=np.maximum(gain[i_:j_],g_)
gain=uniform_filter1d(gain,int(.03*SR)); hook_=np.interp(1+np.arange(X)/SR*30,[1,125,135,1070,1073,1098,1099,1e5],[1,1,0,0,1,1,1,1])*HOOKUP
for k_,v_ in TRIM.items(): BUS[k_]*=db(v_+hook_+(gain if k_=="hit" else gain*.4 if k_ in("fx","wh") else 0))[:,None]
'''+t)
open(p,'w',encoding='utf-8').write(s)
