exec(open("D:/3d shorts/stitches/scripts/leg/shots.py").read())
w=load_w(); setup_scene(); exec(open(WS+"leg/skin_b.py").read()); skin_uv(); skin_material_b("leg"); skin_material_b("far")
for n in ("med","close"): shot(n,w); print(n,still(TMP+"b_"+n+".png",50,16),flush=True); print(n,still(TMP+"b_"+n+".png",50,16),flush=True)
sc["age"]=1.; sc["w_scar"]=1.; st=dict(front=HL,ridge=.6,amp=0.,rag=0.); wound_set(w,st); sc["w_open"]=0; sc["w_red"]=0.; sc["w_white"]=0.; sc["w_holes"]=0.
for o in D.objects:
    if o.name.startswith("SUT"): o.hide_render=True
D.objects["LEG"].update_tag(); print("age",still(TMP+"b_age.png",50,16),flush=True)
