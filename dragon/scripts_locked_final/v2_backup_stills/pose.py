# pose the rigged dragon. Angles in degrees about world axes: X nod/flap fore-aft, Y roll/wing beat, Z turn
RG=O["WY_RIG"]; PB=RG.pose.bones
def bone(k,x=0,y=0,z=0): PB[k].rotation_euler=(R(x),R(y),R(z))
def jaw(deg):
    """mouth opening; the fangs sit down into the gums as it shuts, so no tip pierces a lip"""
    bone("jaw",deg); k=1-ss(deg,0,14); nn=V(RG["nn"]); PB["fangL"].location=-nn*.055*k; PB["fangU"].location=nn*.030*k
def neck(nod=0,turn=0,roll=0,head=(0,0,0),base=.6):
    """spread a bend over the neck. nod>0 lifts the head, turn>0 looks to the dragon's left (+X); base = how much the neck root joins in"""
    w=np.array([base*.6,.8,1.,1.1]); w/=w.sum()
    for i,q in enumerate(w): bone(f"neck{i+1}",-nod*q,roll*q,turn*q)
    bone("head",-head[0],head[1],head[2])
def wing(beat=0,lag=0,sweep=0,asym=0):
    """beat>0 lifts the wings; lag is the beat a moment earlier and drives the outer wing"""
    for s,n_ in((1,"L"),(-1,"R")):
        b=beat+asym*s; bone("wing1"+n_,0,-s*b*.55,s*sweep); bone("wing2"+n_,0,-s*(b*.6+lag*.4)*.35,0); bone("wing3"+n_,0,-s*lag*.45,0); bone("wing4"+n_,0,-s*lag*.45,0)
def tail(x=0,z=0,ph=0.):
    for i in range(5): bone(f"tail{i+1}",x*(.5+.2*i),0,z*(.4+.25*i)*cos(ph-i*.7))
def legs(x=0,d=0): bone("legL",x+d); bone("legR",x-d)
def rest(): [bone(k.name) for k in PB]; jaw(0)
