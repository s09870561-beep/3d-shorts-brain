EYE_GLOW=1.1; GAZE=(0,0,0)
for f in("wyvern","pose","breath"): exec(open(ROOT+f"dragon/scripts/v2/{f}.py").read())
breath(); cd.type="PERSP"; show("03_Wyvern")
for l in("EYE_fire","EYE_key","EYE_rim","V2_fill"):
    if l in O: O[l].hide_render=True
rest(); bone("root",-40,0,0); wing(26,16,2); neck(38,14,0,(16,0,0)); jaw(36); tail(6,8,0); S["wy_heat"]=1.0; S["wy_head"]=.35; S["wy_mouth"]=1.6; S["b_t"]=.37; S["b_front"]=9.; S["b_tail"]=-1.; S["b_gain"]=16.
p,d=breath_set(36)
S["sky"]=.13; S["sky_cam"]=.0; sun_to(140,8); dawn(146,2,1.1,1.5); sun(120,14,7.,(1,.56,.28)); area("V2_key",(-2.6,-4.8,7.0),(0,-1.2,5.35),120,(.66,.80,1),1.6); area("V2_w",(2.6,3.2,6.5),(1.8,.8,5.),1150,(1,.50,.22),2.2)
EL=p+d*2.; embers("EMB1",tuple(p+d*1.6),(.9,1.5,.9),110,.007,3,vel=d); embers("EMB2",tuple(p+d*3.),(1.6,1.6,1.4),150,.011,5,vel=d)
t=p+d*.50+V((.0,.30,-.16)); c_=t+V((2.9,-3.4,-1.7)).normalized()*3.9; cam(c_,t,38,(c_-p).length,4.); vol(1.,10,128); shot(*FIN("s4"))
